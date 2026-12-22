#!/usr/bin/env python3
"""Zero-Idle RunPod Secure RTX 4090 Launcher for Zero-Shot Qwen2.5-VL-7B Archival OCR Benchmark (P08)."""
import json, subprocess, tarfile, time
from pathlib import Path
import requests

REPO = Path(r"C:\Users\svillalobosgonzalez1\.gemini\antigravity\scratch\princeton_flagship_repos\archival-ocr-econ-audit")
PREVIEWS = REPO / "data" / "previews"
RESULTS = REPO / "results"
RESULTS.mkdir(parents=True, exist_ok=True)
SSH_KEY = Path.home() / ".ssh" / "google_compute_engine"

PNGS = [
    "wb267_p010_ak_az.png", "wb267_p011_az.png", "wb267_p012_ar_ca.png",
    "wb267_p044_nj.png", "wb267_p045_nj_merc.png",
    "wb227_pdf_p13.png", "wb227_pdf_p14.png", "wb227_pdf_p15.png", "wb227_pdf_p29_nj.png",
    "wb167_pdf_p09_printed_p3.png", "wb167_pdf_p25_nj.png",
]

def load_key():
    for ep in (Path(r"C:\Users\svillalobosgonzalez1\.gemini\antigravity-ide\scratch\.env"),
               Path(r"C:\Users\svillalobosgonzalez1\.gemini\antigravity\scratch\.env")):
        if ep.exists():
            for line in ep.read_text(encoding="utf-8", errors="ignore").splitlines():
                if line.strip().startswith("RUNPOD_API_KEY="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("Missing RUNPOD_API_KEY")

def tel(api_key):
    q = "{ myself { id clientBalance currentSpendPerHr pods { id } } }"
    m = requests.post(f"https://api.runpod.io/graphql?api_key={api_key}", json={"query": q}, timeout=12).json().get("data", {}).get("myself", {})
    pods = m.get("pods") or []
    return {"balance_usd": round(float(m.get("clientBalance", 0) or 0), 4), "spend_hr": float(m.get("currentSpendPerHr", 0) or 0), "active_pods": len(pods), "zero_idle": len(pods) == 0}

def ssh(ip, port, cmd, timeout=480):
    return subprocess.run(["ssh", "-i", str(SSH_KEY), "-p", str(port), "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null", "-o", "ConnectTimeout=15", f"root@{ip}", cmd],
                          stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=timeout)

def main():
    import runpod
    api_key = load_key(); runpod.api_key = api_key
    before = tel(api_key); print("[Before]", json.dumps(before), flush=True)

    bundle = RESULTS / "_vlm_bundle.tar.gz"
    with tarfile.open(bundle, "w:gz") as tf:
        tf.add(REPO / "code" / "vlm_zeroshot_worker.py", arcname="vlm_zeroshot_worker.py")
        for fn in PNGS:
            tf.add(PREVIEWS / fn, arcname=f"previews/{fn}")

    pod_id, sel, hw, t0 = None, "", "", time.perf_counter()
    try:
        for g in ["NVIDIA GeForce RTX 4090", "NVIDIA RTX A5000", "NVIDIA A40", "NVIDIA L40S"]:
            try:
                pod = runpod.create_pod(
                    name="aw-repo4-vlm-zeroshot",
                    image_name="runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04",
                    gpu_type_id=g, cloud_type="SECURE", gpu_count=1,
                    container_disk_in_gb=45, volume_in_gb=0, ports="22/tcp", start_ssh=True,
                )
                if pod and pod.get("id"):
                    pod_id, sel = pod["id"], f"{g} (SECURE)"; print(f"[RunPod] Allocated {sel} {pod_id}", flush=True); break
            except Exception:
                continue
        if not pod_id:
            raise RuntimeError("No Secure 24GB+ GPU available")

        ip = port = None
        for _ in range(45):
            info = runpod.get_pod(pod_id)
            ps = ((info or {}).get("runtime") or {}).get("ports") or []
            sp = next((p for p in ps if p.get("privatePort") == 22), None)
            if sp and sp.get("ip"):
                ip, port = sp["ip"], int(sp["publicPort"])
                pr = ssh(ip, port, "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader", 30)
                if pr.returncode == 0:
                    hw = pr.stdout.strip(); print(f"[GPU] {hw}", flush=True); break
            time.sleep(5)
        else:
            raise TimeoutError("SSH timeout")

        subprocess.run(["scp", "-i", str(SSH_KEY), "-P", str(port), "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null", str(bundle), f"root@{ip}:/workspace/vlm.tar.gz"], check=True, capture_output=True, timeout=180)
        setup_cmd = (
            "cd /workspace && tar -xzf vlm.tar.gz && "
            "pip install -q 'transformers==4.49.0' 'accelerate==1.4.0' 'safetensors' 'pillow' 'huggingface_hub<1.0' && "
            "pip install -q --no-deps 'qwen-vl-utils==0.0.10' && "
            "PYTHONUNBUFFERED=1 python3 -c 'import torch, torchvision, transformers; print(\"STACK OK:\", torch.__version__, torchvision.__version__, transformers.__version__)' && "
            "PYTHONUNBUFFERED=1 python3 vlm_zeroshot_worker.py"
        )
        r = ssh(ip, port, setup_cmd, timeout=540)
        print(r.stdout, flush=True)
        if r.returncode != 0:
            print(r.stderr[-3000:], flush=True); raise RuntimeError(f"exit {r.returncode}")

        subprocess.run(["scp", "-i", str(SSH_KEY), "-P", str(port), "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null", f"root@{ip}:/workspace/pred_vlm_zeroshot_raw.json", str(RESULTS / "pred_vlm_zeroshot_raw.json")], check=True, capture_output=True, timeout=120)
    finally:
        if pod_id:
            try:
                runpod.terminate_pod(pod_id); print(f"[RunPod] Terminated {pod_id}", flush=True)
            except Exception:
                requests.post(f"https://api.runpod.io/graphql?api_key={api_key}", json={"query": f'mutation {{ podTerminate(input: {{podId: "{pod_id}"}}) }}'}, timeout=15)
        bundle.unlink(missing_ok=True)
    time.sleep(3); after = tel(api_key)
    rcpt = {"pod_id": pod_id, "gpu": sel, "hw": hw, "wall_sec": round(time.perf_counter() - t0, 2), "before": before, "after": after}
    (RESULTS / "runpod_vlm_zeroshot_receipt.json").write_text(json.dumps(rcpt, indent=2), encoding="utf-8")
    print("[After]", json.dumps(rcpt), flush=True)

if __name__ == "__main__":
    main()
