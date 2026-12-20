# archival-ocr-econ-audit

> **Harvard Melissa Dell (2025 *JEL*) / Princeton DDSS & ESOC Track** | **Format:** Audit Harness + **Static Side-by-Side Gold-vs-OCR HTML Diff Viewer (`docs/index.html`)** | **Status:** **~65% Complete**

Reproducible evaluation harness measuring **exact cell accuracy**, **numeric-value tolerance**, and **Character Error Rate (CER)** when extracting structured tables from scanned archival economics PDFs (e.g., FRASER Federal Reserve reports, historical BLS minimum-wage bulletins).

## Pre-Registered Go / Pivot / Kill Gate
- **GO:** Exact cell accuracy `≥ 97%` and numeric CER `≤ 0.01` on a **human-transcribed 100-row validation sample** (then scale to thousands of historical pages to build a brand-new panel!).
- **PIVOT:** If table OCR accuracy stalls below `90%`, narrow to single-column printed tables or add structured post-validation checksums (row sums / year monotonic checks).

## Steps to Reach 100%
1. Download 2–3 public scanned BLS/FRASER historical PDF pages (1938–1975).
2. Hand-transcribe 100 gold-standard rows into `data/gold_sample.json`.
3. Benchmark Tesseract vs. PaddleOCR vs. Vision LLM (e.g., Gemini/LayoutLM) and report accuracy + cost/page.
