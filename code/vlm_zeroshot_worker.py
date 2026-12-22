#!/usr/bin/env python3
"""
Zero-Shot Vision-LLM Extraction Worker (Qwen/Qwen2.5-VL-7B-Instruct, bf16 on RTX 4090).
Runs strictly zero-shot on the 11 rotated preview PNGs spanning all 100 human-verified gold rows.
Never sees gold_sample.json!
"""
import json, re, time
from pathlib import Path
import torch
from PIL import Image
from transformers import Qwen2_5_VLForConditionalGeneration, AutoProcessor
from qwen_vl_utils import process_vision_info

PAGES = [
    ("WB-267", "10", "wb267_p010_ak_az.png"),
    ("WB-267", "11", "wb267_p011_az.png"),
    ("WB-267", "12", "wb267_p012_ar_ca.png"),
    ("WB-267", "44", "wb267_p044_nj.png"),
    ("WB-267", "45", "wb267_p045_nj_merc.png"),
    ("WB-227", "13", "wb227_pdf_p13.png"),
    ("WB-227", "14", "wb227_pdf_p14.png"),
    ("WB-227", "15", "wb227_pdf_p15.png"),
    ("WB-227", "29", "wb227_pdf_p29_nj.png"),
    ("WB-167", "9",  "wb167_pdf_p09_printed_p3.png"),
    ("WB-167", "25", "wb167_pdf_p25_nj.png"),
]

PROMPT = (
    "Extract EVERY dollar- or cent-denominated minimum-wage rate row from this historical U.S. Department of Labor table image. "
    "Skip overtime formulas ('1 1/2 times', 'Double'), 'Pro rata', '90 percent', 'Weekly rate prorated', and meal-deduction notes. "
    "Return ONLY a valid JSON array (no markdown fences) where each object has exact keys: "
    "state (string), year (4-digit string), min_wage (decimal USD string, e.g. '0.325' for 32 1/2 cents, '1.65' for $1.65, '16.00' for $16), "
    "rate_unit ('hour'|'week'|'day'), raw_printed_rate (literal text in Minimum-wage rates column), occupation_or_coverage (short string)."
)

def parse_json_array(txt: str):
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt.strip(), flags=re.I)
    m = re.search(r"\[.*\]", cleaned, flags=re.S)
    if not m:
        return []
    try:
        obj = json.loads(m.group(0))
        return obj if isinstance(obj, list) else []
    except Exception:
        return []

def main():
    t0 = time.perf_counter()
    model_id = "Qwen/Qwen2.5-VL-7B-Instruct"
    print(f"[VLM] Loading {model_id} on {torch.cuda.get_device_name(0)}...", flush=True)
    proc = AutoProcessor.from_pretrained(model_id, min_pixels=256*28*28, max_pixels=1280*28*28)
    model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
        model_id, torch_dtype=torch.bfloat16, device_map="auto"
    )
    model.eval()
    print(f"[VLM] Loaded in {time.perf_counter() - t0:.1f}s", flush=True)

    img_dir = Path("/workspace/previews")
    all_rows = []
    per_page = []

    for doc_id, pno, fname in PAGES:
        tp = time.perf_counter()
        ip = img_dir / fname
        img = Image.open(ip).convert("RGB")
        # Cap longest side gently at 1600px to keep token memory fast & sharp
        if max(img.size) > 1600:
            img.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image", "image": img},
                    {"type": "text", "text": PROMPT},
                ],
            }
        ]
        text = proc.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        image_inputs, video_inputs = process_vision_info(messages)
        inputs = proc(text=[text], images=image_inputs, videos=video_inputs, padding=True, return_tensors="pt").to("cuda")
        with torch.no_grad():
            gen = model.generate(**inputs, max_new_tokens=1600, do_sample=False)
        trimmed = [out[len(inp):] for inp, out in zip(inputs.input_ids, gen)]
        reply = proc.batch_decode(trimmed, skip_special_tokens=True, clean_up_tokenization_spaces=False)[0]
        parsed = parse_json_array(reply)
        for item in parsed:
            if isinstance(item, dict):
                item["source_doc"] = doc_id
                item["page"] = str(pno)
                all_rows.append(item)
        dt = round(time.perf_counter() - tp, 2)
        print(f"  {doc_id} p.{pno} ({fname}): extracted {len(parsed)} rows in {dt}s", flush=True)
        per_page.append({"source_doc": doc_id, "page": str(pno), "file": fname, "n_parsed": len(parsed), "sec": dt, "raw_reply": reply})

    out = {
        "model": model_id,
        "mode": "zero-shot (no examples, no gold_sample.json)",
        "total_wall_sec": round(time.perf_counter() - t0, 2),
        "gpu": torch.cuda.get_device_name(0),
        "total_rows_extracted": len(all_rows),
        "per_page": per_page,
        "rows": all_rows,
    }
    Path("/workspace/pred_vlm_zeroshot_raw.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"[VLM] DONE! Total rows={len(all_rows)}, wall={out['total_wall_sec']}s", flush=True)

if __name__ == "__main__":
    main()
