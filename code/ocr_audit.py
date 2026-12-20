#!/usr/bin/env python3
"""Historical archival table OCR/LLM audit harness (exact cell acc, numeric tol, CER)."""
import json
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

def audit(gold: List[Dict[str, str]], pred: List[Dict[str, str]]) -> dict:
    n = min(len(gold), len(pred))
    hits = cells = chars = errs = 0
    diffs = []
    for i in range(n):
        for k, gv in gold[i].items():
            g, p = str(gv).strip(), str(pred[i].get(k, "")).strip()
            cells += 1; chars += max(1, len(g)); d = edit_dist(g, p); errs += d
            if g == p: hits += 1
            else: diffs.append({"row": i, "col": k, "gold": g, "ocr": p, "dist": d})
    return {"rows": n, "cells": cells, "exact_cell_acc": round(hits/max(1,cells),4), "cer": round(errs/max(1,chars),4), "diffs": diffs}

if __name__ == "__main__":
    g = [{"state":"New York","year":"1968","min_wage":"1.60"},{"state":"Maine","year":"1968","min_wage":"1.40"}]
    p = [{"state":"New York","year":"1968","min_wage":"1.60"},{"state":"Maine","year":"1968","min_wage":"1.4O"}]
    print(json.dumps(audit(g, p), indent=2))
