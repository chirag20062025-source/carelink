
import numpy as np
from scipy.signal import find_peaks

import stress_test
from stream_detector_v8 import StreamBlinkDetector

TRIALS = 2000
FS = stress_test.FS

# Reproduce the existing 2000-trial dataset
stress_test.rng = np.random.default_rng(20261121)

# Experimental filter settings
WEAK_PROMINENCE = 20
NEARBY_WINDOW = 0.20

total_registered = 0
flagged_peaks = []
flagged_trials = set()
flagged_near_intended = 0

print("\n===== CARELINK V9 FILTER ANALYSIS =====")

for trial in range(1, TRIALS + 1):
    test_type = (trial - 1) % 5

    noise = stress_test.rng.uniform(1, 12)
    amplitude = stress_test.rng.uniform(45, 100)
    width = stress_test.rng.uniform(0.04, 0.09)

    if test_type == 0:
        blinks = [1.0, 3.0, 5.0]
    elif test_type == 1:
        gap = stress_test.rng.uniform(0.25, 0.55)
        blinks = [2.0, 2.0 + gap]
    elif test_type == 2:
        gap = stress_test.rng.uniform(0.25, 0.45)
        blinks = [2.0 + i * gap for i in range(6)]
    elif test_type == 3:
        blinks = []
    else:
        count = int(stress_test.rng.integers(3, 5))
        blinks = [2.0 + i * 0.35 for i in range(count)]

    t, signal = stress_test.generate_signal(
        blinks, noise, amplitude, width
    )

    detector = StreamBlinkDetector(FS)
    registered = []

    for current_time, value in zip(t, signal):
        previous = detector.last_blink

        detector.process_sample(value, current_time)

        if detector.last_blink != previous:
            peak_time = float(detector.last_blink)

            data = np.array(detector.samples)
            smoothed = np.convolve(
                np.pad(data, (2, 2), mode="edge"),
                np.ones(5) / 5,
                mode="valid"
            )

            peaks, properties = find_peaks(
                -smoothed,
                prominence=12,
                distance=int(0.15 * FS)
            )

            if len(peaks):
                peak_times = current_time - (
                    len(data) - 1 - peaks
                ) / FS

                index = int(np.argmin(
                    np.abs(peak_times - peak_time)
                ))

                prominence = float(
                    properties["prominences"][index]
                )

                registered.append(
                    (peak_time, prominence)
                )

    total_registered += len(registered)

    for i, (peak_time, prominence) in enumerate(registered):
        if prominence >= WEAK_PROMINENCE:
            continue

        nearby_strong = any(
            abs(other_time - peak_time) <= NEARBY_WINDOW
            and other_prominence >= WEAK_PROMINENCE
            for j, (other_time, other_prominence)
            in enumerate(registered)
            if j != i
        )

        if nearby_strong:
            flagged_trials.add(trial)

            near_intended = any(
                abs(peak_time - blink) <= 0.12
                for blink in blinks
            )

            if near_intended:
                flagged_near_intended += 1

            flagged_peaks.append(
                (trial, round(peak_time, 3),
                 round(prominence, 2),
                 near_intended)
            )

print("Trials analyzed:", TRIALS)
print("Registered peaks:", total_registered)
print("Flagged peaks:", len(flagged_peaks))
print("Trials affected:", len(flagged_trials))
print("Flagged near intended blinks:",
      flagged_near_intended)

print("\nFirst 20 flagged peaks:")
for item in flagged_peaks[:20]:
    print(item)

print("\nTrial 1565 flagged:",
      1565 in flagged_trials)

print("\nAnalysis complete.")
