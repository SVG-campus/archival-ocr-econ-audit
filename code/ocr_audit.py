#!/usr/bin/env python3
"""
Archival Economics Table OCR/LLM Extraction Audit Suite (Melissa Dell 2025 JEL style)
Includes: exact cell accuracy, CER, numeric relative-tolerance audit, row alignment F1,
economic invariant checks, and character-confusion diagnostics (0/O, 1/l/I, 5/S, 8/B).
"""
import json, re
from collections import Counter
from typing import Dict, List, Optional

CONFUSION_GROUPS = [
    {"0", "O", "o"},
    {"1", "l", "I", "|"},
    {"5", "S", "s"},
    {"8", "B"},
    {".", ","},
]

def edit_dist(a: str, b: str) -> int:
    dp = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev, dp[0] = dp[0], i
        for j, cb in enumerate(b, 1):
            cur = dp[j]
            dp[j] = min(dp[j] + 1, dp[j-1] + 1, prev + (0 if ca == cb else 1))
            prev = cur
    return dp[-1]

def parse_num(s: str) -> Optional[float]:
    cleaned = re.sub(r"[$,\s]", "", str(s))
    try:
        return float(cleaned)
    except ValueError:
        return None

def classify_substitution(g: str, p: str) -> str:
    if len(g) == len(p):
        for cg, cp in zip(g, p):
            if cg != cp:
                for grp in CONFUSION_GROUPS:
                    if cg in grp and cp in grp:
                        return f"{cg}->{cp} (glyph_confusion)"
                return "other_sub"
    return "length_mismatch"

def audit_table(
    gold: List[Dict[str, str]],
    pred: List[Dict[str, str]],
    numeric_cols=("min_wage", "year"),
    tol: float = 1e-3,
    skip_illegible: bool = True,
) -> dict:
    """Compare predicted OCR/VLM rows against human-transcribed gold rows."""
    n_gold, n_pred = len(gold), len(pred)
    n = min(n_gold, n_pred)
    hits = cells = chars = errs = num_ok = num_tot = skipped = 0
    diffs = []
    confusions: Counter = Counter()
    for i in range(n):
        for k, gv in gold[i].items():
            g = str(gv).strip()
            if skip_illegible and g == "[?]":
                skipped += 1
                continue
            p = str(pred[i].get(k, "")).strip()
            cells += 1
            chars += max(1, len(g))
            d = edit_dist(g, p)
            errs += d
            if g == p:
                hits += 1
            else:
                tag = classify_substitution(g, p)
                confusions[tag] += 1
                diffs.append({"row": i, "col": k, "gold": g, "ocr": p, "dist": d, "type": tag})
            if k in numeric_cols:
                num_tot += 1
                gn, pn = parse_num(g), parse_num(p)
                if gn is not None and pn is not None and abs(gn - pn) <= tol * max(1.0, abs(gn)):
                    num_ok += 1
    row_prec = n / max(1, n_pred)
    row_rec = n / max(1, n_gold)
    row_f1 = 2 * row_prec * row_rec / max(1e-9, row_prec + row_rec)
    return {
        "rows_gold": n_gold,
        "rows_pred": n_pred,
        "row_alignment_f1": round(row_f1, 4),
        "cells": cells,
        "illegible_skipped": skipped,
        "exact_cell_acc": round(hits / max(1, cells), 4),
        "numeric_acc_within_tol": round(num_ok / max(1, num_tot), 4),
        "cer": round(errs / max(1, chars), 4),
        "confusion_counts": dict(confusions),
        "diffs": diffs,
    }

def check_econ_invariants(
    rows: List[Dict[str, str]],
    year_min: int = 1912,
    year_max: int = 2027,
    wage_min: float = 0.05,
    wage_max: float = 35.0,
) -> List[str]:
    """Domain checksums for U.S. historical state minimum-wage tables (1912 MA first law -> 2027)."""
    flags = []
    seen = set()
    for i, r in enumerate(rows):
        yr = parse_num(r.get("year", ""))
        mw = parse_num(r.get("min_wage", ""))
        st = str(r.get("state", "")).strip()
        if not st:
            flags.append(f"Row {i}: empty state name")
        if yr is None or not (year_min <= yr <= year_max):
            flags.append(f"Row {i}: invalid year '{r.get('year')}'")
        if mw is None or not (wage_min <= mw <= wage_max):
            flags.append(f"Row {i}: suspicious min_wage '{r.get('min_wage')}'")
        key = (st.lower(), str(r.get("year", "")).strip(), str(r.get("occupation_or_coverage", "")).strip().lower())
        if st and key in seen:
            flags.append(f"Row {i}: duplicate key {key}")
        seen.add(key)
    return flags

def validate_gold_template(rows: List[Dict[str, str]]) -> dict:
    """Validate whether a human-transcribed gold file is ready for benchmarking."""
    required = ("source_doc", "page", "state", "year", "min_wage")
    filled = 0
    illegible = 0
    missing_fields = 0
    for r in rows:
        if any(not str(r.get(k, "")).strip() for k in required):
            missing_fields += 1
        elif str(r.get("min_wage", "")).strip() == "[?]":
            illegible += 1
        else:
            filled += 1
    return {
        "total_slots": len(rows),
        "completed_rows": filled,
        "illegible_marked": illegible,
        "incomplete_slots": missing_fields,
        "ready_for_benchmark": filled >= 50,
    }

if __name__ == "__main__":
    g = [
        {"state": "New York", "year": "1968", "min_wage": "1.60"},
        {"state": "Maine", "year": "1968", "min_wage": "1.40"},
        {"state": "California", "year": "1968", "min_wage": "1.65"},
    ]
    p = [
        {"state": "New York", "year": "1968", "min_wage": "1.60"},
        {"state": "Maine", "year": "1968", "min_wage": "1.4O"},
        {"state": "California", "year": "1968", "min_wage": "1.6S"},
    ]
    print(json.dumps({"audit": audit_table(g, p), "invariant_flags": check_econ_invariants(p)}, indent=2))
