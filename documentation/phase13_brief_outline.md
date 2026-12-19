# Phase 13: results for the TCAS-II brief, and a candidate lead claim

Figure: `results/phase13/ber_vs_logic_both_channels.png` (uniform widths against margin-guided, both channels). Full five-variant plots: `results/phase11/ablation_ber_vs_cells.png` (40 dB channel) and `results/phase12/ablation_ber_vs_cells.png` (second channel). Table data: `results/phase13/ablation_both_channels.csv`.

## Ablation table (48 taps, P12 start, iCE40 UP5K logic cells; smallest validated design at BER <= 2e-4)

| Variant | 40 dB channel | vs uniform | Second channel | vs uniform |
|---|---|---|---|---|
| all Q1.10, no trimming (baseline) | 5,156 | | 4,587 | |
| uniform widths + offset | 3,050 | 0 | 2,406 | 0 |
| tap magnitude, no margin | 3,152 | 3% more | 1,980 | 18% fewer |
| sample trimming only | 3,762 | 23% more | 2,977 | 24% more |
| coefficient widths only | 2,940 | 4% fewer | 1,937 | 19% fewer |
| both, margin-guided | 2,612 | 14% fewer | 1,596 | 34% fewer |

Against the unconstrained baseline, margin-guided widths use 49% fewer cells on the 40 dB channel and 65% fewer on the second. Fmax at these points is 15.7 to 18.5 MHz, similar to or above the uniform designs (16.1 and 16.8 MHz); latency is 1 cycle everywhere.

DER <= 2e-4 (BER <= 1e-4), second channel only (no 48-tap design reaches it on the 40 dB channel): margin-guided 2,897 cells (DER 1.946e-4), uniform 3,679, coefficient widths only 3,494, trimming only 3,558, baseline 4,587. The tap-magnitude rule had no validated design below BER 1e-4 (closest 3,066 cells at 1.003e-4).

## Candidate lead claim

**Recommended:** "Deciding per-tap coefficient widths and sample-LSB trimming together, guided by the decision margin, cuts the logic of a long (48-tap) PAM4 FFE by 14% (40 dB channel) and 34% (second channel) against the best uniform-width design at the same BER, and 49% and 65% against the unconstrained design, with equal or higher Fmax and the same one-cycle latency."

Why this one:

- It holds on both channels in direction and ordering; only the size differs, so quote both numbers rather than an average.
- The ablation shows it is the combination that matters: neither half alone gives the full saving, and trimming alone is worse than uniform on both channels.
- It is the claim with the most validated points and the fewest caveats.

Claims I would not lead with:

- "Tap magnitude is a good proxy for bit width": it lost to uniform on one channel and won on the other, so it is inconsistent.
- Any claim about meeting both limits at low cost with 48 taps: that only holds on the second channel, with a thin DER margin (2.7%). On the 40 dB channel meeting DER <= 2e-4 needs about 80 taps (BER 6.2e-5, DER 1.25e-4), which does not fit the UP5K; its cost (about 7,730 cells) is an estimate.
- Anything about agent-based search or a pipelined version (not run in this round, per Chen).

## What the brief can and cannot say

- Both limits (BER and DER <= 2e-4) are this project's own targets, not a standard's; the 802.3dj material uses DER0 = 1e-4 for COM in some contexts, which would be stricter (BER 5e-5). No design here meets DER <= 1e-4.
- The second channel is a model built from the same file family and package model, with the package stretch chosen so 48 taps lands near 1e-4 BER. It supports "not specific to one channel", not generality.
- Proxy cost under-predicts real cells (by about 25% at 2,655 cells); results are post-place-and-route cells.
- Validated points per variant are few (4 to 11), and "smallest passing" means smallest validated.

## Suggested outline (short-format paper; check the current TCAS-II author guidelines for page and reference limits, which I did not verify)

1. Introduction: FFE length and bit-width cost in ADC-based 200G/lane PAM4 receivers; the gap (cited surveys give 40 to 50 taps and per-tap multiplier cost but no coefficient word-length study; Jang et al., IEEE OJ-SSCS 2024).
2. Method: LS-trained FFE, hand-CSD direct form, margin estimate (error mean and sigma, predicted BER 0.75 Q(z)), greedy removal of coefficient fraction bits and sample LSBs, offset re-centring.
3. Experimental protocol: two channels, separate design, margin, calibration and held-out streams, RTL check against the bit-exact model, 3-seed place-and-route.
4. Results: BER-vs-logic plot for both channels (Figure 1); ablation table (Table I); tap-count context (5, 16, 32, 48 taps).
5. Limits and discussion: DER versus BER, the 80-tap reference, caveats above.
6. Conclusion.

## Open items for Chen

- Whether the lead claim should be quoted at BER <= 2e-4 only, or also against DER <= 2e-4 given that only the second channel meets it at 48 taps.
- Whether a third channel (or a real second public channel) is wanted before submission, since the second channel was tuned for severity.
- Whether the 80-tap reference needs a margin-guided pass (it was not run).
