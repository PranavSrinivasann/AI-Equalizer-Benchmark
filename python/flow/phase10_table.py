"""Phase 10: BER and DER for the key 48-tap designs and the 64/80-tap references, against both limits."""
import csv
import json
from pathlib import Path

R = Path(__file__).resolve().parents[2] / "results"
rows = []

def add(name, taps, errors, symbols, cells, fmax, source, note="", ecp5=None):
    ber, der = errors / (2 * symbols), errors / symbols       # Gray-coded: one bit error per symbol error
    rows.append({"design": name, "taps": taps, "bit_errors": errors, "symbols": symbols, "ber": ber, "der": der,
                 "ber_le_2e-4": ber <= 2e-4, "der_le_2e-4": der <= 2e-4, "der_le_1e-4": der <= 1e-4,
                 "logic_cells": cells, "fmax_mhz": fmax, "fmax_ecp5_mhz": ecp5, "source": source, "note": note})

p8 = json.loads((R / "phase8" / "tap_compare_loss40.json").read_text())
for r in p8["rows"]:
    if r["taps"] in (32, 48):
        add(f"{r['taps']}-tap trained, hand CSD (P12)", r["taps"], r["symbol_errors"], r["symbols_tested"],
            r["logic_cells"], r["fmax_median_mhz"], "phase8")
for fn, tag in (("margin48_validated.csv", "margin-guided"), ("uniform_ablation_validated.csv", "uniform+offset"),
                ("uniform_ablation_validated_W10f7.csv", "uniform+offset")):
    for r in csv.DictReader(open(R / "phase9" / fn)):
        if not r["logic_cells"] or r["rtl"] != "PASS":
            continue
        if tag == "margin-guided" and int(r["logic_cells"]) not in (3903, 3096, 2829, 2655, 2612, 2592):
            continue
        add(f"48-tap {tag}, W{r['W']} {r['logic_cells']} cells", 48, int(r["symbol_errors"]), int(r["symbols"]),
            int(r["logic_cells"]), float(r["fmax_median_mhz"]), "phase9")
p10 = json.loads((R / "phase10" / "tap_compare_loss40_ref.json").read_text())
hw = {h["taps"]: h for h in json.loads((R / "phase10" / "hardware_loss40_ref.json").read_text())}
for r in p10["rows"]:
    if r["taps"] in (48, 64, 80):
        h = hw[r["taps"]]
        cells = (h.get("up5k") or h["hx8k"])["logic_cells"]
        est = round(h["yosys_ice40"]["lut4"] * 1.135) if cells is None else None
        add(f"{r['taps']}-tap trained, hand CSD (P12), Phase 10 rerun", r["taps"], r["symbol_errors"], r["symbols_tested"],
            cells if cells else est, (h.get("up5k") or {}).get("fmax_mhz", [None])[0] and
            sorted(h["up5k"]["fmax_mhz"])[1] if h.get("up5k") else sorted(h["hx8k"]["fmax_mhz"])[1] if cells else None,
            "phase10", ecp5=h["ecp5"]["ecp5_fmax_median_mhz"], note="UP5K" if r["taps"] == 48 else ("iCE40 HX8K (does not fit UP5K)" if cells else "estimate from yosys LUT4 x1.135; does not fit HX8K"))
out = R / "phase10" / "error_limits_table.csv"
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows:
    print(f"{r['design'][:52]:52s} cells {str(r['logic_cells']):>6} {str(r['fmax_mhz']):>6}  BER {r['ber']:.2e} DER {r['der']:.2e}  ber<=2e-4 {r['ber_le_2e-4']!s:5} der<=2e-4 {r['der_le_2e-4']!s:5} der<=1e-4 {r['der_le_1e-4']!s:5}")
