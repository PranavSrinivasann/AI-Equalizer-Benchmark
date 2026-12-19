"""Phase 11: what do per-tap coefficient widths, sample trimming and the decision margin each contribute?

48-tap FFE, 40 dB channel, P12 start.  Variants (all keep the output offset b re-centred):

  coef    margin-guided greedy search that may only remove coefficient fraction bits f[k] (no sample trimming)
  trim    margin-guided greedy search that may only drop sample LSBs t[k] (coefficients stay Q1.10)
  both    the Phase 9 search (results/phase9), reused
  mag     NO margin: widths set by tap magnitude |c_k| with a few global knobs (swept), screened by BER
  uniform same widths on every tap (Phase 9), reused

  python3 python/flow/ablation48.py search | pick | magnitude | screen | validate | table
"""
import argparse
import csv
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE)]
import margin48 as m48  # noqa: E402
import margin_design as md  # noqa: E402
import tap_compare as tc  # noqa: E402

OUT = ROOT / "results" / "phase11"
m48.OUT = OUT
T, F = m48.T, m48.F
LIMS = (1.9e-4, 1.35e-4)           # screen BER limits used to pick designs for validation (--lims)
MAG_LO = 1.0e-4


class Restricted(m48.Search):
    allow = ("f", "t")

    def moves(self, f, t):
        out = []
        if "f" in self.allow:
            for k in range(T):
                if f[k] > 2:
                    g = list(f); g[k] -= 1
                    out.append((g, list(t)))
        if "t" in self.allow:
            for k in range(1, T):
                if t[k] < self.W - 3:
                    u = list(t); u[k] += 1
                    out.append((list(f), u))
        res, seen = [], set()
        for g, u in out:
            nd = self.design(g, u).normalized()
            key = (tuple(nd.f), tuple(nd.t))
            if key not in seen and key != (tuple(f), tuple(t)):
                seen.add(key); res.append(nd)
        return res


def _search_job(a):
    variant, W = a
    ctx = m48.setup()
    S = Restricted(ctx, W)
    S.allow = ("f",) if variant == "coef" else ("t",)
    path = S.run(log=lambda s: print(variant, s, flush=True))
    (OUT / f"ablation_path_{variant}_W{W}.json").write_text(json.dumps(path) + "\n")
    print(variant, W, len(path), "points", flush=True)


def cmd_search():
    with Pool(2) as pool:
        pool.map(_search_job, [("coef", 12), ("trim", 12), ("coef", 10), ("trim", 10)], chunksize=1)


def pareto(pts, max_pred=3e-4, n=12):
    pts = sorted([p for p in pts if p["pred_ber"] <= max_pred], key=lambda p: (p["proxy_cost"], p["pred_ber"]))
    front, best = [], 1.0
    for p in pts:
        if p["pred_ber"] < best:
            front.append(p); best = p["pred_ber"]
    if len(front) > n:
        idx = sorted({round(i * (len(front) - 1) / (n - 1)) for i in range(n)})
        front = [front[i] for i in idx]
    return front


def cmd_pick():
    for v in ("coef", "trim"):
        pts = []
        for p in sorted(OUT.glob(f"ablation_path_{v}_W*.json")):
            pts += json.loads(p.read_text())
        fr = pareto(pts)
        (OUT / f"ablation_candidates_{v}.json").write_text(json.dumps(fr, indent=1) + "\n")
        print(v, len(fr), "candidates cost", fr[0]["proxy_cost"], "->", fr[-1]["proxy_cost"])


def cmd_magnitude():
    """Magnitude rule: f[k] = fmax - r*log2(cmax/|c_k|), t[k] = floor(q*log2(cmax/|c_k|)), no margin used."""
    ctx = m48.setup()
    c = np.array([float(v) for v in ctx["d"]["float"]])
    lg = np.log2(np.max(np.abs(c)) / np.maximum(np.abs(c), 2.0 ** -10))
    designs, meta = {}, {}
    for W in (10, 11, 12):
        S = Restricted(ctx, W)
        for fmax in range(5, 11):
            for r in (0.0, 0.1, 0.2, 0.3, 0.5):
                for q in (0.0, 0.1, 0.2, 0.3, 0.5):
                    f = [int(min(10, max(2, round(fmax - r * l)))) for l in lg]
                    t = [int(min(W - 3, math.floor(q * l))) for l in lg]
                    parts = [S.contrib(k, f[k], t[k]).astype(np.int64) for k in range(T)]
                    nd0 = S.design(f, t).normalized()
                    parts = [S.contrib(k, nd0.f[k], nd0.t[k]).astype(np.int64) for k in range(T)]
                    b, _ = S.exact(sum(parts), None)
                    d = S.design(nd0.f, nd0.t, b).normalized()
                    key = d.key()
                    if key in meta:
                        continue
                    designs[key] = d
                    meta[key] = {"W": W, "fmax": fmax, "r": r, "q": q}
    acc, pos = m48.count_errors(ctx, designs, 4_000_000, m48.SCREEN_SEED)
    rows = []
    for key, d in designs.items():
        be, _ = acc[key]
        rows.append({**meta[key], "proxy_cost": md.csd_cost(d)[0], "bit_errors": be, "ber": be / (2 * pos),
                     "label": d.label(), "W_": d.W, "F": d.F, "f": d.f, "t": d.t, "b": d.b})
    rows.sort(key=lambda r: r["proxy_cost"])
    m48.write_rows_plain(OUT / "ablation_magnitude_screen.csv", rows)
    cands, best = [], 1.0
    for r in rows:
        if r["ber"] < best and r["ber"] <= 3e-4:
            cands.append({"label": r["label"], "W": r["W"], "F": F, "f": r["f"], "t": r["t"], "b": r["b"],
                          "proxy_cost": r["proxy_cost"], "pred_ber": r["ber"]})
            best = r["ber"]
    (OUT / "ablation_candidates_mag.json").write_text(json.dumps(cands, indent=1) + "\n")
    print(len(rows), "designs,", len(cands), "on the BER-vs-proxy frontier")
    for r in rows[:40]:
        print(r["W"], r["fmax"], r["r"], r["q"], r["proxy_cost"], "%.3e" % r["ber"])


def cmd_screen():
    jobs = []
    for v in ("coef", "trim", "mag"):
        cands = json.loads((OUT / f"ablation_candidates_{v}.json").read_text())
        if v == "mag" and len(cands) > 14:                     # frontier of the sweep: keep the part near the limit
            cands = [c for c in cands if MAG_LO <= c["pred_ber"] <= 3e-4]
            idx = sorted({round(i * (len(cands) - 1) / 13) for i in range(14)})
            cands = [cands[i] for i in idx]
        jobs += [(c, 4_000_000, m48.SCREEN_SEED, 1, f"_screen_{v}") for c in cands]
    rows = m48.run_jobs(jobs)
    m48.write_rows(OUT / "ablation_screen.csv", rows)


def variant_of(row):
    return next(v for v in ("coef", "trim", "mag") if (OUT / f"_screen_{v}" / row["label"]).exists())


def cmd_validate():
    rows = list(csv.DictReader((OUT / "ablation_screen.csv").open()))
    jobs = []
    for v in ("coef", "trim", "mag"):
        rv = [r for r in rows if r["rtl"] == "PASS" and (OUT / f"_screen_{v}" / r["label"]).exists()]
        for lim in LIMS:
            ok = sorted([r for r in rv if float(r["ber"]) <= lim], key=lambda r: int(float(r["logic_cells"])))[:2]
            for r in ok:
                d = md.from_label(r["label"], None)
                jobs.append(({"label": r["label"], "W": d.W, "F": d.F, "f": d.f, "t": d.t, "b": d.b,
                              "proxy_cost": None, "pred_ber": None, "variant": v}, 50_000_000, tc.TEST_SEED, 3, f"validated_{v}"))
    seen, uj = set(), []
    for j in jobs:
        if j[0]["label"] not in seen:
            seen.add(j[0]["label"]); uj.append(j)
    res = m48.run_jobs(uj)
    for r in res:
        r["variant"] = next(j[0]["variant"] for j in uj if j[0]["label"] == r["label"])
    m48.write_rows(OUT / "ablation_validated.csv", res)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["search", "pick", "magnitude", "screen", "validate"])
    ap.add_argument("--channel", default="")
    ap.add_argument("--lims", default="")
    ap.add_argument("--mag-lo", type=float, default=0)
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    if a.channel:
        m48.LEVEL = a.channel
        tc.OUT = ROOT / a.out
        m48.BASE = ROOT / a.out / f"tap_compare_{a.channel}.json"
    if a.lims:
        LIMS = tuple(float(v) for v in a.lims.split(","))
    if a.mag_lo:
        MAG_LO = a.mag_lo
    if a.out:
        OUT = ROOT / a.out
        m48.OUT = OUT
    OUT.mkdir(parents=True, exist_ok=True)
    {"search": cmd_search, "pick": cmd_pick, "magnitude": cmd_magnitude, "screen": cmd_screen, "validate": cmd_validate}[a.cmd]()
