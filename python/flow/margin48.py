"""Margin-guided per-tap bit widths for the 48-tap FFE on the 40 dB channel (Phase 9).

Same idea as margin_design.py (5 taps) applied to the 48-tap data-trained filter of Phase 8:
remove coefficient bits (f[k]) and sample LSBs (t[k]) one at a time where the most hardware
is saved per unit of margin used, with the output offset b re-centring the output.

  python3 python/flow/margin48.py search   [--starts 12 10 9 8]   # greedy paths, one JSON per start W
  python3 python/flow/margin48.py pick                            # Pareto points -> candidates JSON
  python3 python/flow/margin48.py screen                          # 4M symbols, 1 place-and-route seed
  python3 python/flow/margin48.py validate [labels...]            # Phase 8 held-out stream, 3 seeds
  python3 python/flow/margin48.py uniform                         # ablation: same bits on every tap

Design and margin sample use the training stream and a separate margin stream; the Phase 8
held-out stream is only used by `validate`.
"""

import argparse
import csv
import json
import math
import sys
import tempfile
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE)]
import margin_design as md  # noqa: E402
import run_flow  # noqa: E402
import tap_compare as tc  # noqa: E402
from channel.link import decide  # noqa: E402
from run_flow import sweep  # noqa: E402

OUT = ROOT / "results" / "phase9"
BASE = ROOT / "results" / "phase8" / "tap_compare_loss40.json"
LEVEL = "loss40"                      # channel; Phase 12 sets "loss30pkg" (with OUT and BASE) from the command line
T = 48
F = 10
MARGIN_SEED, CAL_SEED, SCREEN_SEED = 777, 888, 33
BER_LIMIT = 2e-4


def setup():
    """40 dB channel, the Phase 8 training stream and the 48-tap trained design."""
    pulses, th, front = sweep.load_front_end(LEVEL)
    L = len(pulses["victim"])
    gain = tc.hardware_design(pulses, th, 5)["input_gain"]
    s, xi, _ = tc.make_stream(pulses, th, gain, 2_000_000, tc.TRAIN_SEED, L + tc.STREAM_PAD)
    d = tc.train_all(xi, s, L, [T])[T]
    base = json.loads(BASE.read_text())["rows"]
    ref = [r for r in base if r["taps"] == T][0]
    assert [int(v) for v in d["q"]] == ref["coefficients_q1_10"], "48-tap design differs from the saved tap-count run"
    return {"pulses": pulses, "th": th, "L": L, "gain": gain, "d": d, "base": ref}


def float_ber(ctx, symbols=10_000_000):
    """Float-tap BER on a calibration stream (separate from design, margin and test streams)."""
    cache = OUT / "float_calibration.json"
    if cache.exists():
        return json.loads(cache.read_text())["ber"]
    d, L = ctx["d"], ctx["L"]
    errs = done = 0
    seed = CAL_SEED
    while done < symbols:
        n = min(tc.CHUNK, symbols - done)
        s, x = tc.raw_stream(ctx["pulses"], ctx["th"], ctx["gain"], n, seed, L + tc.STREAM_PAD)
        seed += 1000
        j = np.arange(tc.MAX_TAPS - 1, len(x))
        y = np.convolve(x, d["float"])[: len(x)]
        be, _ = sweep.count(s[j + L - 1 - d["delay"]], decide(y[j], d["output_gain"]))
        errs += be
        done += n
    ber = errs / (2 * (done - 0))
    OUT.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps({"ber": ber, "bit_errors": errs, "symbols": done, "seed": CAL_SEED}) + "\n")
    return ber


class Search:
    def __init__(self, ctx, W, n_pos=500_000):
        self.W, self.d = W, ctx["d"]
        L = ctx["L"]
        s, x = tc.raw_stream(ctx["pulses"], ctx["th"], ctx["gain"], n_pos, MARGIN_SEED, L + tc.STREAM_PAD)
        self.codes, _ = tc.quantize_codes(x, W)
        self.c = [float(v) for v in ctx["d"]["float"]]
        self.og = ctx["d"]["output_gain"]
        j0 = T - 1
        self.n = len(x) - j0
        self.cv = [self.codes[j0 - k: j0 - k + self.n] for k in range(T)]
        self.yf = np.convolve(x, self.c)[: len(x)][j0:] / self.og
        self.scale = 2 ** (W - 4) * self.og
        self.lim = 2 ** (W - 1)
        z = brentq(lambda z: 1.5 * md.qfunc(z) - 2 * float_ber(ctx), 2, 9)
        self.sigma0 = 1 / z

    def contrib(self, k, fk, tk):
        qk = int(round(self.c[k] * 2 ** fk)) * 2 ** (F - fk)
        return (qk * ((self.cv[k] >> tk) << tk)).astype(np.int32)

    def design(self, f, t, b=0):
        return md.Design(self.W, F, list(f), list(t), self.c, b)

    def output(self, acc, b=0):
        return np.clip((acc + b) >> F, -self.lim, self.lim - 1) / self.scale

    def stats(self, acc, b=0, recentre=False):
        dd = self.output(acc, b) - self.yf
        mu = 0.0 if recentre else float(dd.mean())
        sd = math.sqrt(self.sigma0 ** 2 + float(dd.var()))
        zp, zm = (1 - mu) / sd, (1 + mu) / sd
        ser = 0.75 * (md.qfunc(zp) + md.qfunc(zm))
        return {"mu": mu, "sigma": sd, "z": min(zp, zm), "ber": ser / 2}

    def exact(self, acc, d):
        """Recentre with the integer offset b and return (b, stats)."""
        mu0 = float((self.output(acc) - self.yf).mean())
        b = int(round(-mu0 * self.scale * 2 ** F))
        return b, self.stats(acc, b)

    def moves(self, f, t):
        out = []
        for k in range(T):
            if f[k] > 2:
                g = list(f)
                g[k] -= 1
                out.append((g, list(t)))
        for k in range(1, T):
            if t[k] < self.W - 3:
                u = list(t)
                u[k] += 1
                out.append((list(f), u))
        res, seen = [], set()
        for g, u in out:
            nd = self.design(g, u).normalized()
            key = (tuple(nd.f), tuple(nd.t))
            if key not in seen and key != (tuple(f), tuple(t)):
                seen.add(key)
                res.append(nd)
        return res

    def run(self, stop_ber=4e-4, log=print):
        f, t = [F] * T, [0] * T
        parts = [self.contrib(k, f[k], t[k]) for k in range(T)]
        acc = sum(p.astype(np.int64) for p in parts)
        d0 = self.design(f, t)
        b, m = self.exact(acc, d0)
        d0 = self.design(f, t, b)
        cost = md.csd_cost(d0)[0]
        path = [self.point(d0, m, cost)]
        log(f"W{self.W} start: cost {cost}, pred BER {m['ber']:.3e}, sigma0 {self.sigma0:.4f}")
        step = 0
        while m["ber"] < stop_ber:
            cur = self.design(f, t, 0)
            best = None
            for nd in self.moves(f, t):
                saved = cost - md.csd_cost(self.design(nd.f, nd.t))[0]
                if saved <= 0:
                    continue
                changed = [k for k in range(T) if (nd.f[k], nd.t[k]) != (f[k], t[k])]
                new = acc.copy()
                for k in changed:
                    new += self.contrib(k, nd.f[k], nd.t[k]).astype(np.int64) - parts[k]
                mc = self.stats(new, recentre=True)
                used = max(m["z"] - mc["z"], 1e-6)
                score = saved / used
                if best is None or score > best[0]:
                    best = (score, nd, changed)
            if best is None:
                break
            _, nd, changed = best
            for k in changed:
                p = self.contrib(k, nd.f[k], nd.t[k])
                acc += p.astype(np.int64) - parts[k]
                parts[k] = p
            f, t = list(nd.f), list(nd.t)
            b, m = self.exact(acc, nd)
            d = self.design(f, t, b)
            cost = md.csd_cost(d)[0]
            path.append(self.point(d, m, cost))
            step += 1
            if step % 25 == 0:
                log(f"W{self.W} step {step}: cost {cost}, pred BER {m['ber']:.3e}")
        return path

    @staticmethod
    def point(d, m, cost):
        return {"label": d.label(), "W": d.W, "F": d.F, "f": d.f, "t": d.t, "b": d.b,
                "proxy_cost": cost, "pred_ber": m["ber"], "pred_mu": m["mu"], "pred_sigma": m["sigma"]}


def _search_job(W):
    ctx = setup()
    t0 = time.time()
    path = Search(ctx, W).run(log=lambda s: print(s, flush=True))
    (OUT / f"margin48_path_W{W}.json").write_text(json.dumps(path) + "\n")
    print(f"W{W}: {len(path)} points in {time.time() - t0:.0f} s", flush=True)


def cmd_search(starts):
    OUT.mkdir(parents=True, exist_ok=True)
    float_ber(setup())
    with Pool(2) as pool:
        pool.map(_search_job, starts, chunksize=1)


def cmd_pick(n=24, max_pred=3e-4):
    pts = []
    for p in sorted(OUT.glob("margin48_path_W*.json")):
        pts += json.loads(p.read_text())
    pts = [p for p in pts if p["pred_ber"] <= max_pred]
    pts.sort(key=lambda p: (p["proxy_cost"], p["pred_ber"]))
    front, best = [], 1.0
    for p in pts:
        if p["pred_ber"] < best:
            front.append(p)
            best = p["pred_ber"]
    if len(front) > n:
        idx = sorted({round(i * (len(front) - 1) / (n - 1)) for i in range(n)})
        front = [front[i] for i in idx]
    (OUT / "margin48_candidates.json").write_text(json.dumps(front, indent=1) + "\n")
    print(len(front), "candidates;", "cost", front[0]["proxy_cost"], "->", front[-1]["proxy_cost"])


def count_errors(ctx, designs, symbols, seed):
    """Run one stream in chunks through every design; returns bit/symbol errors and bits tested."""
    d0, L = ctx["d"], ctx["L"]
    acc = {k: [0, 0] for k in designs}
    positions = done = 0
    cs = seed
    cache = {}
    while done < symbols:
        n = min(tc.CHUNK, symbols - done)
        s, x = tc.raw_stream(ctx["pulses"], ctx["th"], ctx["gain"], n, cs, L + tc.STREAM_PAD)
        cs += 1000
        j = np.arange(tc.MAX_TAPS - 1, len(x))
        sent = s[j + L - 1 - d0["delay"]]
        cache.clear()
        for k, d in designs.items():
            if d.W not in cache:
                cache[d.W] = tc.quantize_codes(x, d.W)[0]
            y = md.model(cache[d.W], d) / 2 ** (d.W - 4)
            be, se = sweep.count(sent, decide(y[j], d0["output_gain"]))
            acc[k][0] += be
            acc[k][1] += se
        positions += len(j)
        done += n
    return acc, positions


def _design_from(ctx, c):
    return md.Design(c["W"], c["F"], c["f"], c["t"], [float(v) for v in ctx["d"]["float"]], c["b"]).normalized()


def _job(args):
    cand, symbols, seed, pnr_seeds, tag = args
    ctx = setup()
    d = _design_from(ctx, cand)
    t0 = time.time()
    acc, positions = count_errors(ctx, {"x": d}, symbols, seed)
    be, se = acc["x"]
    work = OUT / tag / cand["label"]
    work.mkdir(parents=True, exist_ok=True)
    rtl = work / f"ffe_{cand['label']}.sv"
    rtl.write_text(md.rtl(d))
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        status, bad = run_flow.check_rtl_model(rtl, lambda xi, d=d: md.model(xi, d), d.W, tmp)
    pnr = run_flow._pnr_stage(rtl, work, pnr_seeds)
    fm = pnr.get("fmax_median_mhz")
    row = {"label": cand["label"], "W": d.W, "F": d.F, "f": d.f, "t": d.t, "b": d.b,
           "proxy_cost": cand.get("proxy_cost"), "pred_ber": cand.get("pred_ber"),
           "symbols": positions, "bits_tested": 2 * positions, "bit_errors": be, "ber": be / (2 * positions),
           "symbol_errors": se, "der": se / positions, "rtl": status, "rtl_mismatches": bad,
           "logic_cells": pnr.get("logic_cells"), "lut4": pnr.get("lut4"), "dff": pnr.get("dff"),
           "fmax_median_mhz": fm, "fmax_min_mhz": pnr.get("fmax_min_mhz"), "fmax_max_mhz": pnr.get("fmax_max_mhz"),
           "seeds_ok": pnr.get("seeds_ok"), "fits_up5k": pnr.get("fits_up5k"), "latency_cycles": 1,
           "latency_ns_at_fmax": 1000 / fm if fm else None, "runtime_s": round(time.time() - t0, 1)}
    (work / "result.json").write_text(json.dumps(row, indent=1, default=run_flow._plain) + "\n")
    return row


def write_rows(path, rows):
    rows = sorted(rows, key=lambda r: float(r["logic_cells"] or 1e9))
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def run_jobs(jobs):
    rows = []
    with Pool(2) as pool:
        for i, r in enumerate(pool.imap_unordered(_job, jobs), 1):
            rows.append(r)
            print(i, len(jobs), r["label"][:40], r["rtl"], r["logic_cells"], r["fmax_median_mhz"],
                  f"BER {r['ber']:.3e} ({r['bit_errors']} errors)", flush=True)
    return rows


def baseline_candidate():
    return {"label": md.Design(12, F, [F] * T, [0] * T, None, 0).label(), "W": 12, "F": F, "f": [F] * T,
            "t": [0] * T, "b": 0, "proxy_cost": None, "pred_ber": None}


def cmd_screen():
    cands = [baseline_candidate()] + json.loads((OUT / "margin48_candidates.json").read_text())
    rows = run_jobs([(c, 4_000_000, SCREEN_SEED, 1, "_screen") for c in cands])
    write_rows(OUT / "margin48_screen.csv", rows)


def pick_validation(max_points=8):
    rows = list(csv.DictReader((OUT / "margin48_screen.csv").open()))
    for r in rows:
        r["cells"], r["b_"] = int(float(r["logic_cells"])), float(r["ber"])
    ok = [r for r in rows if r["b_"] <= 1.5 * BER_LIMIT and r["rtl"] == "PASS"]
    front, best = [], 1.0
    for r in sorted(ok, key=lambda r: (r["cells"], r["b_"])):
        if r["b_"] < best:
            front.append(r)
            best = r["b_"]
    if len(front) > max_points:
        idx = sorted({round(i * (len(front) - 1) / (max_points - 1)) for i in range(max_points)})
        front = [front[i] for i in idx]
    return [r["label"] for r in front]


def cmd_uniform():
    """Ablation: same coefficient bits on every tap, no dropped sample LSBs, offset b re-centred."""
    ctx = setup()
    rows, designs = [], {}
    for W in range(8, 13):
        S = Search(ctx, W)
        for f in range(3, F + 1):
            parts = [S.contrib(k, f, 0).astype(np.int64) for k in range(T)]
            acc = sum(parts)
            b, m = S.exact(acc, None)
            d = S.design([f] * T, [0] * T, b).normalized()
            designs[(W, f)] = d
    acc, positions = count_errors(ctx, {k: d for k, d in designs.items()}, 4_000_000, SCREEN_SEED)
    for (W, f), d in designs.items():
        be, se = acc[(W, f)]
        rows.append({"W": W, "f": f, "b": d.b, "proxy_cost": md.csd_cost(d)[0], "bit_errors": be,
                     "ber": be / (2 * positions), "label": d.label()})
    rows.sort(key=lambda r: r["proxy_cost"])
    write_rows_plain(OUT / "uniform_ablation_screen.csv", rows)
    ok = [r for r in rows if r["ber"] <= BER_LIMIT * 0.95]
    for r in rows[:60]:
        print(r["W"], r["f"], r["proxy_cost"], "%.3e" % r["ber"], "ok" if r in ok else "")
    best = ok[0]
    print("cheapest uniform meeting BER:", best)
    cand = {"label": best["label"], "W": best["W"], "F": F, "f": [best["f"]] * T, "t": [0] * T, "b": best["b"],
            "proxy_cost": best["proxy_cost"], "pred_ber": None}
    row = _job((cand, 50_000_000, tc.TEST_SEED, 3, "validated"))
    write_rows(OUT / "uniform_ablation_validated.csv", [row])
    print({k: row[k] for k in ("logic_cells", "fmax_median_mhz", "ber", "bit_errors", "der", "rtl")})


def write_rows_plain(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def cmd_validate(labels):
    ctx = setup()
    cands = {c["label"]: c for c in json.loads((OUT / "margin48_candidates.json").read_text())}
    labels = labels or pick_validation()
    jobs = []
    for lab in labels:
        c = cands.get(lab)
        if c is None:
            d = md.from_label(lab, None)
            c = {"label": lab, "W": d.W, "F": d.F, "f": d.f, "t": d.t, "b": d.b}
        jobs.append((c, 50_000_000, tc.TEST_SEED, 3, "validated"))
    jobs.append((baseline_candidate(), 50_000_000, tc.TEST_SEED, 3, "validated"))
    rows = run_jobs(jobs)
    write_rows(OUT / "margin48_validated.csv", rows)
    print("baseline Phase 8 errors:", ctx["base"]["bit_errors"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["search", "pick", "screen", "validate", "uniform"])
    ap.add_argument("--starts", type=int, nargs="+", default=[12, 10, 9, 8])
    ap.add_argument("labels", nargs="*")
    ap.add_argument("--channel", default="")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    if a.channel:
        LEVEL = a.channel
        BASE = ROOT / a.out / f"tap_compare_{a.channel}.json"
        OUT = ROOT / a.out
    OUT.mkdir(parents=True, exist_ok=True)
    {"search": lambda: cmd_search(a.starts), "pick": cmd_pick, "screen": cmd_screen,
     "validate": lambda: cmd_validate(a.labels), "uniform": cmd_uniform}[a.cmd]()
