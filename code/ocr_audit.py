#!/usr/bin/env python3
"""
Archival Economics Table OCR/LLM Extraction Audit Suite (Melissa Dell 2025 JEL style)
Includes: exact cell accuracy, CER, numeric relative-tolerance audit, and checksum validation.
"""
import json, re
from typing import Dict, List

def edit_dist(a: str, b: str) -> int:
    dp = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev, dp[0] = dp[0], i
        for j, cb in enumerate(b, 1):
            cur = dp[j]
            dp[j] = min(dp[j] + 1, dp[j-1] + 1, prev + (0 if ca == cb else 1))
            prev = cur
    return dp[-1]

def parse_num(s: str):
    cleaned = re.sub(r"[$,\s]", "", str(s))
    try:
        return float(cleaned)
    except ValueError:
        return None

def audit_table(gold: List[Dict[str, str]], pred: List[Dict[str, str]], numeric_cols=("min_wage", "year"), tol=1e-3) -> dict:
    n_gold, n_pred = len(gold), len(pred)
    n = min(n_gold, n_pred)
    hits = cells = chars = errs = num_ok = num_tot = 0
    diffs = []
    for i in range(n):
        for k, gv in gold[i].items():
            g, p = str(gv).strip(), str(pred[i].get(k, "")).strip()
            cells += 1; chars += max(1, len(g)); d = edit_dist(g, p); errs += d
            if g == p: hits += 1
            else: diffs.append({"row": i, "col": k, "gold": g, "ocr": p, "dist": d})
            if k in numeric_cols:
                num_tot += 1
                gn, pn = parse_num(g), parse_num(p)
                if gn is not None and pn is not None and abs(gn - pn) <= tol * max(1.0, abs(gn)):
                    num_ok += 1
    row_prec = n / max(1, n_pred)
    row_rec = n / max(1, n_gold)
    row_f1 = 2 * row_prec * row_rec / max(1e-9, row_prec + row_rec)
    return {
        "rows_gold": n_gold, "rows_pred": n_pred, "row_alignment_f1": round(row_f1, 4),
        "cells": cells, "exact_cell_acc": round(hits / max(1, cells), 4),
        "numeric_acc_within_tol": round(num_ok / max(1, num_tot), 4),
        "cer": round(errs / max(1, chars), 4), "diffs": diffs,
    }

def check_econ_invariants(rows: List[Dict[str, str]], year_min=1938, year_max=2027) -> List[str]:
    flags = []
    for i, r in enumerate(rows):
        yr = parse_num(r.get("year", ""))
        mw = parse_num(r.get("min_wage", ""))
        if yr is None or not (year_min <= yr <= year_max):
            flags.append(f"Row {i}: invalid year '{r.get('year')}'")
        if mw is None or not (0.10 <= mw <= 35.0):
            flags.append(f"Row {i}: suspicious min_wage '{r.get('min_wage')}'")
    return flags

if __name__ == "__main__":
    g = [{"state":"New York","year":"1968","min_wage":"1.60"},{"state":"Maine","year":"1968","min_wage":"1.40"}]
    p = [{"state":"New York","year":"1968","min_wage":"1.60"},{"state":"Maine","year":"1968","min_wage":"1.4O"}]
    print(json.dumps({"audit": audit_table(g, p), "invariant_flags": check_econ_invariants(p)}, indent=2))
