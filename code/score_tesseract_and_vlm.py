#!/usr/bin/env python3
"""
Apples-to-Apples 3-Way Archival OCR Benchmark Scorer (100 Human-Verified Gold Rows):
  1. FRASER Legacy .txt OCR (already computed in fraser_legacy_ocr_100row_audit.json)
  2. Tesseract 5.4.0 (--psm 6) on rotated upright preview PNGs
  3. Zero-Shot Vision-LLM (Qwen2.5-VL-7B-Instruct, bf16) JSON extraction on exact same PNGs

Zero cheating: every extractor runs independently on raw scans with zero access to gold_sample.json.
"""
import argparse, json, re, shutil, subprocess
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List

import pytesseract
from PIL import Image

from audit_fraser_legacy_ocr import format_rate_patterns, normalize_ocr_text, extract_naive_rates_from_page

REPO = Path(__file__).resolve().parent.parent
PREVIEWS = REPO / "data" / "previews"
RESULTS = REPO / "results"
GOLD_PATH = REPO / "data" / "gold_sample.json"

PAGE_MAP = {
    ("WB-267", "10"): "wb267_p010_ak_az.png",
    ("WB-267", "11"): "wb267_p011_az.png",
    ("WB-267", "12"): "wb267_p012_ar_ca.png",
    ("WB-267", "44"): "wb267_p044_nj.png",
    ("WB-267", "45"): "wb267_p045_nj_merc.png",
    ("WB-227", "13"): "wb227_pdf_p13.png",
    ("WB-227", "14"): "wb227_pdf_p14.png",
    ("WB-227", "15"): "wb227_pdf_p15.png",
    ("WB-227", "29"): "wb227_pdf_p29_nj.png",
    ("WB-167", "9"):  "wb167_pdf_p09_printed_p3.png",
    ("WB-167", "25"): "wb167_pdf_p25_nj.png",
}

def find_tesseract():
    w = shutil.which("tesseract")
    if w:
        return w
    for c in [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    ]:
        if Path(c).exists():
            return c
    raise FileNotFoundError("tesseract.exe not found")

def eval_text_pages(gold: List[dict], page_texts: Dict[tuple, str], label: str) -> dict:
    hits = frac_tot = frac_ok = 0
    by_doc = defaultdict(lambda: {"n": 0, "ok": 0, "frac_n": 0, "frac_ok": 0, "nonfrac_n": 0, "nonfrac_ok": 0})
    mw_hits = 0
    naive_by_page = {}
    cursor = defaultdict(int)
    bag_tp = bag_gold = bag_pred = 0

    for (d, p), ptxt in page_texts.items():
        naive_by_page[(d, p)] = extract_naive_rates_from_page(ptxt, normalize=True)

    for r in gold:
        d, p = r["source_doc"], str(r["page"])
        ptxt_n = normalize_ocr_text(page_texts[(d, p)])
        _, norm_pats, is_frac = format_rate_patterns(r)
        ok = any(re.search(pat, ptxt_n, flags=re.I) for pat in norm_pats)
        hits += int(ok)
        st = by_doc[d]
        st["n"] += 1; st["ok"] += int(ok)
        if is_frac:
            frac_tot += 1; frac_ok += int(ok)
            st["frac_n"] += 1; st["frac_ok"] += int(ok)
        else:
            st["nonfrac_n"] += 1; st["nonfrac_ok"] += int(ok)

        cands = naive_by_page[(d, p)]
        idx = cursor[(d, p)]; cursor[(d, p)] += 1
        if idx < len(cands):
            try:
                if abs(float(cands[idx]["val"]) - float(r["min_wage"])) <= 1e-3 * max(1.0, float(r["min_wage"])):
                    mw_hits += 1
            except ValueError:
                pass

    for (d, p), cands in naive_by_page.items():
        gv = Counter(f"{float(r['min_wage']):.4f}".rstrip("0").rstrip(".") for r in gold if r["source_doc"] == d and str(r["page"]) == p)
        pv = Counter(c["val"] for c in cands)
        bag_tp += sum((gv & pv).values())
        bag_gold += sum(gv.values())
        bag_pred += sum(pv.values())

    prec = bag_tp / max(1, bag_pred)
    rec = bag_tp / max(1, bag_gold)
    f1 = 2 * prec * rec / max(1e-9, prec + rec)
    return {
        "engine": label,
        "page_rate_recall": round(hits / len(gold), 4),
        "page_rate_hits": hits,
        "fractional_cent_hits": f"{frac_ok}/{frac_tot}",
        "fractional_cent_recall": round(frac_ok / max(1, frac_tot), 4),
        "reading_order_min_wage_acc": round(mw_hits / len(gold), 4),
        "bag_of_rates_precision": round(prec, 4),
        "bag_of_rates_recall": round(rec, 4),
        "bag_of_rates_f1": round(f1, 4),
        "by_bulletin": {
            d: {
                "n": s["n"],
                "recall": round(s["ok"] / s["n"], 4),
                "nonfrac_recall": round(s["nonfrac_ok"] / s["nonfrac_n"], 4) if s["nonfrac_n"] else None,
                "frac_hits": f"{s['frac_ok']}/{s['frac_n']}",
            }
            for d, s in by_doc.items()
        },
    }

def run_tesseract(gold: List[dict], psm: int = 6) -> dict:
    pytesseract.pytesseract.tesseract_cmd = find_tesseract()
    page_texts = {}
    for (d, p), fn in PAGE_MAP.items():
        img = Image.open(PREVIEWS / fn)
        txt = pytesseract.image_to_string(img, config=f"--psm {psm}")
        page_texts[(d, p)] = txt
    out_raw = RESULTS / f"tesseract5_psm{psm}_pages.json"
    out_raw.write_text(json.dumps({f"{d}_p{p}": t for (d, p), t in page_texts.items()}, indent=2), encoding="utf-8")
    res = eval_text_pages(gold, page_texts, f"Tesseract 5.4.0 (--psm {psm})")
    (RESULTS / f"tesseract5_psm{psm}_audit.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    return res

def norm_val(v):
    try:
        s = re.sub(r"[$,\s]", "", str(v))
        f = float(s)
        if f > 35:  # safety guard if model printed cents as integer
            return None
        return f"{f:.4f}".rstrip("0").rstrip(".")
    except Exception:
        return None

def run_vlm_score(gold: List[dict], vlm_raw_path: Path) -> dict:
    vlm = json.loads(vlm_raw_path.read_text(encoding="utf-8"))
    vrows = vlm.get("rows", [])
    by_page_pred = defaultdict(list)
    for r in vrows:
        nv = norm_val(r.get("min_wage"))
        if nv is not None:
            by_page_pred[(r.get("source_doc"), str(r.get("page")))].append({
                "val": nv, "unit": str(r.get("rate_unit", "")).lower(), "raw": str(r.get("raw_printed_rate", ""))
            })

    bag_tp = bag_gold = bag_pred = 0
    frac_ok = frac_tot = 0
    by_doc = defaultdict(lambda: {"n": 0, "tp": 0, "frac_n": 0, "frac_ok": 0})
    mw_order_hits = 0
    cursor = defaultdict(int)

    for (d, p) in PAGE_MAP.keys():
        gv = Counter(f"{float(r['min_wage']):.4f}".rstrip("0").rstrip(".") for r in gold if r["source_doc"] == d and str(r["page"]) == p)
        pv = Counter(c["val"] for c in by_page_pred[(d, p)])
        tp = sum((gv & pv).values())
        bag_tp += tp; bag_gold += sum(gv.values()); bag_pred += sum(pv.values())
        by_doc[d]["tp"] += tp

    for r in gold:
        d, p = r["source_doc"], str(r["page"])
        gn = f"{float(r['min_wage']):.4f}".rstrip("0").rstrip(".")
        is_frac = any(f in str(r["raw_printed_rate"]).lower() for f in ["1/2", "1/4", "3/4", "½", "¼", "¾"])
        pred_set = {c["val"] for c in by_page_pred[(d, p)]}
        by_doc[d]["n"] += 1
        if is_frac:
            frac_tot += 1; by_doc[d]["frac_n"] += 1
            if gn in pred_set:
                frac_ok += 1; by_doc[d]["frac_ok"] += 1
        cands = by_page_pred[(d, p)]
        idx = cursor[(d, p)]; cursor[(d, p)] += 1
        if idx < len(cands):
            try:
                if abs(float(cands[idx]["val"]) - float(r["min_wage"])) <= 1e-3 * max(1.0, float(r["min_wage"])):
                    mw_order_hits += 1
            except ValueError:
                pass

    # Strict page-level multiset recall (value extracted) = bag_tp / bag_gold
    prec = bag_tp / max(1, bag_pred)
    rec = bag_tp / max(1, bag_gold)
    f1 = 2 * prec * rec / max(1e-9, prec + rec)
    res = {
        "engine": f"Zero-Shot VLM ({vlm.get('model', 'Qwen2.5-VL-7B')})",
        "total_pred_rows": len(vrows),
        "valid_numeric_pred_rows": bag_pred,
        "bag_of_rates_true_positives": bag_tp,
        "bag_of_rates_precision": round(prec, 4),
        "bag_of_rates_recall": round(rec, 4),
        "bag_of_rates_f1": round(f1, 4),
        "reading_order_min_wage_acc": round(mw_order_hits / len(gold), 4),
        "fractional_cent_hits": f"{frac_ok}/{frac_tot}",
        "fractional_cent_recall": round(frac_ok / max(1, frac_tot), 4),
        "by_bulletin": {
            d: {
                "n": s["n"],
                "bag_tp_recall": round(s["tp"] / max(1, s["n"]), 4),
                "frac_hits": f"{s['frac_ok']}/{s['frac_n']}",
            }
            for d, s in by_doc.items()
        },
        "wall_sec": vlm.get("total_wall_sec"),
    }
    (RESULTS / "vlm_zeroshot_audit.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    return res

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tesseract", action="store_true")
    ap.add_argument("--vlm", action="store_true")
    args = ap.parse_args()
    gold = json.loads(GOLD_PATH.read_text(encoding="utf-8"))["rows"]

    if args.tesseract:
        for psm in (6, 4):
            r = run_tesseract(gold, psm=psm)
            print(json.dumps(r, indent=2))
    if args.vlm:
        vp = RESULTS / "pred_vlm_zeroshot_raw.json"
        if not vp.exists():
            print("VLM JSON NOT READY YET:", vp)
        else:
            r = run_vlm_score(gold, vp)
            print(json.dumps(r, indent=2))

if __name__ == "__main__":
    main()
