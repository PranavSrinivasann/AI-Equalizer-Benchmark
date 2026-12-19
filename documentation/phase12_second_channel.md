# Phase 12: the same comparison on a second long-memory channel

Goal (from Chen's request): repeat the 48-tap comparison on one other long-memory channel with a different impulse response, with the same training and screening protocol, a separate final test stream, and report logic cells, Fmax and latency.

## The channel (`loss30pkg`)

Built from files already in the repo, with no new downloads:

- The `loss30` 802.3dj cable channel files (a different physical channel from the `loss40` OSFP files), 30.6 dB at Nyquist.
- The same simplified package model used for `loss40`, with the package line lengths stretched to 2.15 x (`pkg_scale` in `python/dj/channel_model.py`). Total loss with package and terminations: 44.7 dB.
- Front end chosen by the same rule as the other levels (5-tap MMSE error power): CTLE DC gain -15 dB (the lowest setting in the sweep), sampling phase 10 of 32. `python/flow/build_channel2.py` writes `results/dj/loss30pkg/summary.json`.
- Memory: 47 post-cursor symbols above 1% of the peak (loss40: about 45 by the same measure, last above 1% at 50 against 59).

Impulse response, loss, and crosstalk set all differ from `loss40`, and the memory is similar, so it fits "different impulse response, long memory".

**Caveats on how it was chosen.**

- I set the package stretch factor by trying 2.0, 2.1, 2.15, 2.2 and so on, and kept 2.15 because a 48-tap FFE then lands near BER 1e-4, like `loss40`. Without that, 48 taps gave 3e-5 (at 2.1) or 1.8e-4 (at 2.2) on a 5M-symbol pilot. The severity is therefore tuned to make the comparison meaningful, and the channel is not an independent measurement.
- It is a model built from related file sets and one package model, not a second independent public channel. Downloading further IEEE files was not possible from the workspace.
- CTLE is at the edge of the swept range (-15 dB).
- Without the package, the same cable files need only 32 taps for zero errors in 20M bits (pilot), so this channel does not behave like `loss40` unless the package is stretched.

## Protocol

Identical to Phases 8, 9 and 11: LS training on 2,000,000 symbols (seed 11, Q3.8 samples), P12, hand-CSD direct form, 1 sample/cycle, held-out stream 50,000,100 symbols = 100,000,200 bits (seed 22), RTL check against the bit-exact model, 3 place-and-route seeds, iCE40 UP5K. Margin search and screening used separate streams (seeds 777, 888 calibration, 33 screen).

## Tap count (held-out)

| Taps | Bit errors | BER | DER | Logic cells | Fmax | Latency |
|---|---|---|---|---|---|---|
| 5 (analytic) | 4,922,465 | 4.9e-2 | 9.8e-2 | 508 | 23.7 MHz | 1 cycle |
| 16 | 790,662 | 7.9e-3 | 1.6e-2 | 1,678 | 17.2 MHz | 1 cycle |
| 32 | 633,286 | 6.3e-3 | 1.3e-2 | 3,009 | 15.9 MHz | 1 cycle |
| 48 | 9,237 | 9.2e-5 | 1.85e-4 | 4,587 | 15.0 MHz | 1 cycle |

On this channel 48 taps meets both BER <= 2e-4 and DER <= 2e-4 (DER 1.85e-4). Taps 16 and 32 are far from either limit.

## Width allocation (validated, 50M symbols)

Smallest validated design meeting each criterion. "DER <= 2e-4" is BER <= 1e-4 with Gray coding.

| Variant | Cells, BER <= 2e-4 | Cells, BER <= 1.5e-4 | Cells, DER <= 2e-4 |
|---|---|---|---|
| uniform widths + offset | 2,406 | 3,029 | 3,679 |
| tap magnitude, no margin | 1,980 | 2,933 | none validated (best 3,066: BER 1.003e-4) |
| sample trimming only | 2,977 | 3,030 | 3,558 |
| coefficient widths only | 1,937 | 2,106 | 3,494 |
| both (margin-guided) | 1,596 | 1,806 | 2,897 |

Unconstrained 48-tap baseline (all Q1.10): 4,587 cells. At BER <= 2e-4 the margin-guided design (1,596 cells, BER 1.88e-4, 18.5 MHz) saves 65% against the baseline and 34% against the best uniform design. At DER <= 2e-4 the margin-guided design (2,897 cells, BER 9.73e-5, DER 1.946e-4, 15.2 MHz) saves 37% against the baseline and 21% against uniform; its DER margin is thin (2.7%).

Fmax: 15 to 19 MHz across the validated designs; latency 1 cycle for all.

Plot: `results/phase12/ablation_ber_vs_cells.png`. Data: `ablation_points.csv`, `ablation_table.csv`, `margin48_validated.csv`, `uniform_sweep_validated.csv`, `ablation_validated.csv`, `tap_compare_loss30pkg.json`.

## Comparison with the 40 dB channel

- Same ordering on both channels at BER 2e-4: both decisions together are cheapest, then coefficient widths only, then the others. Margin-guided is 14% (loss40) and 34% (this channel) below uniform.
- Sample trimming only was worse than uniform on both channels (loss40: 3,762 against 3,050; this channel: 2,977 against 2,406, both at BER 2e-4).
- The tap-magnitude rule did not beat uniform on loss40 (3% worse) but did on this channel (18% better at BER 2e-4); that conclusion is not robust across channels.
- Only this channel meets DER <= 2e-4 with 48 taps; loss40 needs about 80.

## Caveats

- Validated points per variant are few (4 to 10) and the quoted figures are the smallest I validated; the magnitude rule, searches and 4M screen were not tuned per channel (screen limits 1.9e-4 and 1.05e-4 for this channel).
- Proxy cost under-predicts real cells here too.
- One extra channel built from the same model family; this supports "the ordering is not specific to one channel" but not a general claim.
