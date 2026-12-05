# Phase 9: margin-guided bit widths on the 48-tap FFE (40 dB)

Question (from the Phase 8 baseline): the 48-tap filter is the only size that meets the BER limit on
our 40 dB channel but needs 5,156 cells (97.6% of the iCE40 UP5K) and runs at 13.9 MHz. Does the
margin-guided per-tap bit-width method recover some of that cost?

## Method (same as Phase 3, scaled to 48 taps; `python/flow/margin48.py`)
- Filter: the Phase 8 data-trained 48-tap least-squares design (same coefficients, delay 20, same
  training stream). Knobs per design: sample bits W, per-tap coefficient fraction bits f[k] (rounding
  the tap to f[k] bits), per-tap dropped sample LSBs t[k] (non-decreasing along the delay line, so the
  delay-line registers get narrower), and an accumulator offset b that re-centres the output
  (floor truncation otherwise biases it low and uses up margin).
- Margin guidance: error at the slicer has mean mu and sigma, margin z = (1 - |mu|)/sigma. Bits are
  removed one at a time where the most proxy hardware (CSD adder bit-slices + flip-flops) is saved per
  unit of z used. Predicted BER = 0.75 Q(z). sigma is calibrated on the float filter's measured BER
  (2,549 errors in 20M bits, separate calibration stream, seed 888), not on the held-out test stream.
- Search: 500k-symbol margin stream (seed 777), greedy paths from W = 12, 10, 9, 8 (W = 8 is already
  past the limit at its start). 24 Pareto points picked, screened with the real model on 4M symbols
  (seed 33) and place-and-route (1 seed), 8 of them validated.
- Validation: the same 50,000,100-symbol (100,000,200-bit) held-out stream as Phase 8 (seed 22),
  RTL checked against the bit-exact model (20,000 cycles, all PASS), 3 place-and-route seeds,
  Yosys 0.70 + nextpnr 0.11.1 (iCE40 UP5K). Latency stays 1 cycle.
- Cross-check: the uniform P12 design built through this pipeline reproduces Phase 8 exactly
  (12,686 errors, 5,156 cells, 13.9 MHz).

## Results (loss40, 48 taps, held-out BER limit 2e-4)
| Design | W | Logic cells | Fmax median MHz | Bit errors / bits | BER | DER |
|---|---|---|---|---|---|---|
| Phase 8 baseline (uniform P12) | 12 | 5,156 | 13.9 | 12,686 / 100,000,200 | 1.27e-4 | 2.54e-4 |
| margin-guided | 12 | 3,903 | 15.1 | 12,985 | 1.30e-4 | 2.60e-4 |
| margin-guided | 12 | 3,397 | 15.1 | 13,524 | 1.35e-4 | 2.71e-4 |
| margin-guided | 12 | 3,096 | 15.3 | 14,320 | 1.43e-4 | 2.86e-4 |
| margin-guided | 12 | 2,909 | 14.9 | 15,665 | 1.57e-4 | 3.13e-4 |
| margin-guided | 10 | 2,829 | 14.9 | 16,891 | 1.69e-4 | 3.38e-4 |
| margin-guided | 12 | 2,655 | 15.6 | 18,195 | 1.82e-4 | 3.64e-4 |
| margin-guided (smallest passing) | 12 | 2,612 | 15.7 | 19,480 | 1.95e-4 | 3.90e-4 |
| margin-guided (just fails) | 12 | 2,592 | 15.3 | 20,120 | 2.01e-4 | 4.02e-4 |
| uniform widths + offset (ablation) | 11 | 3,274 | 16.3 | 18,923 | 1.89e-4 | 3.78e-4 |
| uniform widths + offset (ablation, smallest passing) | 10 | 3,050 | 16.1 | 19,872 | 1.99e-4 | 3.97e-4 |

All designs: 3 place-and-route seeds ran, RTL check PASS, 1 sample/cycle, 1 cycle latency.
Fmax across seeds is in `results/phase9/margin48_validated.csv`.

## BER versus logic cells (the plot Chen asked for, at 48 taps)
`results/phase9/ber_vs_cells_loss40_t48.png` (script `python/flow/plot_ber_vs_cells_48.py`) shows the
hand-CSD baseline, an 11-design uniform bit-width sweep (W 9 to 12, one common f, offset re-centred;
`uniform_sweep_validated.csv` + the two ablation rows) and the 8 validated margin-guided designs, all
on the same 100,000,200-bit held-out stream with real place-and-route. Margin-guided designs are below
the uniform sweep at every BER. Uniform sweep points: 2,382 to 5,158 cells, Fmax 13.7 to 16.8 MHz.

## Reading
- The smallest margin-guided design that meets BER <= 2e-4 uses 2,612 cells, 49% fewer than the
  baseline's 5,156, with Fmax 15.7 vs 13.9 MHz (+13%). It fits the UP5K with half the device free.
  Its BER is 1.95e-4 (limit 2e-4), so the margin is thin; 2,655 cells at 1.82e-4 is the safer pick.
- Cost against error is a smooth trade: 24% fewer cells (3,903) costs only 2% more BER (1.30e-4 vs
  1.27e-4); 40% fewer (3,096) costs 13% more.
- Against uniform widths with the same offset at about the same BER: 2,612 vs 3,050 cells (-14%,
  both near 1.95e-4 to 1.99e-4) and 2,655 vs 3,274 cells (-19%, BER 1.82e-4 vs 1.89e-4). So most of
  the saving comes from using fewer bits at all (uniform W10/f7 alone is -41%); the per-tap
  allocation adds another 14 to 19%. Fmax is slightly lower than the uniform designs (15.6 to 15.7
  vs 16.1 to 16.3 MHz).
- Where the bits go (2,655-cell design): coefficient fraction bits average 6.2 (range 2 to 8 vs 10
  everywhere), and sample LSBs are dropped progressively along the delay line (2 bits on the early
  taps, 4 in the middle, 7 to 9 on the last taps, so those see only 3 to 5 bits). The taps near the
  main cursor keep the most precision. The proxy cost under-predicts real cells (about 2,000 vs 2,655)
  but ranks designs well; predicted BER tracks measured within about 3% (1.98e-4 vs 1.95e-4).
- The BER limit is met but the symbol-error limit (2e-4, binding for the baseline too) is not, by any
  design: the 48-tap baseline already has DER 2.54e-4. Margin guidance does not fix that; a longer
  or better filter would be needed first.

## Context from the review Chen cited
Jang et al., IEEE OJ-SSCS 2024 (doi 10.1109/OJSSCS.2024.3506692): receiver FFEs have up to 40 to 50 taps
(Sec. II.A), so 48 taps is in the usual range; FFE cost is multipliers growing with taps (Sec. II.C, Fig. 11);
7-bit ADCs at 112 Gb/s and 6-bit at 224 Gb/s (Sec. II.A), narrower than our 12-bit samples; no FFE
coefficient word-length study is given. Read from the open-access PDF text only.

## Caveats
- One channel (our own 40 dB build), one filter, one margin stream, one held-out stream. Counts are
  large (about 13k to 20k errors per design) so counting noise is small, but there are no repeat runs.
- The uniform ablation is a coarse grid (W 8 to 12, one common f, screened on 4M symbols with a 5%
  guard band); a finer grid could move its numbers a little.
- The search picked among 24 candidates and 8 were validated on the held-out stream; the selection
  used the separate 4M screening stream, not the held-out one.
- Sample width W below 12 changes the ADC resolution assumption (as in the 5-tap work); the best
  designs use W = 12 apart from the 2,829-cell design (W = 10).
- MOSAIC was not used. The cell proxy is our own simple model, not a tool estimate.

Reproduce: `python3 python/flow/margin48.py search && ... pick && ... screen && ... validate <labels>`
and `... uniform`. Outputs: `results/phase9/` (paths, candidates, screening and validated CSVs,
RTL and result.json for each validated design).
