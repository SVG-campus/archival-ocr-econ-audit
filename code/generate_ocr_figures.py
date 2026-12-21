#!/usr/bin/env python3
"""
Generate visually spotless publication-grade figures for archival-ocr-econ-audit (100-row human gold).
"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np

repo = Path(__file__).resolve().parent.parent
audit = json.loads((repo / "results" / "fraser_legacy_ocr_100row_audit.json").read_text(encoding="utf-8"))
gold = json.loads((repo / "data" / "gold_sample.json").read_text(encoding="utf-8"))["rows"]
mw_acc_by_doc = audit["separated_naive_reading_order_accuracy"]["min_wage_only_by_bulletin"]
fig_dir = repo / "figures"
fig_dir.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#334155",
    "axes.linewidth": 0.9,
    "figure.facecolor": "white",
    "axes.facecolor": "#f8fafc",
    "text.parse_math": False,
})

keys = ["WB-267", "WB-227", "WB-167"]

# ---------- FIGURE 1 ----------
docs = ["WB-267\n(1963, upright)\nn = 35", "WB-227\n(1949, sideways)\nn = 35", "WB-167\n(1939, hard sideways)\nn = 30"]
nonfrac = [audit["by_bulletin"][k]["nonfrac_recall"] * 100 for k in keys]
overall = [audit["by_bulletin"][k]["norm_rate_recall"] * 100 for k in keys]
naive_mw = [mw_acc_by_doc[k]["acc"] * 100 for k in keys]
frac = [audit["by_bulletin"][k]["frac_recall"] * 100 for k in keys]

x = np.arange(len(keys))
w = 0.19

fig, ax = plt.subplots(figsize=(10.6, 5.6), dpi=180)
b1 = ax.bar(x - 1.5*w, nonfrac, w, label="Page Recall: Non-fractional rates", color="#1d4ed8", edgecolor="white", linewidth=0.7)
b2 = ax.bar(x - 0.5*w, overall, w, label="Page Recall: All wage rates", color="#0ea5e9", edgecolor="white", linewidth=0.7)
b3 = ax.bar(x + 0.5*w, naive_mw, w, label="Reading-Order min_wage Acc.", color="#f59e0b", edgecolor="white", linewidth=0.7)
b4 = ax.bar(x + 1.5*w, frac, w, label="Page Recall: Fractional-cent rates (0/9)", color="#dc2626", edgecolor="white", linewidth=0.7)

for bars in [b1, b2, b3, b4]:
    for bar in bars:
        h = bar.get_height()
        label = f"{h:.0f}%" if h > 0 else "0%"
        ax.text(bar.get_x() + bar.get_width()/2, h + 2.0, label, ha="center", va="bottom",
                fontsize=8.3, fontweight="bold", color="#0f172a" if h > 0 else "#b91c1c")

ax.set_xticks(x)
ax.set_xticklabels(docs, fontsize=10, fontweight="bold", color="#1e293b")
ax.set_ylabel("Accuracy / Recall (%)", fontsize=10.5, fontweight="bold", color="#1e293b")
ax.set_ylim(0, 118)
ax.grid(axis="y", linestyle="--", alpha=0.45, color="#94a3b8")
ax.set_axisbelow(True)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.set_title("FRASER Legacy OCR Fails on Sideways Tables & Fractional-Cent Minimum Wages\n"
             "100-Row Human-Verified Gold Audit (U.S. DOL Women's Bureau Bulletins 167, 227, 267)",
             fontsize=12.0, fontweight="bold", color="#0f172a", pad=13)
ax.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=8.4, ncol=2)

fig.text(0.5, 0.014,
         "Source: Author's 100-row human transcription of public-domain FRASER PDF scans vs. exact form-feed-matched FRASER legacy .txt OCR pages.\n"
         "Fractional-cent survival: 0/9 overall (WB-267: 0/1, WB-227: 0/5, WB-167: 0/3). Reading-order min_wage accuracy: 25/100 (25.0%).",
         fontsize=7.6, color="#475569", ha="center", va="bottom")

plt.tight_layout(rect=[0.01, 0.06, 0.99, 0.99])
fig1_path = fig_dir / "fig1_fraser_ocr_recall_by_bulletin.png"
fig.savefig(fig1_path, dpi=180)
plt.close(fig)

# ---------- FIGURE 2 ----------
fig, (axL, axR) = plt.subplots(1, 2, figsize=(13.6, 5.8), dpi=180, gridspec_kw={"width_ratios": [0.85, 1.55]})

states = sorted({r["state"] for r in gold})
state_doc = {d: [sum(1 for r in gold if r["state"] == s and r["source_doc"] == d) for s in states] for d in keys}
sx = np.arange(len(states))
axL.bar(sx, state_doc["WB-267"], color="#1d4ed8", label="WB-267 (1963, upright)", edgecolor="white")
axL.bar(sx, state_doc["WB-227"], bottom=state_doc["WB-267"], color="#0ea5e9", label="WB-227 (1949, sideways)", edgecolor="white")
bot3 = np.array(state_doc["WB-267"]) + np.array(state_doc["WB-227"])
axL.bar(sx, state_doc["WB-167"], bottom=bot3, color="#6366f1", label="WB-167 (1939, sideways)", edgecolor="white")

totals = bot3 + np.array(state_doc["WB-167"])
for xi, tot in zip(sx, totals):
    axL.text(xi, tot + 0.6, f"{int(tot)}", ha="center", va="bottom", fontsize=9.2, fontweight="bold", color="#0f172a")

axL.set_xticks(sx)
axL.set_xticklabels([s.replace("New ", "N. ") for s in states], fontsize=9, fontweight="bold", rotation=18, ha="right")
axL.set_ylabel("Human-Verified Gold Rows", fontsize=10, fontweight="bold", color="#1e293b")
axL.set_ylim(0, max(totals) + 7)
axL.set_title("100-Row Gold Corpus Composition\n(6 States, Effective Years 1915–1963)", fontsize=11.3, fontweight="bold", color="#0f172a", pad=10)
axL.legend(loc="upper left", fontsize=8.0, frameon=True, facecolor="white", edgecolor="#cbd5e1")
axL.grid(axis="y", linestyle="--", alpha=0.45, color="#94a3b8")
axL.set_axisbelow(True)
axL.spines["top"].set_visible(False)
axL.spines["right"].set_visible(False)

# Right panel: clean spacious table (zero overlap!)
axR.axis("off")
axR.set_xlim(0, 1)
axR.set_ylim(0, 1)
axR.text(0.01, 0.975, "Verbatim FRASER Legacy OCR Failure Specimens", fontsize=11.5, fontweight="bold", color="#0f172a", va="top")
axR.text(0.01, 0.915, "Exact strings observed on the same form-feed page as each scanned gold table:", fontsize=8.5, color="#475569", va="top")

col_x = [0.02, 0.30, 0.51, 0.77]  # generous column widths: 0.28, 0.21, 0.26, 0.22
y = 0.82
axR.add_patch(plt.Rectangle((0.005, y - 0.012), 0.99, 0.068, facecolor="#1e293b", edgecolor="none"))
for cx, hdr in zip(col_x, ["Source / Field", "True Scan (Gold)", "Legacy OCR Output", "Failure Mode"]):
    axR.text(cx, y + 0.022, hdr, fontsize=8.0, fontweight="bold", color="white", va="center")

specimens = [
    ("WB-267 p.11 | AZ #14",       "52½¢ an hour",       "52*^ cents an hour.",     "Only miss in upright 1963"),
    ("WB-227 p.29 | NJ #50–55",    "32½¢ / 48¾¢ / 67½¢", "[wage tokens dropped]",   "0/3 NJ frac. cents kept"),
    ("WB-227 p.13 | AZ #36–49",    "$16 / 35¢ / $18.72", "[14/14 rows dropped]",    "Sideways col. 4 lost"),
    ("WB-167 p.25 | NH No.4 (yr)", "May 1, 1937",        '133"',                    "Ink smudge broke year"),
    ("WB-167 p.25 | NH No.5 (hr)", "10¼/day; Do.³¹",     "10K a day; Do.3i",        "Fraction & footnote drift"),
    ("WB-167 p.25 | NH No.5 ($)",  "31¼¢ / 25¢ / $3 wk", "[wage col. dropped]",     "3 rows vanished silently"),
    ("WB-167 p.9  | CA No.5a",     "Mercantile cols",    "Hours/Rates scrambled",   "Cross-row AR/CA mix"),
]

y = 0.725
row_h = 0.082
for idx, (src, true_s, ocr_s, note) in enumerate(specimens):
    bg = "#ffffff" if idx % 2 == 0 else "#f1f5f9"
    axR.add_patch(plt.Rectangle((0.005, y - 0.032), 0.99, row_h, facecolor=bg, edgecolor="#cbd5e1", linewidth=0.55))
    axR.text(col_x[0], y + 0.009, src,    fontsize=7.6, color="#0f172a", va="center", fontweight="bold")
    axR.text(col_x[1], y + 0.009, true_s, fontsize=7.6, color="#065f46", va="center")
    axR.text(col_x[2], y + 0.009, ocr_s,  fontsize=7.5, color="#b91c1c", va="center", fontweight="bold")
    axR.text(col_x[3], y + 0.009, note,   fontsize=7.4, color="#334155", va="center")
    y -= 0.088

# Clean bottom takeaway box inside axes bounds
axR.add_patch(FancyBboxPatch((0.012, 0.025), 0.976, 0.095,
                                 boxstyle="round,pad=0.008,rounding_size=0.012",
                                 facecolor="#fef3c7", edgecolor="#f59e0b", linewidth=1.0))
axR.text(0.50, 0.0725,
         "Page-Level Bag-of-Rates (ignoring row order):  Recall = 43.0%   |   Precision = 53.1%   |   F1 = 0.475\n"
         "Implication: Never ingest unverified FRASER legacy .txt wages directly into historical DiD regressions.",
         fontsize=8.0, fontweight="bold", color="#1e293b", ha="center", va="center")

plt.tight_layout(pad=1.5)
fig2_path = fig_dir / "fig2_gold_corpus_and_failure_taxonomy.png"
fig.savefig(fig2_path, dpi=180)
plt.close(fig)

print("REGENERATED SPOTLESS FIGURES:", fig1_path, fig2_path)
