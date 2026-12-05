"""BER versus logic cells for the 48-tap FFE on the 40 dB channel (Phase 9).

Hand-CSD baseline (uniform P12), uniform bit-width sweep (offset re-centred) and margin-guided
designs, all scored on the Phase 8 held-out stream (100,000,200 bits) with real place-and-route.

  python3 python/flow/plot_ber_vs_cells_48.py
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "phase9"
SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
BLUE, ORANGE = "#2a78d6", "#eb6834"


def read(name):
    with (OUT / name).open() as f:
        return [{"cells": int(float(r["logic_cells"])), "ber": float(r["ber"]), "W": int(r["W"]),
                 "t": r["t"], "f": r["f"], "b": int(r["b"])} for r in csv.DictReader(f)]


def main():
    margin = read("margin48_validated.csv")
    base = [r for r in margin if r["cells"] == 5156][0]
    margin = [r for r in margin if r["cells"] != 5156]
    uni = read("uniform_sweep_validated.csv") + read("uniform_ablation_validated.csv") + \
        read("uniform_ablation_validated_W10f7.csv")
    uni = list({(r["W"], r["f"]): r for r in uni}.values())
    uni = [r for r in uni if r["cells"] != 5156 or r["b"] != 0]
    uni.sort(key=lambda r: r["cells"])
    margin.sort(key=lambda r: r["cells"])

    fig, ax = plt.subplots(figsize=(7.6, 4.9), dpi=200, facecolor=SURFACE)
    ax.set_facecolor(SURFACE)
    ax.set_yscale("log")
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2)
    ax.axhline(2e-4, color=INK2, lw=1, ls="--")
    ax.axvline(5280, color=INK2, lw=1, ls=":")

    front, best_b = [], 1.0
    for r in uni:                       # lower envelope: line joins the non-dominated designs only
        if r["ber"] < best_b:
            front.append(r)
            best_b = r["ber"]
    ax.plot([r["cells"] for r in front], [r["ber"] for r in front], color=BLUE, lw=1.6, zorder=2)
    ax.plot([r["cells"] for r in uni], [r["ber"] for r in uni], color=BLUE, lw=0, marker="o", ms=6,
            mfc=BLUE, mec=SURFACE, mew=1.2, label="Uniform bit width (all taps the same, offset re-centred)", zorder=3)
    ax.plot([r["cells"] for r in margin], [r["ber"] for r in margin], color=ORANGE, lw=1.6, marker="s", ms=6,
            mfc=ORANGE, mec=SURFACE, mew=1.2, label="Margin-guided per-tap bit widths", zorder=3)
    ax.plot([base["cells"]], [base["ber"]], marker="D", ms=9, mfc="none", mec=INK, mew=1.7, ls="none",
            label="Hand CSD baseline (uniform P12)", zorder=4)

    ok = [r for r in margin if r["ber"] <= 2e-4]
    best = min(ok, key=lambda r: r["cells"])
    ax.annotate(f"{best['cells']:,} cells", (best["cells"], best["ber"]), textcoords="offset points",
                xytext=(-9, -13), ha="right", fontsize=8.5, color=INK)
    uok = [r for r in uni if r["ber"] <= 2e-4]
    ub = min(uok, key=lambda r: r["cells"])
    ax.annotate(f"{ub['cells']:,} cells", (ub["cells"], ub["ber"]), textcoords="offset points",
                xytext=(10, 9), ha="left", fontsize=8.5, color=INK)
    ax.annotate(f"{base['cells']:,} cells (hand CSD)", (base["cells"], base["ber"]), textcoords="offset points",
                xytext=(-10, -19), ha="right", fontsize=8.5, color=INK)

    ax.set_xlim(2200, 5500)
    ymax = max(r["ber"] for r in uni + margin) * 1.6
    ymin = min(r["ber"] for r in uni + margin) / 1.5
    ax.set_ylim(ymin, min(ymax, 3e-2))
    ax.text(5260, 2.15e-4, "BER limit 2e-4", color=INK2, fontsize=8, ha="right", va="bottom")
    ax.text(5300, 5e-4, "UP5K: 5,280 cells", color=INK2, fontsize=8, ha="left", va="center", rotation=90)
    ax.set_xlabel("Logic cells (iCE40 UP5K; lower is smaller)", color=INK)
    ax.set_ylabel("BER (held-out, 100,000,200 bits)", color=INK)
    ax.set_title("48-tap FFE, 40 dB channel: BER versus logic cells", color=INK, fontsize=11, loc="left")
    leg = ax.legend(frameon=False, loc="upper right", fontsize=8.2)
    for t in leg.get_texts():
        t.set_color(INK)
    fig.tight_layout()
    out = OUT / "ber_vs_cells_loss40_t48.png"
    fig.savefig(out, facecolor=SURFACE)
    print(out)


if __name__ == "__main__":
    main()
