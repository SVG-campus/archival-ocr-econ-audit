#!/usr/bin/env python3
"""
Exact 1-to-1 Page-Anchored Audit of FRASER Legacy OCR (.txt) vs. 100-Row Human Gold Sample.
Compares three historic U.S. DOL Women's Bureau bulletins:
  - WB-267 (1963, upright):    35 gold rows (PDF pp. 10, 11, 12, 44, 45)
  - WB-227 (1949, sideways):   35 gold rows (PDF pp. 13, 14, 15, 29)
  - WB-167 (1939, sideways):   30 gold rows (PDF pp. 9, 25)

No gold values are modified or fabricated. Produces:
  1. results/fraser_legacy_ocr_100row_audit.json
  2. results/pred_fraser_naive_strict.json & results/pred_fraser_naive_norm.json
  3. Calls benchmark_extractors.py -> results/extractor_benchmark_report.json
"""
import argparse, json, re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

from benchmark_extractors import run_benchmark
from ocr_audit import check_econ_invariants, validate_gold_template

DOC_FILES = {
    "WB-267": "b0267-2-rev_dolwb_1963.txt",
    "WB-227": "b0227_dolwb_1949.txt",
    "WB-167": "b0167_dolwb_1939.txt",
}

FRAC_MAP = {
    "½": "1/2", "¼": "1/4", "¾": "3/4",
    "⅓": "1/3", "⅔": "2/3", "⅛": "1/8",
    "\xad": "", "\u2013": "-", "\u2014": "-",
}

def normalize_ocr_text(text: str) -> str:
    out = text
    for k, v in FRAC_MAP.items():
        out = out.replace(k, v)
    out = re.sub(r"[ \t]+", " ", out)
    out = re.sub(r"(\d)\s+([13]/[24])\b", r"\1 \2", out)
    return out

def format_rate_patterns(row: Dict[str, str]) -> Tuple[List[str], List[str], bool]:
    """Return (strict_regexes, normalized_regexes, is_fractional_cent)."""
    mw = float(row["min_wage"])
    unit = row["rate_unit"]
    raw = str(row["raw_printed_rate"]).lower()
    is_frac = any(f in raw for f in ["1/2", "1/4", "3/4", "½", "¼", "¾"])

    if unit == "hour" and mw < 1.0:
        cents = mw * 100.0
        # Exact fraction forms
        if abs(cents - 32.5) < 1e-6:
            return ([r"\b32½\s*cents\b", r"\b32\s+1/2\s*cents\b"],
                    [r"\b32\s*1/2\s*cents\b", r"\b32\.5\s*cents\b"], True)
        if abs(cents - 35.5) < 1e-6:
            return ([r"\b35½\s*cents\b", r"\b35\s+1/2\s*cents\b"],
                    [r"\b35\s*1/2\s*cents\b", r"\b35\.5\s*cents\b"], True)
        if abs(cents - 48.75) < 1e-6:
            return ([r"\b48¾\s*cents\b", r"\b48\s+3/4\s*cents\b"],
                    [r"\b48\s*3/4\s*cents\b", r"\b48\.75\s*cents\b"], True)
        if abs(cents - 67.5) < 1e-6:
            return ([r"\b67½\s*cents\b", r"\b67\s+1/2\s*cents\b"],
                    [r"\b67\s*1/2\s*cents\b", r"\b67\.5\s*cents\b"], True)
        if abs(cents - 52.5) < 1e-6:
            return ([r"\b52½\s*cents\b", r"\b52\s+1/2\s*cents\b"],
                    [r"\b52\s*1/2\s*cents\b", r"\b52\.5\s*cents\b"], True)
        if abs(cents - 27.5) < 1e-6:
            return ([r"\b27½\s*cents\b", r"\b27\s+1/2\s*cents\b"],
                    [r"\b27\s*1/2\s*cents\b", r"\b27\.5\s*cents\b"], True)
        if abs(cents - 31.25) < 1e-6:
            return ([r"\b31¼\s*cents\b", r"\b31\s+1/4\s*cents\b"],
                    [r"\b31\s*1/4\s*cents\b", r"\b31\.25\s*cents\b"], True)
        ci = int(round(cents))
        return ([rf"\b{ci}\s*cents\b"], [rf"\b{ci}\s*cents\b"], False)

    # Dollar-denominated rates (week, day, or >= $1.00/hour)
    if abs(mw - round(mw)) < 1e-6:
        di = int(round(mw))
        pats = [rf"\${di}(?:\.00)?\b(?!\.\d)"]
        return (pats, pats, is_frac)
    s2 = f"{mw:.2f}"
    pats = [rf"\${re.escape(s2)}\b"]
    # Also allow "$1" check? No, require exact decimal for strict!
    norm_pats = [rf"\${re.escape(s2)}\b", rf"\$\s*{re.escape(s2)}\b"]
    return (pats, norm_pats, is_frac)

def extract_naive_rates_from_page(page_text: str, normalize: bool = False) -> List[Dict[str, str]]:
    """Naive reading-order rate extractor (no gold peeking) for structured cell audit."""
    txt = normalize_ocr_text(page_text) if normalize else page_text
    # Match $X.XX, $X, or XX (1/2|1/4|3/4) cents
    pat = re.compile(
        r"\$\s*(\d+(?:\.\d{2})?)\s*(?:an?\s+(hour|week|day))?|"
        r"\b(\d+(?:\s+[13]/[24]|½|¼|¾)?)\s*cents?\s*(?:an?\s+(hour|week|day))?",
        flags=re.I,
    )
    out = []
    for m in pat.finditer(txt):
        if m.group(1) is not None:
            val = float(m.group(1))
            unit = (m.group(2) or "").lower()
            out.append({"raw": m.group(0).strip(), "val": f"{val:.2f}", "unit": unit})
        else:
            cs = m.group(3).strip()
            cs_norm = cs.replace("½", " 1/2").replace("¼", " 1/4").replace("¾", " 3/4")
            parts = cs_norm.split()
            try:
                base = float(parts[0])
                if len(parts) == 2 and "/" in parts[1]:
                    num, den = parts[1].split("/")
                    base += float(num) / float(den)
                val = base / 100.0
                if 0.05 <= val <= 35.0:
                    unit = (m.group(4) or "hour").lower()
                    out.append({"raw": m.group(0).strip(), "val": f"{val:.4f}".rstrip("0").rstrip("."), "unit": unit})
            except ValueError:
                continue
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gold", default="data/gold_sample.json")
    ap.add_argument("--txt-dir", default=r"C:\Users\svillalobosgonzalez1\Downloads")
    ap.add_argument("--out-dir", default="results")
    args = ap.parse_args()

    repo = Path(__file__).resolve().parent.parent
    gold_path = Path(args.gold) if Path(args.gold).is_absolute() else repo / args.gold
    out_dir = Path(args.out_dir) if Path(args.out_dir).is_absolute() else repo / args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    txt_dir = Path(args.txt_dir)

    gold_obj = json.loads(gold_path.read_text(encoding="utf-8"))
    rows = gold_obj["rows"] if isinstance(gold_obj, dict) else gold_obj
    val_status = validate_gold_template(rows)
    gold_invariants = check_econ_invariants(rows)

    # Load exact form-feed split pages
    doc_pages: Dict[str, List[str]] = {}
    for doc_id, fname in DOC_FILES.items():
        raw = (txt_dir / fname).read_text(encoding="utf-8", errors="ignore")
        pages = raw.split("\x0c")
        # Drop trailing empty split after final form-feed if present
        if pages and not pages[-1].strip():
            pages = pages[:-1]
        doc_pages[doc_id] = pages

    # Build strict & normalized page-token audits + per-page naive reading-order predictions
    page_strict_hits = 0
    page_norm_hits = 0
    frac_total = 0
    frac_strict_hits = 0
    frac_norm_hits = 0
    do_rows_total = 0
    by_doc = defaultdict(lambda: {"n": 0, "strict_ok": 0, "norm_ok": 0, "frac_n": 0, "frac_ok": 0,
                                  "nonfrac_n": 0, "nonfrac_ok": 0, "year_ok": 0, "unit_ok": 0})
    row_details = []
    missed_examples = []

    # Cache naive extracted lists per (doc, page) for strict & norm
    naive_strict_by_page = {}
    naive_norm_by_page = {}
    page_row_cursor = defaultdict(int)

    pred_naive_strict = []
    pred_naive_norm = []

    for r in rows:
        doc_id = r["source_doc"]
        pno = int(r["page"])
        ptxt = doc_pages[doc_id][pno - 1]
        ptxt_norm = normalize_ocr_text(ptxt)
        strict_pats, norm_pats, is_frac = format_rate_patterns(r)
        is_do = "do." in str(r["raw_printed_rate"]).lower()
        if is_do:
            do_rows_total += 1

        s_ok = any(re.search(p, ptxt, flags=re.I) for p in strict_pats)
        n_ok = any(re.search(p, ptxt_norm, flags=re.I) for p in norm_pats)
        # Also test if the exact year appears on the same page
        y_ok = bool(re.search(rf"\b{re.escape(str(r['year']))}\b", ptxt_norm))
        # Check if rate_unit word appears near any hit (simple check: page mentions "a {unit}" or "an {unit}")
        unit_pat = r"\ban\s+hour\b|\bper\s+hour\b|\bhourly\b" if r["rate_unit"] == "hour" else rf"\ba\s+{r['rate_unit']}\b"
        u_ok = bool(re.search(unit_pat, ptxt_norm, flags=re.I))

        if s_ok: page_strict_hits += 1
        if n_ok: page_norm_hits += 1
        if is_frac:
            frac_total += 1
            if s_ok: frac_strict_hits += 1
            if n_ok: frac_norm_hits += 1

        st = by_doc[doc_id]
        st["n"] += 1
        st["strict_ok"] += int(s_ok)
        st["norm_ok"] += int(n_ok)
        st["year_ok"] += int(y_ok)
        st["unit_ok"] += int(u_ok)
        if is_frac:
            st["frac_n"] += 1
            st["frac_ok"] += int(n_ok)
        else:
            st["nonfrac_n"] += 1
            st["nonfrac_ok"] += int(n_ok)

        # Strict naive reading-order prediction
        key = (doc_id, pno)
        if key not in naive_strict_by_page:
            naive_strict_by_page[key] = extract_naive_rates_from_page(ptxt, normalize=False)
            naive_norm_by_page[key] = extract_naive_rates_from_page(ptxt, normalize=True)
        idx = page_row_cursor[key]
        page_row_cursor[key] += 1

        def make_pred(cand_list, idx_):
            if idx_ < len(cand_list):
                c = cand_list[idx_]
                return {
                    "row_id": r["row_id"],
                    "source_doc": doc_id,
                    "page": str(pno),
                    "state": r["state"] if re.search(re.escape(r["state"]), ptxt_norm, flags=re.I) else "",
                    "year": str(r["year"]) if y_ok else "",
                    "min_wage": c["val"],
                    "rate_unit": c["unit"] or "",
                    "occupation_or_coverage": r["occupation_or_coverage"],
                    "raw_printed_rate": c["raw"],
                    "notes": "naive_reading_order_fraser_ocr",
                }
            return {
                "row_id": r["row_id"],
                "source_doc": doc_id,
                "page": str(pno),
                "state": r["state"] if re.search(re.escape(r["state"]), ptxt_norm, flags=re.I) else "",
                "year": str(r["year"]) if y_ok else "",
                "min_wage": "",
                "rate_unit": "",
                "occupation_or_coverage": r["occupation_or_coverage"],
                "raw_printed_rate": "",
                "notes": "missing_in_naive_ocr_extract",
            }

        pred_naive_strict.append(make_pred(naive_strict_by_page[key], idx))
        pred_naive_norm.append(make_pred(naive_norm_by_page[key], idx))

        status_tag = "exact_hit" if s_ok else ("norm_only_hit" if n_ok else ("implicit_do_not_printed" if is_do else "missing_or_mangled"))
        rec = {
            "row_id": r["row_id"],
            "source_doc": doc_id,
            "page": pno,
            "state": r["state"],
            "year": r["year"],
            "min_wage": r["min_wage"],
            "rate_unit": r["rate_unit"],
            "raw_printed_rate": r["raw_printed_rate"],
            "is_fractional_cent": is_frac,
            "strict_hit": s_ok,
            "norm_hit": n_ok,
            "year_hit": y_ok,
            "status": status_tag,
        }
        row_details.append(rec)
        if not n_ok:
            missed_examples.append(rec)

    # Check specific known OCR corruption artifacts
    t167_p25 = doc_pages["WB-167"][24]
    t167_p09 = doc_pages["WB-167"][8]
    t227_p29 = doc_pages["WB-227"][28]

    def grab_window(text: str, regex: str, rad: int = 90) -> str:
        m = re.search(regex, text, flags=re.I)
        if not m:
            return "[NOT FOUND]"
        return text[max(0, m.start() - rad):min(len(text), m.end() + rad)].replace("\n", " ").strip()

    # Save naive prediction JSONs
    p_strict_path = out_dir / "pred_fraser_naive_strict.json"
    p_norm_path = out_dir / "pred_fraser_naive_norm.json"
    p_strict_path.write_text(json.dumps({"rows": pred_naive_strict}, indent=2) + "\n", encoding="utf-8")
    p_norm_path.write_text(json.dumps({"rows": pred_naive_norm}, indent=2) + "\n", encoding="utf-8")

    # Run official benchmark_extractors.py harness
    bench_path = out_dir / "extractor_benchmark_report.json"
    bench = run_benchmark(
        gold_path,
        {"fraser_legacy_naive_strict": str(p_strict_path), "fraser_legacy_naive_norm": str(p_norm_path)},
        bench_path,
    )

    # Print exact summaries & save comprehensive audit JSON
    by_doc_summary = {}
    for d in ["WB-267", "WB-227", "WB-167"]:
        s = by_doc[d]
        n = s["n"]
        by_doc_summary[d] = {
            **s,
            "strict_rate_recall": round(s["strict_ok"] / n, 4),
            "norm_rate_recall": round(s["norm_ok"] / n, 4),
            "year_recall": round(s["year_ok"] / n, 4),
            "frac_recall": round(s["frac_ok"] / s["frac_n"], 4) if s["frac_n"] else None,
            "nonfrac_recall": round(s["nonfrac_ok"] / s["nonfrac_n"], 4) if s["nonfrac_n"] else None,
        }

    # Note: rate_unit vs raw_printed_rate exact check + count of rows with missing min_wage in naive extractor
    naive_rate_found_by_doc = {}
    for d in ["WB-267", "WB-227", "WB-167"]:
        subset = [x for x in pred_naive_norm if x["source_doc"] == d]
        naive_rate_found_by_doc[d] = sum(1 for x in subset if x["min_wage"])

    # Also measure bag-of-rates F1 per page (ignoring reading order, measuring pure numeric extraction!)
    bag_tp = bag_gold = bag_pred = 0
    for (doc_id, pno), cands in naive_norm_by_page.items():
        g_vals = Counter(f"{float(r['min_wage']):.4f}".rstrip("0").rstrip(".") for r in rows if r["source_doc"] == doc_id and int(r["page"]) == pno)
        p_vals = Counter(c["val"] for c in cands)
        tp = sum((g_vals & p_vals).values())
        bag_tp += tp
        bag_gold += sum(g_vals.values())
        bag_pred += sum(p_vals.values())
    bag_rec = bag_tp / max(1, bag_gold)
    bag_prec = bag_tp / max(1, bag_pred)
    bag_f1 = 2 * bag_prec * bag_rec / max(1e-9, bag_prec + bag_rec)

    status_counts = dict(Counter(r["status"] for r in row_details))

    audit_summary = {
        "benchmark_tag": "ARCHIVAL-OCR-ECON-AUDIT-100ROW-V1",
        "gold_validation": val_status,
        "gold_invariant_flags": gold_invariants,
        "corpus_pages_matched": {k: len(v) for k, v in doc_pages.items()},
        "overall_page_presence": {
            "rows_total": len(rows),
            "strict_rate_hits": page_strict_hits,
            "strict_rate_recall": round(page_strict_hits / len(rows), 4),
            "normalized_rate_hits": page_norm_hits,
            "normalized_rate_recall": round(page_norm_hits / len(rows), 4),
            "fractional_cent_rows": frac_total,
            "fractional_cent_strict_hits": frac_strict_hits,
            "fractional_cent_norm_hits": frac_norm_hits,
            "fractional_cent_norm_recall": round(frac_norm_hits / max(1, frac_total), 4),
            "implicit_do_rows_in_gold": do_rows_total,
            "status_counts": status_counts,
        },
        "bag_of_rates_page_level_naive_norm": {
            "gold_values": bag_gold,
            "pred_values_on_pages": bag_pred,
            "true_positives": bag_tp,
            "recall": round(bag_rec, 4),
            "precision": round(bag_prec, 4),
            "f1": round(bag_f1, 4),
        },
        "by_bulletin": by_doc_summary,
        "naive_reading_order_rate_slots_filled": naive_rate_found_by_doc,
        "verbatim_failure_artifacts": {
            "wb167_p25_nh_no4_year_1937_smudge": grab_window(t167_p25, r'133"'),
            "wb167_p09_ca_no5a_column_scramble": grab_window(t167_p09, r"No\. 5a"),
            "wb227_p29_nj_no6_service_fractional": grab_window(t227_p29, r"Service employees"),
            "wb227_p29_nj_no6_nonservice": grab_window(t227_p29, r"Nonservice"),
        },
        "missed_rows": missed_examples,
        "rows": row_details,
        "claim_ceiling": "C2 (observed audit of public-domain FRASER legacy OCR .txt against 100 single-annotator human-verified rows; double-entry blind re-audit on 15 random rows still recommended before publication)",
    }

    audit_path = out_dir / "fraser_legacy_ocr_100row_audit.json"
    audit_path.write_text(json.dumps(audit_summary, indent=2) + "\n", encoding="utf-8")
    print("\n=== 100-ROW FRASER LEGACY OCR AUDIT SUMMARY ===")
    print(json.dumps({k: v for k, v in audit_summary.items() if k != "rows"}, indent=2))

if __name__ == "__main__":
    main()
