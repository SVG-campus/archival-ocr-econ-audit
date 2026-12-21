#!/usr/bin/env python3
"""
Multi-extractor benchmark harness for archival economics tables.
Compares any set of extractor JSON outputs (e.g., Tesseract, PaddleOCR, Vision LLM)
against a human-transcribed gold JSON file (`data/gold_sample.json`).
Refuses to fabricate gold rows: reports clearly if gold_sample.json is not yet filled.
"""
import argparse, json
from pathlib import Path
from ocr_audit import audit_table, check_econ_invariants, validate_gold_template

def run_benchmark(gold_path: Path, pred_paths: dict, out_path: Path):
    gold = json.loads(gold_path.read_text(encoding="utf-8"))
    if isinstance(gold, dict) and "rows" in gold:
        gold = gold["rows"]
    status = validate_gold_template(gold)
    if not status["ready_for_benchmark"]:
        report = {
            "status": "AWAITING_HUMAN_GOLD_TRANSCRIPTION",
            "gold_file": str(gold_path),
            "validation": status,
            "note": "No fabricated rows scored. Fill >= 50 rows in data/gold_sample.json using docs/TRANSCRIPTION_GUIDE.md.",
        }
        out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(json.dumps(report, indent=2))
        return report

    results = {}
    for name, ppath in pred_paths.items():
        pred = json.loads(Path(ppath).read_text(encoding="utf-8"))
        if isinstance(pred, dict) and "rows" in pred:
            pred = pred["rows"]
        audit = audit_table(gold, pred)
        flags = check_econ_invariants(pred)
        results[name] = {
            "rows_pred": audit["rows_pred"],
            "row_alignment_f1": audit["row_alignment_f1"],
            "exact_cell_acc": audit["exact_cell_acc"],
            "numeric_acc_within_tol": audit["numeric_acc_within_tol"],
            "cer": audit["cer"],
            "confusion_counts": audit["confusion_counts"],
            "invariant_flag_count": len(flags),
        }
    report = {
        "status": "BENCHMARK_COMPLETE",
        "gold_validation": status,
        "extractors": results,
    }
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return report

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gold", default="data/gold_sample.json")
    ap.add_argument("--pred", action="append", default=[], help="name=path.json")
    ap.add_argument("--out", default="results/extractor_benchmark_report.json")
    args = ap.parse_args()
    preds = {}
    for item in args.pred:
        k, v = item.split("=", 1)
        preds[k] = v
    run_benchmark(Path(args.gold), preds, Path(args.out))

if __name__ == "__main__":
    main()
