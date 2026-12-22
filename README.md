# archival-ocr-econ-audit

> **Archival Economic History & OCR/VLM Audit Suite (Dell 2025 *JEL* Style)** | **Status:** **100/100 Human Gold + 3-Way Benchmark Complete (`FRASER` vs. `Tesseract 5.4` vs. `Zero-Shot Qwen2.5-VL-7B`, `C2`)**

Apples-to-apples evaluation harness comparing **FRASER legacy `.txt` OCR**, **local Tesseract 5.4.0 (`--psm 6` / `--psm 4`)**, and **zero-shot `Qwen/Qwen2.5-VL-7B-Instruct`** (bf16 on RunPod RTX 4090, `$0.12` total GPU cost, zero gold peeking) against a **100-row human-transcribed gold standard** of historical U.S. DOL Women's Bureau minimum-wage tables (`1915–1963`).

## 3-Way Headline Benchmark (100 Human-Verified Gold Rows)

| Extraction Engine | Bag-of-Rates Precision | Bag-of-Rates Recall | Bag-of-Rates F1 | Reading-Order `min_wage` Acc. | Fractional Cents (`n = 9`) |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Tesseract 5.4.0 (`--psm 6`)** | `28.6%` | `22.0%` | **`24.9%`** | `22.0%` | **`0/9` (`0.0%`)** |
| **Tesseract 5.4.0 (`--psm 4`)** | `37.5%` | `21.0%` | **`26.9%`** | `21.0%` | **`0/9` (`0.0%`)** |
| **FRASER Legacy `.txt` OCR** | `53.1%` | `43.0%` | **`47.5%`** | `25.0%` | **`0/9` (`0.0%`)** |
| **Zero-Shot `Qwen2.5-VL-7B` (raw JSON)** | `64.5%` | `60.0%` | **`62.2%`** | `31.0%` | **`4/9` (`44.4%`)** |
| **Zero-Shot `Qwen2.5-VL-7B` (+ det. unit repair)** | **`71.1%`** | **`69.0%`** | **`70.05%`** | **`51.0%`** | **`5/9` (`55.6%`)** |

*Note on deterministic unit repair:* divides `min_wage >= 1` by `100` whenever `raw_printed_rate` says `"cents"` and drops rows whose `raw_printed_rate` contains explicit overtime/ratio strings (`"1 1/2 times"`, `"double"`, `"pro rata"`, `"90 percent"`, `"50 percent"`) — **zero gold peeking**.

## Key Empirical Findings & Honest Failure Specimens
- **Traditional OCR fails 100% of fractional-cent minimum wages (`0/9`):** FRASER legacy OCR turns `52½¢` into `"52*^ cents"`, smudged year `May 1, 1937` into `'133"'`, `10¼ a day` into `"10K a day"`, drops `14/14` AZ/AR rates on `WB-227 p. 13`, and scrambles `CA No. 5a` headers.
- **Rotation helps Tesseract 5.4.0 on the oldest scan:** on upright-rotated `WB-167` (1939), Tesseract 5 hits `66.7%` page recall (beating FRASER's `53.3%`, even recovering `25 cents an hour` on NH No. 3!), while vertical table rules/dot-leaders hurt `WB-267` (`31–40%` vs. FRASER `97.1%`).
- **Zero-shot `Qwen2.5-VL-7B` dominates — but still requires auditing:**
  - `WB-227 p. 14` truncated at `max_new_tokens=1600` (`0` parsed rows; overtime formulas leaked into JSON).
  - Read `$25.20` as `$25.30` (`WB-267 p. 11`) and `48¾¢` as `49¼¢` (`WB-227 p. 29`).
  - Mislabeled `NH Beautician No. 5` as `"New Jersey"` (`WB-167 p. 25`) and emitted `"National"` (`WB-267 p. 45`).

![3-Way OCR vs Zero-Shot VLM Benchmark](figures/fig3_3way_ocr_vs_vlm_benchmark.png)
![FRASER Legacy OCR Recall by Bulletin](figures/fig1_fraser_ocr_recall_by_bulletin.png)
![100-Row Gold Corpus & Failure Specimens](figures/fig2_gold_corpus_and_failure_taxonomy.png)

## Verified Checks & Claim Ceiling (`C2`)
- **Claim ceiling:** **`C2`** — direct observed audit across public-domain FRASER PDFs (single-annotator human gold; blind 15-row double-entry `CER_human` worksheet ready in `docs/BLIND_15ROW_REAUDIT_SHEET.md`).
- **`pytest -v`:** **`6/6` passed (`1.19s`)**.
- **RunPod zero-idle receipt:** `results/runpod_vlm_zeroshot_receipt.json` (RTX 4090 SECURE, `365.62s`, `\$0.1176` spent, `active_pods = 0, spend_hr = 0.0`).
- **Key scripts:** `code/audit_fraser_legacy_ocr.py`, `code/score_tesseract_and_vlm.py`, `code/vlm_zeroshot_worker.py`, `code/runpod_vlm_zeroshot_launcher.py`, `code/build_3way_comparison.py`.
- **KaTeX Report PDF:** [`docs/archival_ocr_methodology_KaTeX.pdf`](docs/archival_ocr_methodology_KaTeX.pdf) (2-page FRASER audit; `fig3` + `three_way_benchmark_summary.json` live in repo).
