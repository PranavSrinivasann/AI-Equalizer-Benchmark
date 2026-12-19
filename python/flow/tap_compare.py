"""Tap-count comparison on one channel: train on one data set, test on a held-out one.

Chen's request (2026-12-01): compare the 5-tap FFE with longer FFEs on a channel with
a longer impulse response. All filters see the same quantized receiver samples, are
trained on the same training sequence and evaluated on the same held-out sequence.
Sample width, coefficient width and throughput stay fixed (P12, one sample per cycle,
hand-CSD direct form, one cycle of latency), so only the tap count changes.

Training is least squares on the quantized samples (decision delay chosen on the
training data, then rescaled to unit gain on the wanted symbol, then quantized to
Q1.10). Nothing from the held-out sequence is used for design.

  python3 python/flow/tap_compare.py --level loss40 --taps 5,16 --test-symbols 2000000
  python3 python/flow/tap_compare.py --level loss40 --taps 5,16,32,48 --hw
"""

import argparse
import csv
import datetime
import json
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
from scipy.signal import correlate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "python"), str(ROOT / "python" / "dj"), str(ROOT / "python" / "rtl_gen"), str(HERE)]

from channel.equalizer import output_gain, quantize  # noqa: E402
from channel.link import PAM4_LEVELS, decide  # noqa: E402
from dj.ffe_design import TX_NOISE_VAR, hardware_design  # noqa: E402
import hw_sweep  # noqa: E402
import run_flow  # noqa: E402
import sweep  # noqa: E402
from ffe_gen import hand_csd_rtl  # noqa: E402

BITS, FRAC = 12, 10               # P12: Q3.8 samples, Q1.10 coefficients
OUT = ROOT / "results" / "phase8"
CHUNK = 1_000_000
MAX_TAPS = 48                     # all designs are scored at the same positions (set from --taps in main)
STREAM_PAD = 48                   # stream history; fixed so the random streams do not depend on MAX_TAPS
TRAIN_SEED, TEST_SEED = 11, 22


def raw_stream(pulses, thermal_var, gain, n_symbols, seed, history):
    """Sent symbols s and the unquantized samples x = r * gain (before the ADC rounding)."""
    rng = np.random.default_rng(seed)
    hv = pulses["victim"]
    aggressors = [h for _, h in pulses["aggressors"]]
    m = n_symbols + history
    s = rng.choice(PAM4_LEVELS, size=m)
    r = np.convolve(s + rng.normal(0.0, np.sqrt(TX_NOISE_VAR), m), hv, "valid")
    for ha in aggressors:
        r += np.convolve(rng.choice(PAM4_LEVELS, size=m).astype(float), ha, "valid")
    r += rng.normal(0.0, np.sqrt(thermal_var), len(r))
    return s, r * gain


def quantize_codes(x, bits=BITS):
    """ADC codes (Q3.(bits-4)) of the samples x, and the number clipped."""
    sc = np.round(x * 2 ** (bits - 4))
    lim = 2 ** (bits - 1)
    return np.clip(sc, -lim, lim - 1).astype(np.int64), int(np.count_nonzero((sc > lim - 1) | (sc < -lim)))


def make_stream(pulses, thermal_var, gain, n_symbols, seed, history):
    """One received stream: sent symbols s and quantized sample codes xi.

    xi[n] is the code of the sample whose newest symbol is s[n + L - 1].
    """
    s, x = raw_stream(pulses, thermal_var, gain, n_symbols, seed, history)
    xi, clipped = quantize_codes(x)
    return s, xi, clipped


def train_all(xi, s, L, tap_counts):
    """Least-squares FFE for every tap count from one training stream."""
    x = xi / 2 ** (BITS - 4)                 # sample values (Q3.8) as floats
    s_al = s[L - 1: L - 1 + len(x)].astype(float)
    n = len(x)
    ac = correlate(x, x, mode="full", method="fft")[n - 1: n - 1 + MAX_TAPS]
    cross = correlate(s_al, x, mode="full", method="fft")
    es_sum = float(np.sum(s_al ** 2))

    def cr(lag):                              # sum_n x[n] * s_al[n + lag]
        return cross[n - 1 + lag]

    out = {}
    for T in tap_counts:
        R = np.array([[ac[abs(k - l)] for l in range(T)] for k in range(T)])
        best = None
        for d in range(0, L + T - 1):
            p = np.array([cr(k - d) for k in range(T)])
            c = np.linalg.solve(R, p)
            score = float(c @ p)
            if best is None or score > best[0]:
                best = (score, d, c, p)
        score, d, c, p = best
        slope = score / es_sum                 # regression of the output on the wanted symbol
        unit = c / slope
        gain = output_gain(unit, 1.5)
        q = quantize(unit * gain, FRAC, FRAC + 2)
        out[T] = {"taps": T, "delay": d, "output_gain": float(gain), "float": unit * gain,
                  "q": q, "train_mse": float(1 - score / es_sum)}
    return out


def evaluate(designs, pulses, thermal_var, gain, n_symbols, seed, L):
    """Run the held-out stream in chunks; return error counts per design."""
    history = L + STREAM_PAD
    names = list(designs)
    acc = {k: {"fixed": [0, 0], "float": [0, 0]} for k in names}
    positions, clipped, done = 0, 0, 0
    chunk_seed = seed
    while done < n_symbols:
        n = min(CHUNK, n_symbols - done)
        s, xi, clip = make_stream(pulses, thermal_var, gain, n, chunk_seed, history)
        chunk_seed += 1000
        clipped += clip
        x = xi / 2 ** (BITS - 4)
        j = np.arange(MAX_TAPS - 1, len(xi))
        for k in names:
            d = designs[k]
            sent = s[j + L - 1 - d["delay"]]
            yq = sweep.fixed_general(xi, d["q"], FRAC, BITS) / 2 ** (BITS - 4)
            yf = np.convolve(x, d["float"])[: len(x)]
            for key, y in (("fixed", yq), ("float", yf)):
                be, se = sweep.count(sent, decide(y[j], d["output_gain"]))
                acc[k][key][0] += be
                acc[k][key][1] += se
        positions += len(j)
        done += n
    return acc, positions, clipped


def hardware(name, d, work_dir, pnr_seeds):
    q = d["q"]
    work = work_dir / name
    work.mkdir(parents=True, exist_ok=True)
    rtl = work / f"ffe_{name}.sv"
    rtl.write_text(hand_csd_rtl(q, BITS, FRAC, name))
    model = lambda xi: sweep.fixed_general(xi, q, FRAC, BITS)  # noqa: E731
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        status, bad = run_flow.check_rtl_model(rtl, model, BITS, tmp)
    pnr = run_flow._pnr_stage(rtl, work, pnr_seeds)
    return {"rtl_check": status, "rtl_mismatches": bad, **pnr}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--level", default="loss40")
    ap.add_argument("--taps", default="5,16,32,48")
    ap.add_argument("--train-symbols", type=int, default=2_000_000)
    ap.add_argument("--test-symbols", type=int, default=50_000_000)
    ap.add_argument("--hw", action="store_true", help="also run RTL check and place-and-route")
    ap.add_argument("--pnr-seeds", type=int, default=3)
    ap.add_argument("--tag", default="")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    global MAX_TAPS, OUT
    if args.out:
        OUT = ROOT / args.out
    taps = [int(t) for t in args.taps.split(",")]
    MAX_TAPS = max(48, max(taps))
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)

    pulses, th, front = sweep.load_front_end(args.level)
    L = len(pulses["victim"])
    ref5 = hardware_design(pulses, th, 5)       # existing analytic-MMSE 5-tap design
    gain = ref5["input_gain"]                    # the same input gain for every filter

    s_tr, xi_tr, clip_tr = make_stream(pulses, th, gain, args.train_symbols, TRAIN_SEED, L + STREAM_PAD)
    designs = train_all(xi_tr, s_tr, L, taps)
    ref = {"taps": 5, "delay": ref5["delay"], "output_gain": ref5["output_gain"], "float": ref5["float"],
           "q": quantize(ref5["float"], FRAC, FRAC + 2)}
    run = dict(designs)
    run["5_analytic"] = ref
    acc, positions, clip_te = evaluate(run, pulses, th, gain, args.test_symbols, TEST_SEED, L)
    bits_tested = 2 * positions

    rows = []
    for k, d in run.items():
        be, se = acc[k]["fixed"]
        bf, _ = acc[k]["float"]
        row = {"design": "5-tap, analytic MMSE (existing)" if k == "5_analytic" else f"{k}-tap, trained",
               "taps": d["taps"], "trained_on_data": k != "5_analytic", "decision_delay": d["delay"],
               "bits_tested": bits_tested, "bit_errors": be, "ber": be / bits_tested,
               "symbols_tested": positions, "symbol_errors": se, "der": se / positions,
               "bit_errors_float_taps": bf, "ber_float_taps": bf / bits_tested,
               "max_abs_coef": int(np.max(np.abs(d["q"]))), "coefficients_q1_10": [int(v) for v in d["q"]]}
        if k != "5_analytic":
            row["train_mse"] = d["train_mse"]
        rows.append(row)
        print(f"{row['design']:34s} BER {row['ber']:.3e} ({be} errors / {bits_tested} bits)", flush=True)

    if args.hw:
        for row, (k, d) in zip(rows, run.items()):
            name = f"{args.level}_{'t5_analytic' if k == '5_analytic' else f't{k}_trained'}{args.tag}"
            hw = hardware(name, d, OUT, args.pnr_seeds)
            row.update({"rtl_check": hw["rtl_check"], "logic_cells": hw.get("logic_cells"), "lut4": hw.get("lut4"),
                        "fmax_median_mhz": hw.get("fmax_median_mhz"), "fmax_min_mhz": hw.get("fmax_min_mhz"),
                        "fmax_max_mhz": hw.get("fmax_max_mhz"), "seeds_ok": hw.get("seeds_ok"),
                        "fits_up5k": hw.get("fits_up5k"), "latency_cycles": 1,
                        "latency_ns_at_fmax": (1000 / hw["fmax_median_mhz"]) if hw.get("fmax_median_mhz") else None})
            print(f"  hw {name}: {hw.get('logic_cells')} cells, {hw.get('fmax_median_mhz')} MHz, rtl {hw['rtl_check']}", flush=True)

    rec = {"date_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
           "git_commit": run_flow.git_commit(), "tools": run_flow.tool_versions(),
           "config": {"channel": args.level, "ctle_dc_gain_db": front["ctle_dc_gain_db"],
                      "sampling_phase": front["sampling_phase"], "precision": "P12", "sample_bits": BITS,
                      "coef_frac": FRAC, "architecture": "hand CSD, direct form", "throughput": "1 sample/cycle",
                      "latency_cycles": 1, "train_symbols": args.train_symbols, "train_seed": TRAIN_SEED,
                      "test_symbols": positions, "test_seed": TEST_SEED, "input_gain": gain,
                      "samples_clipped_train": clip_tr, "samples_clipped_test": clip_te,
                      "training": "least squares on quantized samples, delay chosen on training data, "
                                  "unit-gain rescale, quantized to Q1.10"},
           "rows": rows, "runtime_s": round(time.time() - t0, 1)}
    stem = f"tap_compare_{args.level}{args.tag}"
    (OUT / f"{stem}.json").write_text(json.dumps(rec, indent=1, default=run_flow._plain) + "\n")
    cols = [c for c in rows[0] if c != "coefficients_q1_10"] + [c for c in rows[-1] if c not in rows[0]]
    with open(OUT / f"{stem}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=sorted(set(cols), key=cols.index), extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"done in {rec['runtime_s']} s -> {OUT}/{stem}.json")


if __name__ == "__main__":
    main()
