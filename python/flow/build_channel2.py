"""Phase 12: front end (CTLE gain, sampling phase) for the second channel, `loss30pkg`.

Same selection rule as the other levels (python/dj/run_phase3.py): the CTLE setting and sampling phase
that minimise the 5-tap MMSE error power.  Writes results/dj/loss30pkg/summary.json (the file
sweep.load_front_end reads) and prints how long the pulse memory is.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "dj")]
from dj.channel_model import LEVELS, OVERSAMPLE, Level  # noqa: E402
from dj.ffe_design import choose_front_end  # noqa: E402

name = "loss30pkg"
level = Level(name)
fe = choose_front_end(level)
v = fe["pulses"]["victim"]
cur = int(np.argmax(np.abs(v)))
info = {"level": name, "label": LEVELS[name]["label"], "channel_loss_db_at_nyquist": level.channel_loss_db,
        "loss_with_package_and_terminations_db": level.total_loss_db, "package_included": level.with_package,
        "ctle_dc_gain_db": fe["g_dc_db"], "sampling_phase": fe["phase"], "oversample": OVERSAMPLE,
        "ctle_sweep": fe["sweep"], "victim_pulse_mV": [1e3 * float(a) for a in v], "cursor_index": cur,
        "five_tap_error_power": fe["error_power"]}
out = ROOT / "results" / "dj" / name
out.mkdir(parents=True, exist_ok=True)
(out / "summary.json").write_text(json.dumps(info, indent=1) + "\n")
print(f"channel {level.channel_loss_db:.1f} dB, with package {level.total_loss_db:.1f} dB; CTLE {fe['g_dc_db']:+.0f} dB, phase {fe['phase']}")
print("pulse samples (mV), cursor at", cur)
rel = np.abs(v) / abs(v[cur])
print("post-cursor samples above 1% / 0.5% of peak:", int(np.sum(rel[cur + 1:] > 0.01)), int(np.sum(rel[cur + 1:] > 0.005)),
      "; last index above 1%:", int(np.max(np.nonzero(rel > 0.01)[0]) - cur))
