
import numpy as np
from scipy.signal import find_peaks

from stress_test import FS, generate_signal
import stress_test

# Reproduce the original stress test exactly
stress_test.rng = np.random.default_rng(42)

print("\n===== CARELINK BLINK DIAGNOSTIC =====")

for trial in range(35):
    test_type = trial % 5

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

    t, signal = generate_signal(
        blinks, noise, amplitude, width
    )

    if trial == 34:
        print("\nTRIAL 35")
        print("Intended blink times:", blinks)
        print("Noise:", round(noise, 2))
        print("Amplitude:", round(amplitude, 2))
        print("Width:", round(width, 3))

        # Same smoothing as V1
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

        print("\nDetected peaks in full signal:")

        for i, peak in enumerate(peaks):
            peak_time = t[peak]

            if 1.8 <= peak_time <= 3.2:
                print(
                    f"Time: {peak_time:.3f}s | "
                    f"Prominence: "
                    f"{properties['prominences'][i]:.2f}"
                )

        print("\nPeak analysis near each intended blink:")

        for blink_time in blinks:
            nearby = [
                i for i, peak in enumerate(peaks)
                if abs(t[peak] - blink_time) <= 0.12
            ]

            if nearby:
                i = min(
                    nearby,
                    key=lambda j: abs(t[peaks[j]] - blink_time)
                )
                print(
                    f"Intended: {blink_time:.2f}s | "
                    f"Peak: {t[peaks[i]]:.3f}s | "
                    f"Prominence: "
                    f"{properties['prominences'][i]:.2f}"
                )
            else:
                print(
                    f"Intended: {blink_time:.2f}s | "
                    "No qualifying peak"
                )

        break
