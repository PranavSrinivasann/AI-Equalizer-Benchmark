# Phase 10: error limits and a reference that meets both

Channel: our own 40 dB build, P12 (12-bit samples, Q1.10 coefficients), hand-CSD direct form, 1 sample per cycle, least-squares trained FFEs.

## Where the limits come from

Both limits are our own project targets (documentation/final_report.md): BER and DER at most 2e-4, stretch BER at most 1e-6. No standard is cited there. For context, from the 802.3dj task-force material:

- Optical RS(544,514) pre-FEC BER is below 2.4e-4 (welch_3dj_04_2311).
- The task force treats SER as about 2 x BER (welch_3dj_02b_2311).
- COM uses DER0, and DER0 = 1e-4 "has commonly been used" for 200 Gb/s per lane backplane and copper cable PHYs (healey_3dj_01a_2311). I only saw a snippet, so I have not confirmed the value finally adopted.

With Gray-coded PAM4 almost every symbol error is one bit error, so DER is about 2 x BER. Consequence: BER <= 2e-4 and DER <= 2e-4 are different requirements. Requiring both means BER <= 1e-4. DER <= 1e-4 (the DER0 value above) means BER <= 5e-5.

## Results (50,000,000-symbol held-out stream, seed 22, 49,998,500 scored symbols)

Held-out test is the same stream as Phase 8. The 48-tap rerun gives 12,685 errors against 12,686 in Phase 8; the difference is because all three designs are scored from position 79 so they share positions.

| Taps | Bit errors | BER | DER | BER <= 2e-4 | DER <= 2e-4 | DER <= 1e-4 | Logic cells | Fmax |
|---|---|---|---|---|---|---|---|---|
| 48 | 12,685 | 1.27e-4 | 2.54e-4 | yes | no | no | 5,156 (UP5K) | 13.9 MHz (UP5K) |
| 64 | 10,929 | 1.09e-4 | 2.19e-4 | yes | no | no | 6,592 (HX8K) | 36.3 MHz (HX8K) |
| 80 | 6,248 | 6.25e-5 | 1.25e-4 | yes | yes | no | about 7,730 (estimate) | 36.0 MHz (ECP5) |

Reference that meets both: 80 taps (BER 6.2e-5, DER 1.25e-4). 64 taps misses DER by 9%. No design here meets DER <= 1e-4.

Key 48-tap designs against both limits are in `results/phase10/error_limits_table.csv`. Every margin-guided and uniform design that passes BER <= 2e-4 has DER between 2.5e-4 and 4.0e-4, so none meets DER <= 2e-4. The smallest 48-tap design that passes BER <= 2e-4 is 2,612 cells (BER 1.95e-4, DER 3.90e-4); the safer 2,655-cell point has BER 1.82e-4, DER 3.64e-4. Meeting both limits needs more taps than 48, not narrower widths.

## Hardware, and what is estimated

- RTL for all three passes the Verilator check against the bit-exact model.
- 48 taps: UP5K place-and-route, 5,156 cells, 13.9 MHz median of 3 seeds (identical to Phase 8).
- 64 and 80 taps do not fit the UP5K (5,280 cells). 64 taps: iCE40 HX8K, 6,592 cells, 36.3 MHz median. 80 taps does not place on the HX8K (7,680 cells). Its cell count is an estimate: yosys 6,814 LUT4 x 1.135 (the nextpnr-to-yosys ratio measured on the 48 and 64-tap designs).
- HX8K and UP5K are different devices and speed grades, so their Fmax values cannot be compared. For a like-for-like Fmax, all three were also placed on one ECP5 LFE5U-85F: 48 taps 38.5 MHz, 64 taps 37.1 MHz, 80 taps 36.0 MHz (median of 3 seeds, run at a 10 MHz target). Fmax falls about 6% from 48 to 80 taps on that device.
- Latency is 1 cycle for all (more taps lower Fmax instead of adding cycles).

## Caveats

- The 80-tap cell count is an estimate and is flagged as such.
- The 80-tap design is a reference only: it does not fit the target UP5K and has not been size-optimised. The margin-guided method was not applied to it in this phase.
- Both limits are our own targets, not a standard's requirement.

Files: `python/flow/tap_compare.py` (new `--out`, `STREAM_PAD`), `python/flow/phase10_hw.py`, `python/flow/phase10_table.py`, `results/phase10/`.
