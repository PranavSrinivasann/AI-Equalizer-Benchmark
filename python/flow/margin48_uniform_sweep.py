"""Uniform bit-width sweep on the 48-tap filter (same coefficient bits on every tap, offset re-centred),
scored like the margin-guided designs: Phase 8 held-out stream, RTL check, 3 place-and-route seeds.

  python3 python/flow/margin48_uniform_sweep.py
Reads results/phase9/uniform_ablation_screen.csv (4M-symbol screen); writes uniform_sweep_validated.csv.
"""
import csv
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import margin48 as m  # noqa: E402

GRID = [(9, 7), (10, 6), (10, 8), (11, 6), (11, 8), (12, 7), (12, 8), (11, 10), (12, 10)]

if __name__ == "__main__":
    rows = {(int(r["W"]), int(r["f"])): r for r in csv.DictReader((m.OUT / "uniform_ablation_screen.csv").open())}
    jobs = []
    for W, f in GRID:
        r = rows[(W, f)]
        c = {"label": r["label"], "W": W, "F": m.F, "f": [f] * m.T, "t": [0] * m.T, "b": int(r["b"]),
             "proxy_cost": int(r["proxy_cost"]), "pred_ber": None}
        jobs.append((c, 50_000_000, m.tc.TEST_SEED, 3, "validated"))
    out = []
    with Pool(2) as pool:
        for i, row in enumerate(pool.imap_unordered(m._job, jobs), 1):
            out.append(row)
            print(i, len(jobs), row["W"], row["f"][0], row["logic_cells"], row["fmax_median_mhz"], f"{row['ber']:.3e}", flush=True)
    m.write_rows(m.OUT / "uniform_sweep_validated.csv", out)
