# archival-ocr-econ-audit

> **Archival Economic History & OCR/VLM Audit Suite (Dell 2025 *JEL* Style)** | **Status:** **Code/Tests/Guide 100% Complete — Awaiting Human 100-Row Gold Transcription**

Auditable evaluation harness for comparing OCR engines (Tesseract, PaddleOCR) and Vision-Language Models (VLMs) against a **human-transcribed gold standard** of historical U.S. Department of Labor / FRASER scanned minimum-wage tables.

## Verified Status
- **Local `pytest`:** **`6/6` passed (`0.09s`)** on Python 3.14 / `pytest 8.3.4`.
- **Zero fabrication guarantee:** `code/benchmark_extractors.py` explicitly refuses to score until `>= 50` real human-verified rows (target: `100`) are entered in `data/gold_sample.json`.

## Key Files
- `code/ocr_audit.py` — Levenshtein CER, exact cell accuracy, numeric tolerance accuracy, row-alignment F1, glyph-confusion taxonomy (`0/O`, `1/l/I`, `5/S`, `8/B`), illegible-cell skipping (`[?]`), and domain invariants (`1912–2027`, `$0.05–$35.00`, duplicate-key checks).
- `code/benchmark_extractors.py` — Multi-extractor comparison CLI (`Tesseract` vs. `PaddleOCR` vs. `VLM`).
- `code/init_gold_template.py` + `data/gold_sample_template.json` — Clean 100-row empty template (35 WB-267 + 35 WB-227 + 30 WB-167 slots).
- `docs/TRANSCRIPTION_GUIDE.md` — Exact verified FRASER public-domain URLs and step-by-step human transcription rules.
- `docs/archival_ocr_methodology_KaTeX.pdf` — KaTeX-typeset methodology sheet.

## Quickstart (After Human Transcription)
```bash
cp data/gold_sample_template.json data/gold_sample.json
# Fill >= 50 rows directly from scanned FRASER PDFs (see docs/TRANSCRIPTION_GUIDE.md)
pytest -q
python code/benchmark_extractors.py --gold data/gold_sample.json --pred tesseract=preds/tess.json --out results/extractor_benchmark_report.json
```
