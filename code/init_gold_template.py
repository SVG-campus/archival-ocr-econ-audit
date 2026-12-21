#!/usr/bin/env python3
"""Create the empty 100-row gold_sample_template.json (zero fabricated values)."""
import json
from pathlib import Path

out = Path(__file__).resolve().parents[1] / "data" / "gold_sample_template.json"
out.parent.mkdir(parents=True, exist_ok=True)
rows = []
for i in range(1, 101):
    doc = "WB-267" if i <= 35 else ("WB-227" if i <= 70 else "WB-167")
    rows.append({
        "row_id": i,
        "source_doc": doc,
        "page": "",
        "state": "",
        "year": "",
        "min_wage": "",
        "rate_unit": "hour",
        "occupation_or_coverage": "",
        "raw_printed_rate": "",
        "notes": "",
    })
payload = {
    "schema_version": "1.0",
    "status": "TEMPLATE_EMPTY_AWAITING_HUMAN_TRANSCRIPTION",
    "instructions": "Copy to data/gold_sample.json and fill rows directly from FRASER scanned PDFs. See docs/TRANSCRIPTION_GUIDE.md.",
    "target_rows": 100,
    "min_rows_for_benchmark": 50,
    "rows": rows,
}
out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
print(f"Wrote {out} ({len(rows)} empty template slots)")
