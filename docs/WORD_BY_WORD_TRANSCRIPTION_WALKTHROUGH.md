# Exact Word-by-Word, Page-by-Page Transcription Walkthrough (100 Gold Rows)

> **Golden Integrity Rule:** Type **every number directly from the PDF image** (never copy-paste from `.txt` files!). Why? Because we already proved FRASER's legacy `.txt` OCR (`b0167_dolwb_1939.txt`) drops entire wage columns on sideways tables — **that difference IS your research finding!**
>
> **File to edit:** Copy `data/gold_sample_template.json` → **`data/gold_sample.json`**.
> Fill **100 rows total**:
> - **Rows 1–35:** `WB-267` (`b0267-2-rev_dolwb_1963.pdf`, 115 pp.) — *cleanest upright print, easiest start!*
> - **Rows 36–70:** `WB-227` (`b0227_dolwb_1949.pdf`, 61 pp.) — *post-WWII, sideways (rotate 90° clockwise)*
> - **Rows 71–100:** `WB-167` (`b0167_dolwb_1939.pdf`, 45 pp.) — *hard pre-WWII scan, sideways (rotate 90° clockwise)*
>
> **How to rotate a PDF:** Open the PDF in Chrome, Edge, or Adobe → click the **Rotate clockwise** button (`Ctrl+Shift+]` in Adobe / toolbar icon in Edge/Chrome) once so the table title reads horizontally across the top.

---

## Global Field Formatting Rules (Apply to Every Single Row)

| JSON Field | Exact Rule | Example |
| --- | --- | --- |
| `source_doc` | Exactly `"WB-267"`, `"WB-227"`, or `"WB-167"` | `"WB-267"` |
| `page` | **PDF viewer page number** (put printed page in `notes` if helpful) | `"10"` |
| `state` | Full state name, no colon | `"New Jersey"` |
| `year` | 4-digit effective year for **that exact rate line** | `"1963"` |
| `min_wage` | Decimal USD with **NO `$` sign**, 2 decimals (if fractional cent like `32½¢`, write `"0.325"`; if `27½¢`, write `"0.275"`; if `48¾¢`, write `"0.4875"`; if `52½¢`, write `"0.525"`; if `67½¢`, write `"0.675"`) | `"1.65"` |
| `rate_unit` | Exactly `"hour"`, `"week"`, or `"day"` — **never silently convert!** | `"hour"` |
| `occupation_or_coverage` | Industry + worker class copied verbatim from cols 2 & 3 | `"Beauty Culture — Operators (after 6 mos)"` |
| `raw_printed_rate` | **Exact literal characters** printed inside column 4 (`Minimum-wage rates`) | `"$1.65 an hour"` |
| `notes` | Effective date phrase, hours (`40 a week`), printed page, or `"[illegible]"` | `"Until Sept. 3, 1963; Over 8 a day, 40 a week; printed p. 2"` |
| **Unreadable cell?** | Write **`"[?]"`** in `min_wage` (never guess!) | `"[?]"` |

> **Skip lines that are formulas/prose, NOT dollar rates** (e.g., skip `"1½ times regular rate"`, `"Pro rata"`, `"Weekly rate prorated"`, `"90 percent of the applicable minimum rate"`, `"5 cents an hour less than basic minimum wage"`, and `"…do."` repeat rows unless you resolve `"do."` cleanly into its own row with `"do."` noted in `raw_printed_rate`).

---

## PART 1: Rows 1–35 — `WB-267` (`b0267-2-rev_dolwb_1963.pdf`)
*No rotation needed — already upright!*

### **1A. PDF Page `10` (printed page `2` in top-left corner)**
- **Top Heading:** `ANALYSIS OF STATE MINIMUM-WAGE RATES AND COVERAGE`
- **Column 1 starts:** `ALASKA: Wage fixed in law. Rate effective Feb. 14, 1962.`
- **Column 2 starts:** `Commerce, or other business, or the production of goods or materials.`
- **Column 3 starts:** `All employees:`
- **What to enter (Rows 1–2):**
  - **Row 1:** From phrase `"Until Sept. 3, 1963"` → Column 4 hourly rate (`$1.65 an hour`). Set `year = "1962"`, `rate_unit = "hour"`, `notes = "Effective Feb. 14, 1962; until Sept. 3, 1963; Over 8 a day, 40 a week; printed p. 2"`.
  - **Row 2:** From phrase `"On and after Sept. 3, 1963"` → Column 4 hourly rate. Set `year = "1963"`, `rate_unit = "hour"`.
  - **STOP** on PDF p. 10 after that line! (Skip `"Overtime: 1½ times regular rate"`.)

### **1B. PDF Page `11` (printed page `3` in bottom-left corner)**
- **Top Heading:** *(no repeated title — table starts with header row `State, title and number of order, and effective date`)*
- **Block 1 — `ARIZONA: Laundry and Drycleaning Industry, No. 2-A, Sept. 12, 1948.`**
  - **Row 3:** `Drycleaning — Weekly rate` (`year = "1948"`, `rate_unit = "week"`, `Hours = "36 to 40 a week"`)
  - **Row 4:** `Drycleaning — Hourly rate` (`year = "1948"`, `rate_unit = "hour"`)
  - **Row 5:** `Laundry — Weekly rate` (`year = "1948"`, `rate_unit = "week"`)
  - **Row 6:** `Laundry — Hourly rate` (`year = "1948"`, `rate_unit = "hour"`)
  - **Row 7:** `Part time — Drycleaning` (`year = "1948"`, `rate_unit = "hour"`, `Hours = "Less than 36 a week"`)
  - **Row 8:** `Part time — Laundry` (`year = "1948"`, `rate_unit = "hour"`)
  - *(Skip `"If voluntarily absent — do."` and `"90 percent of the applicable minimum rate"`.)*
- **Block 2 — `Retail Trades Industry, No. 1-B, Aug. 10, 1954.`**
  - **Row 9:** `Full time — Experienced (1 year in industry)` (`year = "1954"`, `rate_unit = "week"`)
  - **Row 10:** `Full time — Inexperienced: First 6 months` (`year = "1954"`, `rate_unit = "week"`)
  - **Row 11:** `Full time — Inexperienced: Second 6 months` (`year = "1954"`, `rate_unit = "week"`)
  - **Row 12:** `Part time — Experienced (1 year in industry)` (`year = "1954"`, `rate_unit = "hour"`)
  - **Row 13:** `Part time — Inexperienced: First 6 months` (`year = "1954"`, `rate_unit = "hour"`)
  - **Row 14:** `Part time — Inexperienced: Second 6 months` (`year = "1954"`, `rate_unit = "hour"`)
  - **STOP** at `"See footnotes at end of table."`!

### **1C. PDF Page `12` (printed page `4` in top-left corner)**
- **Top Heading:** `ANALYSIS OF STATE MINIMUM-WAGE RATES AND COVERAGE—Continued`
- **Column 1 starts:** `ARKANSAS: Wage fixed in law. Mar. 20, 1915, amended by Act 217 (L. 1953) and Act 34 (L. 1955).`
- **What to enter (Rows 15–16):**
  - **Row 15:** `Females — Experienced` (`year = "1915"`, `rate_unit = "day"`, `Hours = "8 a day, 6 days a week"`)
  - **Row 16:** `Females — Inexperienced (6 months)` (`year = "1915"`, `rate_unit = "day"`)
  - *(Skip `"Overtime ... 1½ times"` and `"Pro rata"`.)*

### **1D. PDF Page `44` (printed page `36` in top-left corner) — NEW JERSEY!**
- **Top Heading:** `ANALYSIS OF STATE MINIMUM-WAGE RATES AND COVERAGE—Continued`
- **Block 1 — `NEW JERSEY: Beauty Culture Occupations, No. 12, May 17, 1961.`**
  - **Row 17:** `Operators — After 6 months in establishment` (`year = "1961"`, `rate_unit = "hour"`)
  - **Row 18:** `Operators — First 6 months in establishment` (`year = "1961"`, `rate_unit = "hour"`)
  - **Row 19:** `Other beauty culture occupations` (`year = "1961"`, `rate_unit = "hour"`)
  - **Row 20:** `Maids, cleaning women, porters or shoeshine boys` (`year = "1961"`, `rate_unit = "hour"`)
  - **Row 21:** `On senior student or temporary permit` (`year = "1961"`, `rate_unit = "hour"`)
- **Block 2 — `Laundry and Cleaning and Dyeing Occupations, No. 13, Dec. 3, 1962.`**
  - **Row 22:** `Women and minors — Until May 1, 1963` (`year = "1962"`, `rate_unit = "hour"`)
  - **Row 23:** `Women and minors — Between May 1, 1963 and December 3, 1963` (`year = "1963"`, `rate_unit = "hour"`)
  - **Row 24:** `Women and minors — December 3, 1963` (`year = "1963"`, `rate_unit = "hour"`)
  - *(Skip `"Learners: 5 cents an hour less..."` and `"Overtime: 1½ times..."`.)*

### **1E. PDF Page `45` (printed page `37`) — Finish Rows 25–35!**
- Open PDF **p. 45** (`Mercantile Occupations, Order No. 11, Oct. 9, 1956`, immediately following p. 44!) and transcribe **the next 11 dollar-denominated rate lines** (continuing straight to **PDF p. 46** if fewer than 11 distinct dollar lines appear on p. 45). Record the exact `state`, `year`, `raw_printed_rate`, and `page` for each!

---

## PART 2: Rows 36–70 — `WB-227` (`b0227_dolwb_1949.pdf`)
*Rotate PDF **90° clockwise** so the title reads across the top!*

### **2A. PDF Page `13` (printed page `10` in top-right corner)**
- **Top Heading:** `ANALYSIS OF STATE MINIMUM-WAGE ORDERS EFFECTIVE SINCE 1942`
- *(Skip `Alaska: No change in law.`)*
- **Block 1 — `Arizona: No. 1-A, Directory, Apr. 17, 1943. Mandatory, June 17, 1943.`** (`Retail`)
  - **Row 36:** `Experienced — weekly` (`year = "1943"`, `rate_unit = "week"`)
  - **Row 37:** `Experienced — hourly` (`year = "1943"`, `rate_unit = "hour"`, `Hours = "Less than 4 days a week, 8 hours each"`)
  - **Row 38:** `Inexperienced: First 6 months — weekly` (`year = "1943"`, `rate_unit = "week"`)
  - **Row 39:** `Inexperienced: First 6 months — hourly` (`year = "1943"`, `rate_unit = "hour"`)
  - **Row 40:** `Inexperienced: Second 6 months — weekly` (`year = "1943"`, `rate_unit = "week"`)
  - **Row 41:** `Inexperienced: Second 6 months — hourly` (`year = "1943"`, `rate_unit = "hour"`)
  - *(Skip `"Full-time employee ... Weekly rate prorated"`.)*
- **Block 2 — `Arizona: No. 2-A, Directory, July 12, 1948. Mandatory, Sept. 12, 1948.`** (`Laundry and dry cleaning`)
  - **Row 42:** `In laundry industry — weekly` (`year = "1948"`, `rate_unit = "week"`, `Hours = "36 a week"`)
  - **Row 43:** `In laundry industry — hourly` (`year = "1948"`, `rate_unit = "hour"`)
  - **Row 44:** `In laundry industry — Part time` (`year = "1948"`, `rate_unit = "hour"`, `Hours = "Less than 36 a week"`)
  - **Row 45:** `In dry cleaning industry — weekly` (`year = "1948"`, `rate_unit = "week"`)
  - **Row 46:** `In dry cleaning industry — hourly` (`year = "1948"`, `rate_unit = "hour"`)
  - **Row 47:** `In dry cleaning industry — Part time` (`year = "1948"`, `rate_unit = "hour"`)
- **Block 3 — `Arkansas: Mar. 20, 1915. Wage fixed in law.`**
  - **Row 48:** `Females — Experienced` (`year = "1915"`, `rate_unit = "day"`)
  - **Row 49:** `Females — Inexperienced (6 months)` (`year = "1915"`, `rate_unit = "day"`)

### **2B. PDF Page `29` (printed page `26` in top-right corner) — NEW JERSEY!**
- **Top Heading:** `ANALYSIS OF STATE MINIMUM-WAGE ORDERS EFFECTIVE SINCE 1942 — Continued`
- *(Skip `New Jersey: No. 5, Jan. 10, 1943 — Beauty culture (For provisions see Bull. 191, p. 30.)`)*
- **Block 1 — `New Jersey: No. 6, Aug. 13, 1943.`** (`Restaurant`)
  - **Row 50:** `Service employees — 24 up to 48 a week` (`year = "1943"`, `rate_unit = "hour"`)
  - **Row 51:** `Service employees — Less than 24 a week` (`year = "1943"`, `rate_unit = "hour"`)
  - **Row 52:** `Service employees — Over 48 a week` (`year = "1943"`, `rate_unit = "hour"`)
  - **Row 53:** `Nonservice employees — 24 up to 48 a week` (`year = "1943"`, `rate_unit = "hour"`)
  - **Row 54:** `Nonservice employees — Less than 24 a week` (`year = "1943"`, `rate_unit = "hour"`)
  - **Row 55:** `Nonservice employees — Over 48 a week` (`year = "1943"`, `rate_unit = "hour"`)
  - **Row 56:** `Split shift / spread of hours exceeds 10 a day` (`year = "1943"`, `rate_unit = "day"`, add `"in addition to applicable minimum wage"` in `notes`)
- **Block 2 — `New Jersey: No. 7, Oct. 23, 1949.`** (`Laundry and cleaning and dyeing`)
  - **Row 57:** `Other than clerks (18 and over) — Zone A` (`year = "1949"`, `rate_unit = "hour"`)
  - **Row 58:** `Other than clerks (18 and over) — Zone B` (`year = "1949"`, `rate_unit = "hour"`)
  - **Row 59:** `Clerks (18 and over)` (`year = "1949"`, `rate_unit = "week"`, `Hours = "30 to 48 a week"`)
  - *(Note `"Minors under 18 — do."` can be skipped or noted.)*

### **2C. PDF Page `14` & `15` (printed pages `11–12`, California!) — Finish Rows 60–70!**
- Flip back to **PDF p. 14** (`California: No. 1 R, June 1, 1947`) and transcribe the **next 11 distinct dollar/cents rate lines** (Rows 60–70), stopping as soon as you hit Row 70!

---

## PART 3: Rows 71–100 — `WB-167` (`b0167_dolwb_1939.pdf`) — **HARD SIDEWAYS SCAN**
*Rotate PDF **90° clockwise**! Remember: **DO NOT touch `b0167_dolwb_1939.txt`!** Legacy OCR dropped half the wage column here!*

### **3A. PDF Page `9` (printed page `3` in bottom-right corner)**
- **Top Heading:** `ANALYSIS OF STATE MINIMUM-WAGE ORDERS`
- **Block 1 — `Arizona: No. 1, Directory, Dec. 1, 1938. Mandatory, Feb. 1, 1939.`** (`Retail`)
  - **Row 71:** `Experienced — weekly` (`year = "1939"`, `rate_unit = "week"`)
  - **Row 72:** `Experienced — hourly` (`year = "1939"`, `rate_unit = "hour"`, `Hours = "Less than 4 days a week, 8 hours each"`)
  - **Row 73:** `Inexperienced: First 6 months — weekly` (`year = "1939"`, `rate_unit = "week"`)
  - **Row 74:** `Inexperienced: First 6 months — hourly` (`year = "1939"`, `rate_unit = "hour"`)
  - **Row 75:** `Inexperienced: Second 6 months — weekly` (`year = "1939"`, `rate_unit = "week"`)
  - **Row 76:** `Inexperienced: Second 6 months — hourly` (`year = "1939"`, `rate_unit = "hour"`)
- **Block 2 — `Arkansas: Mar. 20, 1915. (Wage fixed in law.)`**
  - **Row 77:** `Females — Experienced` (`year = "1915"`, `rate_unit = "day"`)
  - **Row 78:** `Females — Inexperienced (less than 6 months)` (`year = "1915"`, `rate_unit = "day"`)
- **Block 3 — `California: No. 5a, Apr. 8, 1923.`** (`Mercantile`)
  - **Row 79:** `Experienced` (`year = "1923"`, `rate_unit = "week"`)
  - **Row 80:** `Inexperienced: Women — period 1` (`year = "1923"`, `rate_unit = "week"`, first number in `"$12, $14 a week"`)
  - **Row 81:** `Inexperienced: Women — period 2` (`year = "1923"`, `rate_unit = "week"`, second number in `"$12, $14 a week"`)
  - **Row 82:** `Inexperienced: Minors — period 1` (`year = "1923"`, `rate_unit = "week"`, first of 4 values)
  - **Row 83:** `Inexperienced: Minors — period 2` (`year = "1923"`, `rate_unit = "week"`, second of 4 values)
  - **Row 84:** `Inexperienced: Minors — period 3` (`year = "1923"`, `rate_unit = "week"`, third of 4 values)
  - **Row 85:** `Inexperienced: Minors — period 4` (`year = "1923"`, `rate_unit = "week"`, fourth of 4 values)
  - **Row 86:** `Elevator operators (3 weeks)` (`year = "1923"`, `rate_unit = "week"`)
  - **Row 87:** `Part-time: Women` (`year = "1923"`, `rate_unit = "hour"`, `Hours = "Less than 8 a day"`)
  - **Row 88:** `Part-time: Minors (except errand boys)` (`year = "1923"`, `rate_unit = "hour"`, `Hours = "Less than 8 a day"`)

### **3B. PDF Page `25` (printed page `19` in bottom-right corner) — NEW JERSEY & NEW HAMPSHIRE!**
- **Top Heading:** *(continues table from previous page — starts at top with `or curb service; the term "food" includes...`)*
- **Block 1 — `No. 3, Directory, Dec. 1, 1936. No. 1, Mandatory, Oct. 1, 1937.`** *(New Hampshire — Clothing and accessories)*
  - **Row 89:** `Experienced — Winter outfits and men's clothing` (`year = "1937"`, `rate_unit = "hour"`)
  - **Row 90:** `Experienced — Handkerchiefs, aprons, gloves...` (`year = "1937"`, `rate_unit = "hour"`)
  - **Row 91:** `Inexperienced (6 months)` (`year = "1937"`, `rate_unit = "hour"`)
- **Block 2 — `No. 4, Directory, May 1, 1937`** *(Hosiery and knit goods — notice the smudged `"133\""` OCR error! Verify directly from the scan!)*
  - **Row 92:** `Experienced` (`year = "1937"`, `rate_unit = "hour"`)
  - **Row 93:** `Inexperienced (6 months)` (`year = "1937"`, `rate_unit = "hour"`)
- **Block 3 — `No. 5, Directory, Mar. 15, 1938.`** *(Beautician)*
  - **Row 94:** `Licensed hairdressers` (`year = "1938"`, `rate_unit = "hour"`)
  - **Row 95:** `Licensed operators and hairdressers (less than 1 year)` (`year = "1938"`, `rate_unit = "hour"`)
  - **Row 96:** `Apprentices (3 to 6 months)` (`year = "1938"`, `rate_unit = "week"`)
- **Block 4 — `New Jersey: No. 1, Directory, Sept. 6, 1937. Mandatory, July 11, 1938.`** (`Laundry`)
  - **Row 97:** `Zone A (incl. Essex, Middlesex, Union) — weekly` (`year = "1938"`, `rate_unit = "week"`)
  - **Row 98:** `Zone A — hourly` (`year = "1938"`, `rate_unit = "hour"`)
  - **Row 99:** `Zone B (incl. Mercer [Princeton!], Somerset) — hourly` (`year = "1938"`, `rate_unit = "hour"`, put weekly equivalent in `notes`)
  - **Row 100:** `Suburban zone — hourly` (`year = "1938"`, `rate_unit = "hour"`, put weekly equivalent in `notes`)

---

## After Row 100 — Double-Entry Check & Benchmark Run
1. **Next day, blind re-transcribe 15 random rows** (5 per bulletin) into a separate sheet to measure your own `CER_human` (target `< 0.5%`).
2. Save your file as `data/gold_sample.json` and run:
   ```bash
   python code/ocr_audit.py
   python code/benchmark_extractors.py --gold data/gold_sample.json --out results/extractor_benchmark_report.json
   ```
3. Share `data/gold_sample.json` back with me and I will score **FRASER legacy OCR `.txt` files** (already in your `Downloads`!) vs. **Vision-LLM extraction** against your real human gold rows, generate error-rate charts & confusion matrices, and take **`archival-ocr-econ-audit` to a true 100%!**
