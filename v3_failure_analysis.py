
import io
import contextlib
import numpy as np
from scipy.signal import find_peaks

import stress_test
from stream_detector_v3 import StreamBlinkDetector

# Reproduce the original 500 seeded scenarios
stress_test.rng = np.random.default_rng(42)

TARGETS = {122, 197, 332}
FS = stress_test.FS


def analyze_trial(trial_number, blinks, noise, amplitude, width):
    t, signal = stress_test.generate_signal(
        blinks, noise, amplitude, width
    )

    detector = StreamBlinkDetector(FS)
    gestures = []

    with contextlib.redirect_stdout(io.StringIO()):
        for current_time, value in zip(t, signal):
            gesture = detector.process_sample(value, current_time)
            if gesture:
                gestures.append(gesture)

    smoothed = np.convolve(
        np.pad(signal, (2, 2), mode="edge"),
        np.ones(5) / 5,
        mode="valid"
    )

    peaks, properties = find_peaks(
        -smoothed,
        prominence=30,
        distance=int(0.15 * FS)
    )

    print(f"\n===== TRIAL {trial_number} =====")
    print("Intended blink times:", [round(x, 3) for x in blinks])
    print("Detected gestures:", gestures)
    print("Noise:", round(noise, 2))
    print("Amplitude:", round(amplitude, 2))
    print("Width:", round(width, 3))

    print("\nFull-signal peak analysis:")

    for blink in blinks:
        nearby = [
            i for i, peak in enumerate(peaks)
            if abs(t[peak] - blink) <= 0.15
        ]

        if nearby:
            i = min(
                nearby,
                key=lambda j: abs(t[peaks[j]] - blink)
            )
            print(
                f"Blink at {blink:.3f}s -> "
                f"peak at {t[peaks[i]]:.3f}s, "
                f"prominence "
                f"{properties['prominences'][i]:.2f}"
            )
        else:
            print(
                f"Blink at {blink:.3f}s -> "
                "NO QUALIFYING PEAK"
            )


print("\n===== CARELINK V3 FAILURE ANALYSIS =====")

for trial in range(1, max(TARGETS) + 1):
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

    if trial in TARGETS:
        analyze_trial(
            trial, blinks, noise, amplitude, width
        )
    else:
        # Still generate the signal to preserve
        # the exact random-number sequence.
        stress_test.generate_signal(
            blinks, noise, amplitude, width
        )

print("\nAnalysis complete.")
