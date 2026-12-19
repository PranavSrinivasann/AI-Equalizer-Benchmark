"""Phase 10: hardware cost of the 48/64/80-tap trained FFEs (40 dB channel, P12, hand-CSD).

UP5K place-and-route only where the design fits; otherwise yosys LUT4/DFF counts, an iCE40 HX8K
place-and-route attempt, and ECP5 LFE5U-85F place-and-route (the same ECP5 run for all three so
Fmax can be compared across tap counts).  RTL is checked against the bit-exact model in Verilator.
"""
import json
import re
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "dj"))
import hw_sweep  # noqa: E402
import run_flow  # noqa: E402
import sweep  # noqa: E402
import tap_compare as tc  # noqa: E402
from ffe_gen import hand_csd_rtl  # noqa: E402

OUT = tc.ROOT / "results" / "phase10"


def hx8k(js, work, seeds):
    rows = []
    for seed in range(1, seeds + 1):
        code, out = hw_sweep.run([hw_sweep.tool("nextpnr-ice40", "yowasp-nextpnr-ice40"), "--hx8k", "--package", "ct256",
                                  "--freq", "12", "--seed", str(seed), "--json", str(js)], work / f"pnr_hx8k_{seed}.log")
        lc = re.search(r"ICESTORM_LC:\s+(\d+)/", out)
        fm = re.findall(r"Max frequency for clock[^:]*: ([\d.]+) MHz", out)
        rows.append((int(lc.group(1)) if lc and code == 0 else None, float(fm[-1]) if fm and code == 0 else None))
    return rows


def ecp5(rtl, work, seeds):
    """ECP5 LFE5U-85F; target 10 MHz so nextpnr exits cleanly and reports the achievable Fmax."""
    js, stat = work / "design_ecp5.json", work / "stat_ecp5.txt"
    hw_sweep.run([hw_sweep.tool("yosys", "yowasp-yosys"), "-q", "-p",
                  f"read_verilog -sv {hw_sweep.rel(rtl)}; hierarchy -top ffe_pam4; "
                  f"synth_ecp5 -top ffe_pam4 -json {hw_sweep.rel(js)}; tee -o {hw_sweep.rel(stat)} stat"], work / "yosys_ecp5_console.log")
    m = re.findall(r"(\d+)\s+LUT4", stat.read_text() if stat.exists() else "")
    out_r = {"ecp5_lut4": int(m[-1]) if m else None}
    fms = []
    for seed in range(1, seeds + 1):
        code, out = hw_sweep.run([hw_sweep.tool("nextpnr-ecp5", "yowasp-nextpnr-ecp5"), "--85k", "--package", "CABGA381",
                                  "--freq", "10", "--seed", str(seed), "--json", str(js)], work / f"pnr_ecp5_{seed}.log")
        fm = re.findall(r"Max frequency for clock[^:]*: ([\d.]+) MHz", out)
        if fm:
            fms.append(float(fm[-1]))
        comb = re.search(r"TRELLIS_COMB:\s+(\d+)/", out)
        if comb:
            out_r["ecp5_comb"] = int(comb.group(1))
    out_r["ecp5_fmax_mhz"] = fms
    out_r["ecp5_fmax_median_mhz"] = float(np.median(fms)) if fms else None
    return out_r


def main():
    src = json.loads((OUT / "tap_compare_loss40_ref.json").read_text())
    res = []
    for row in src["rows"]:
        T = row["taps"]
        if T == 5:
            continue
        q = np.array(row["coefficients_q1_10"], dtype=np.int64)
        name = f"loss40_t{T}_ref"
        work = OUT / name
        work.mkdir(parents=True, exist_ok=True)
        rtl = work / f"ffe_{name}.sv"
        rtl.write_text(hand_csd_rtl(q, tc.BITS, tc.FRAC, name))
        model = lambda xi, q=q: sweep.fixed_general(xi, q, tc.FRAC, tc.BITS)  # noqa: E731
        with tempfile.TemporaryDirectory(dir=tc.ROOT) as tmp:
            status, bad = run_flow.check_rtl_model(rtl, model, tc.BITS, tmp)
        js, stats = hw_sweep.yosys(rtl, work)
        rec = {"taps": T, "rtl_check": status, "rtl_mismatches": bad, "yosys_ice40": stats, "ber": row["ber"], "der": row["der"]}
        if T == 48:
            res_up = hw_sweep.pnr(js, work, 3)
            rec["up5k"] = {"logic_cells": res_up[0][0], "fmax_mhz": [r[1] for r in res_up]}
        r8 = hx8k(js, work, 3)
        rec["hx8k"] = {"logic_cells": r8[0][0], "fmax_mhz": [r[1] for r in r8]}
        rec["ecp5"] = ecp5(rtl, work, 3)
        res.append(rec)
        print(json.dumps(rec, default=run_flow._plain), flush=True)
        for f in list(work.glob("*.log")) + list(work.glob("*.asc")) + list(work.glob("*.json")) + list(work.glob("obj")):
            pass
    (OUT / "hardware_loss40_ref.json").write_text(json.dumps(res, indent=1, default=run_flow._plain) + "\n")


if __name__ == "__main__":
    main()
