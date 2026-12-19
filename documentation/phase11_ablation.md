# Phase 11: what each width decision buys (ablation)

48-tap trained FFE, 40 dB channel, P12 start (12-bit samples, Q1.10 coefficients), hand-CSD direct form, 1 sample per cycle, latency 1 cycle. Same protocol as Phase 9: design and margin streams separate from the 50,000,100-symbol held-out stream (seed 22), 3 place-and-route seeds, iCE40 UP5K.

## Variants

| Variant | What is allowed to change | How widths are chosen |
|---|---|---|
| uniform widths + offset | the same coefficient bits and sample bits on every tap | swept (Phase 9) |
| tap magnitude, no margin | per-tap coefficient bits f[k] and dropped sample LSBs t[k] | rule from \|c_k\|: f[k] = fmax - r log2(cmax/\|c_k\|), t[k] = floor(q log2(cmax/\|c_k\|)); fmax, r, q and W swept (360 designs), screened by measured BER only |
| sample trimming only | t[k] only; coefficients stay Q1.10 | margin-guided greedy search |
| coefficient widths only | f[k] only; no samples dropped | margin-guided greedy search |
| both (margin-guided) | f[k] and t[k] | margin-guided greedy search (Phase 9) |

All variants re-centre the output with the offset b. "Margin-guided" means the greedy search removes the bit that saves the most logic per unit of decision margin used.

## Results (validated, 50,000,100 held-out symbols, 100,000,200 bits)

Smallest validated design meeting each BER:

| Variant | Cells at BER <= 2e-4 | BER | Cells at BER <= 1.5e-4 | Validated points |
|---|---|---|---|---|
| uniform widths + offset | 3,050 | 1.99e-4 | 3,783 | 11 |
| tap magnitude, no margin | 3,152 | 1.91e-4 | 3,796 | 8 |
| sample trimming only | 3,762 | 1.86e-4 | 4,309 | 4 |
| coefficient widths only | 2,940 | 1.86e-4 | 3,549 | 4 |
| both (margin-guided) | 2,612 | 1.95e-4 | 3,096 | 9 |

Relative to uniform at BER 2e-4: coefficient widths alone save 4%, both decisions together save 14%. Relative to the 5,156-cell baseline (all taps Q1.10, no trimming): 43% (coefficients only) and 49% (both).

Plot: `results/phase11/ablation_ber_vs_cells.png`. All points: `results/phase11/ablation_points.csv`; table: `ablation_table.csv`.

## What the ablation says

- The decision margin matters only when it drives both decisions together. Coefficient widths alone beat uniform by a small amount (4%); sample trimming alone does worse than uniform widths, because the uniform design also shrinks the coefficients.
- A tap-magnitude rule does not beat uniform. The best magnitude-rule design (3,152 cells) is within 3% of the best uniform design (3,050). In this test, tap size by itself was not a useful guide to how much precision a tap needs; I did not analyse why.
- Combining the two decisions saves much more (14%) than either alone (4% for coefficients, none for trimming). A likely reason is that with full Q1.10 coefficients most of the cost is in the coefficient digits, so trimming samples first saves little; I did not test this directly.
- Fmax stays 15 to 16 MHz for every variant near the BER limit, so the saving is in cells, not speed.

## Caveats

- Validated points per variant are few (4 to 11), chosen from a 4M-symbol screen; the quoted smallest design is the smallest I validated, not a proven minimum. A neighbouring unscreened point could be slightly cheaper.
- The magnitude rule has three knobs and one functional form. A different rule (for example weighting by the tap's sample variance) might do better; the conclusion is for this rule.
- BER <= 2e-4 is met by all of these but no design here meets DER <= 2e-4 (DER is about 3.7e-4 to 4.0e-4 at the BER limit); see Phase 10.
- Single channel (40 dB, our own build). Phase 12 repeats this on a second channel.

Files: `python/flow/ablation48.py`, `python/flow/ablation48_table.py`, `results/phase11/`.
