# archival-ocr-econ-audit

> **Archival Economic History & OCR/VLM Audit Suite (Dell 2025 *JEL* Style)** | **Status:** **100 / 100 Human-Verified Gold Benchmark Complete (`C2`)**

Auditable evaluation harness comparing **FRASER legacy `.txt` OCR** (and ready for Tesseract, PaddleOCR, or Vision-LLM JSON predictions) against a **100-row human-transcribed gold standard** of historical U.S. Department of Labor Women's Bureau minimum-wage tables (`1915–1963`).

## Headline Empirical Results (100 Human-Verified Gold Rows)

| Bulletin (Scan Type) | Gold Rows ($n$) | Page Recall: All Rates | Page Recall: Non-Fractional | Page Recall: Fractional Cents | Naive Reading-Order `min_wage` Acc. |
| --- | ---: | ---: | ---: | ---: | ---: |
| **WB-267** (1963, upright) | 35 | **97.1%** (34/35) | **100.0%** (34/34) | **0.0%** (0/1) | **45.7%** (16/35) |
| **WB-227** (1949, sideways) | 35 | **48.6%** (17/35) | **56.7%** (17/30) | **0.0%** (0/5) | **17.1%** (6/35) |
| **WB-167** (1939, hard sideways) | 30 | **53.3%** (16/30) | **59.3%** (16/27) | **0.0%** (0/3) | **10.0%** (3/30) |
| **Overall** | **100** | **67.0%** (67/100) | **73.6%** (67/91) | **0.0%** (0/9) | **25.0%** (25/100) |

- **Bag-of-rates page-level extraction (ignoring row order, naive regex):** Recall **43.0%**, Precision **53.1%**, F1 **0.475** (`43/100` TP across `81` extracted rate tokens).
- **Combined `benchmark_extractors.py` reading-order report:** `exact_cell_acc = 0.666`, `numeric_acc_within_tol = 0.610` *(transparently decomposed: `year` page-presence = `97/100`, `min_wage` alone = `25/100`!)*, `CER = 0.4114`, `58` invariant flags.
- **Verbatim FRASER legacy OCR corruption specimens (observed on exact form-feed pages):**
  - `WB-267` p. 11 (AZ Row 14, *only miss in upright 1963*): `52½ cents an hour` → `"52*^ cents an hour."`
  - `WB-227` p. 29 (NJ Rows 50–55): `32½¢`, `48¾¢`, `67½¢` → dropped/mangled (`0/3` survived).
  - `WB-227` p. 13 (AZ Rows 36–49): `14/14` rate lines dropped in sideways table output.
  - `WB-167` p. 25 (NH No. 4): ink-smudged year `May 1, 1937` → `'133"'`; `10¼ a day; Do.³¹` → `"10K a day; Do.3i"`.
  - `WB-167` p. 25 (NH No. 5): `31¼¢`, `25¢`, `$3/wk` → entire wage column vanished silently.
  - `WB-167` p. 9 (CA No. 5a): `Hours` & `Minimum-wage rates` headers swapped and Arkansas rows interleaved inside California.

![FRASER Legacy OCR Recall by Bulletin](figures/fig1_fraser_ocr_recall_by_bulletin.png)
![100-Row Gold Corpus & Failure Specimens](figures/fig2_gold_corpus_and_failure_taxonomy.png)

## Claim Ceiling & Limitations (`C2`)
- **Supported claim ceiling: `C2`** — direct empirical audit of public-domain FRASER legacy `.txt` OCR against `100` human-verified rows transcribed directly from scanned PDF images (never copied from `.txt`!).
- **Recommended next polish for journal submission:** blind double-entry re-transcription of `15` random rows (`5` per bulletin) to measure `CER_human`, plus plugging Tesseract / PaddleOCR / Vision-LLM JSON predictions into `code/benchmark_extractors.py`.
- **Cross-bulletin note:** Arkansas 1915 statutory rates appear in all three bulletins (`WB-267`, `WB-227`, `WB-167`), so `check_econ_invariants` flags the cross-document duplicate key (`row_id=77` vs earlier bulletins) as expected.

## Verified Checks & Key Files
- **`pytest -v`:** **`6/6` passed (`1.19s`)** on Python 3.12 / `pytest 9.1.1`.
- `data/gold_sample.json` — **100/100 human-verified rows** (AK, AZ, AR, CA, NH, NJ; effective years `1915–1963`).
- `code/audit_fraser_legacy_ocr.py` — Exact form-feed-matched 1-to-1 FRASER `.txt` page auditor (reads raw FRASER `.txt` from `--txt-dir`; no large raw dumps committed).
- `code/benchmark_extractors.py` + `code/ocr_audit.py` — Multi-extractor evaluation harness.
- `code/generate_ocr_figures.py` — Reproduces `figures/fig1_*.png` and `figures/fig2_*.png`.
- `results/fraser_legacy_ocr_100row_audit.json` & `results/extractor_benchmark_report.json` — Full machine-readable receipts.
- `docs/TRANSCRIPTION_GUIDE.md`, `docs/WORD_BY_WORD_TRANSCRIPTION_WALKTHROUGH.md`, `docs/archival_ocr_methodology_KaTeX.pdf` — Guides & KaTeX methodology sheet.

## Reproduce
```bash
pytest -v
python code/audit_fraser_legacy_ocr.py --gold data/gold_sample.json --txt-dir /path/to/fraser_txt
python code/generate_ocr_figures.py
```
