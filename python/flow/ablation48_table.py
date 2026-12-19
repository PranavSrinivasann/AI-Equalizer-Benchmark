"""Phase 11: ablation table and plot from the validated 50M-symbol runs (Phase 9 and Phase 11 files)."""
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = Path(__file__).resolve().parents[2] / "results"
CH = sys.argv[1] if len(sys.argv) > 1 else "loss40"       # loss40 (Phase 9 + 11 files) or loss30pkg (Phase 12 files)
SRC = {"loss40": (R / "phase9", R / "phase11"), "loss30pkg": (R / "phase12", R / "phase12")}[CH]
DEST = SRC[1]
pts = []

def load(path, variant, only=None):
    for r in csv.DictReader(open(path)):
        if r.get("rtl") != "PASS" or not r.get("logic_cells"):
            continue
        v = r.get("variant") or variant
        pts.append({"variant": v, "cells": int(r["logic_cells"]), "fmax": float(r["fmax_median_mhz"]),
                    "ber": float(r["ber"]), "der": float(r["der"]), "errors": int(r["bit_errors"]), "label": r["label"]})

load(SRC[0] / "margin48_validated.csv", "both")
for fn in ("uniform_sweep_validated.csv", "uniform_ablation_validated.csv", "uniform_ablation_validated_W10f7.csv"):
    if (SRC[0] / fn).exists():
        load(SRC[0] / fn, "uniform")
load(SRC[1] / "ablation_validated.csv", "?")
seen, uniq = set(), []
for p in pts:
    k = (p["variant"], p["label"])
    if k not in seen:
        seen.add(k); uniq.append(p)
pts = sorted(uniq, key=lambda p: (p["variant"], p["cells"]))
# the Phase 9 baseline (all-Q1.10 hand CSD) sits in margin48_validated as a design with f=10, t=0
base = [p for p in pts if p["cells"] == 5156]
names = {"coef": "coefficient widths only", "trim": "sample trimming only", "both": "both (margin-guided)",
         "mag": "tap magnitude, no margin", "uniform": "uniform widths + offset"}
order = ["uniform", "mag", "trim", "coef", "both"]
rows = []
for v in order:
    vp = [p for p in pts if p["variant"] == v]
    row = {"variant": names[v], "validated_points": len(vp)}
    for lim, key in ((2e-4, "cells_at_ber_2e-4"), (1.5e-4, "cells_at_ber_1.5e-4"), (1e-4, "cells_at_ber_1e-4")):
        ok = [p for p in vp if p["ber"] <= lim]
        b = min(ok, key=lambda p: p["cells"]) if ok else None
        row[key] = b["cells"] if b else None
        row[key.replace("cells", "ber")] = b["ber"] if b else None
        row[key.replace("cells", "fmax")] = b["fmax"] if b else None
        row[key.replace("cells", "der")] = b["der"] if b else None
    rows.append(row)
with open(DEST / "ablation_table.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
with open(DEST / "ablation_points.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(pts[0])); w.writeheader(); w.writerows(pts)
for r in rows:
    print(f"{r['variant']:28s} pts {r['validated_points']:2d}  <=2e-4: {r['cells_at_ber_2e-4']} cells BER {r['ber_at_ber_2e-4']}  <=1.5e-4: {r['cells_at_ber_1.5e-4']}  <=1e-4 (DER<=2e-4): {r['cells_at_ber_1e-4']}")
fig, ax = plt.subplots(figsize=(7.5, 5))
style = {"uniform": ("#888888", "s"), "mag": ("#9467bd", "D"), "trim": ("#d95f02", "v"), "coef": ("#1b9e77", "^"), "both": ("#1f4e9e", "o")}
for v in order:
    vp = sorted([p for p in pts if p["variant"] == v], key=lambda p: p["cells"])
    ax.plot([p["cells"] for p in vp], [p["ber"] for p in vp], marker=style[v][1], color=style[v][0], lw=1.2, ms=5, label=names[v])
ax.axhline(2e-4, color="k", ls="--", lw=0.8); ax.text(min(p["cells"] for p in pts), 2.05e-4, "BER 2e-4", fontsize=8)
ax.axhline(1e-4, color="k", ls=":", lw=0.8); ax.text(min(p["cells"] for p in pts), 1.02e-4, "BER 1e-4 (DER 2e-4)", fontsize=8)
ax.set_yscale("log"); ax.set_xlabel("logic cells (iCE40 UP5K)"); ax.set_ylabel("BER, 100M held-out bits")
lo = min(p["ber"] for p in pts)
ax.set_xlim(min(p["cells"] for p in pts) - 100, 5300); ax.set_ylim(lo * 0.93, 3.2e-4); ax.grid(alpha=0.3, which="both"); ax.legend(fontsize=8)
ax.set_title("48-tap FFE, " + ("40 dB channel" if CH == "loss40" else "second channel") + ": what each width decision buys")
fig.tight_layout(); fig.savefig(DEST / "ablation_ber_vs_cells.png", dpi=150)
