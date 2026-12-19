"""Phase 13: BER-vs-logic plot for both channels (and the combined ablation table)."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = Path(__file__).resolve().parents[2] / "results"
OUT = R / "phase13"
chan = {"40 dB channel": R / "phase11" / "ablation_points.csv", "Second channel": R / "phase12" / "ablation_points.csv"}
names = {"coef": "coefficient widths only", "trim": "sample trimming only", "both": "both (margin-guided)",
         "mag": "tap magnitude, no margin", "uniform": "uniform widths + offset"}
style = {"uniform": ("#888888", "s"), "mag": ("#9467bd", "D"), "trim": ("#d95f02", "v"), "coef": ("#1b9e77", "^"), "both": ("#1f4e9e", "o")}

fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), sharey=True)
for ax, (title, path) in zip(axes, chan.items()):
    pts = list(csv.DictReader(open(path)))
    for v in ("uniform", "both"):                     # headline comparison: the other variants are in the ablation plots
        vp = sorted([p for p in pts if p["variant"] == v], key=lambda p: int(p["cells"]))
        ax.plot([int(p["cells"]) for p in vp], [float(p["ber"]) for p in vp], marker=style[v][1], color=style[v][0], lw=1.3, ms=5, label=names[v])
    ax.axhline(2e-4, color="k", ls="--", lw=0.8); ax.axhline(1e-4, color="k", ls=":", lw=0.8)
    ax.set_yscale("log"); ax.set_title(title); ax.set_xlabel("logic cells (iCE40 UP5K)"); ax.grid(alpha=0.3, which="both")
    ax.text(0.99, 2.07e-4, "BER 2e-4", transform=ax.get_yaxis_transform(), ha="right", fontsize=8)
    ax.text(0.01, 1.03e-4, "BER 1e-4 (DER 2e-4)", transform=ax.get_yaxis_transform(), ha="left", fontsize=8, va="bottom")
axes[0].set_ylabel("BER, 100M held-out bits"); axes[0].legend(fontsize=8, loc="upper right", bbox_to_anchor=(1, 0.9))
axes[0].set_ylim(0.85e-4, 3.2e-4)
fig.tight_layout(); fig.savefig(OUT / "ber_vs_logic_both_channels.png", dpi=150)

rows = []
for title, d in (("40 dB channel", R / "phase11"), ("Second channel", R / "phase12")):
    for r in csv.DictReader(open(d / "ablation_table.csv")):
        rows.append({"channel": title, **r})
with open(OUT / "ablation_both_channels.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), "rows")
