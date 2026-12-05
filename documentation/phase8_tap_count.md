# Phase 8: tap-count comparison on one long-impulse-response channel

Request (Prof. Chen, 2026-12-01): compare the 5-tap FFE with longer time-domain FFEs on one
long-impulse-response channel, same quantized receiver samples, same training data, same
held-out sequence, same bit widths (P12) and throughput (1 sample/cycle).

## Setup
- Channel: `loss40`, our own build (worst public 802.3dj 35.4 dB file plus our simplified package
  model; CTLE DC gain -14 dB, sampling phase 21, PAM4). Not an official 40 dB channel.
- Samples: Q3.8 codes (12 bit), one input gain shared by all filters; no sample clipped in either stream.
- Training: least squares on the quantized codes, 2,000,000 symbols (seed 11). Decision delay chosen on the
  training data only, filter rescaled to unit gain on the wanted symbol, then coefficient scaling so the
  largest tap is at most 1.5 and quantization to Q1.10.
- Held-out test: 50,000,100 symbols = 100,000,200 bits (seed 22, a separate stream; nothing from it used in design).
- Hardware: hand-CSD direct-form RTL, one sample/cycle, 1 cycle latency by construction. RTL checked against the
  bit-exact model (20,000 cycles, all PASS). Yosys 0.70 + nextpnr 0.11.1 on iCE40 UP5K, 3 seeds, median Fmax.

## Results (P12, loss40)
| Taps | Bit errors / bits tested | BER | DER | Logic cells | Fmax median (min-max) MHz | Latency |
|---|---|---|---|---|---|---|
| 5  | 8,305,747 / 100,000,200 | 8.31e-2 | 1.66e-1 | 617  | 22.6 (22.2-23.2) | 1 cycle, 44 ns |
| 16 | 3,894,585 / 100,000,200 | 3.90e-2 | 7.79e-2 | 1810 | 17.5 (17.0-17.7) | 1 cycle, 57 ns |
| 32 | 25,663 / 100,000,200    | 2.57e-4 | 5.13e-4 | 3596 | 14.7 (14.7-15.2) | 1 cycle, 68 ns |
| 48 | 12,686 / 100,000,200    | 1.27e-4 | 2.54e-4 | 5156 | 13.9 (13.5-14.0) | 1 cycle, 72 ns |

Reference: the earlier 5-tap design (analytic MMSE) on the same stream: 8,305,584 errors, 681 cells, 21.2 MHz.
Floating-point coefficients give nearly the same errors as quantized ones (48 taps: 12,562 vs 12,686), so
quantization is not the limit here; the number of taps is.

## Reading
- At 40 dB the 5-tap and 16-tap filters do not work (BER 8e-2 and 4e-2). Taps are needed to reach the echo
  about 17 UI after the cursor and the wide pre-cursor.
- Against the project limit (BER and DER at most 2e-4): 48 taps meets BER (1.27e-4) but not DER (2.54e-4);
  32 taps meets neither. No tested size meets the DER limit on this channel; a longer filter would be needed.
- Cost: 48 taps use 5,156 of 5,280 cells (97.6%) and Fmax falls from 22.6 to 13.9 MHz.
- Latency is 1 cycle in every design because the datapath is combinational between registers, so extra taps
  show up as a lower Fmax (longer ns per cycle) rather than more cycles. A pipelined version would trade the
  other way (higher Fmax, more cycles); not built.

- Do extra taps pay off? 5 to 48 taps: BER about 650 times lower for 8.4 times the cells and 0.61 times the
  Fmax. 32 to 48 taps: BER halves for 1.4 times the cells and 5% lower Fmax, and it crosses the BER limit.

## Caveats
- One channel, one training seed, one held-out stream; no confidence intervals beyond the error counts.
- The channel is our own simplified package model, not an official 802.3dj reference.
- The earlier tap sweep used analytic MMSE (not data-trained), so its numbers differ slightly from these.
- MOSAIC was not used.

Reproduce: `python3 python/flow/tap_compare.py --level loss40 --taps 5,16,32,48 --test-symbols 50000000 --hw`
Outputs: `results/phase8/tap_compare_loss40.{json,csv}` and per-design folders.
