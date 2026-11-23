
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks

import stress_test

TARGET = 1565
FS = stress_test.FS

# Reproduce the independent test dataset
stress_test.rng = np.random.default_rng(20261121)

for trial in range(1, TARGET + 1):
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

    if trial != TARGET:
        continue

    smoothed = np.convolve(
        np.pad(signal, (2, 2), mode="edge"),
        np.ones(5) / 5,
        mode="valid"
    )

    peaks, properties = find_peaks(
        -smoothed,
        prominence=12,
        distance=int(0.15 * FS)
    )

    print("\n===== TRIAL 1565 =====")
    print("Intended blinks:", blinks)
    print("Noise:", round(noise, 2))
    print("Amplitude:", round(amplitude, 2))
    print("Width:", round(width, 3))

    print("\nCandidate peaks:")
    for i, peak in enumerate(peaks):
        peak_time = t[peak]

        if 1.8 <= peak_time <= 3.3:
            print(
                f"Time: {peak_time:.3f}s | "
                f"Prominence: "
                f"{properties['prominences'][i]:.2f}"
            )

    plt.figure(figsize=(12, 5))

    plt.plot(
        t, signal,
        alpha=0.4,
        label="Raw signal"
    )

    plt.plot(
        t, smoothed,
        label="Smoothed signal"
    )

    for blink in blinks:
        plt.axvline(
            blink,
            color="green",
            linestyle="--",
            alpha=0.6
        )

    for peak in peaks:
        if 1.8 <= t[peak] <= 3.3:
            plt.scatter(
                t[peak],
                smoothed[peak],
                color="red",
                s=45
            )

    plt.xlim(1.8, 3.3)
    plt.xlabel("Time (seconds)")
    plt.ylabel("Sensor value")
    plt.title("CareLink V8 - Trial 1565")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    plt.savefig(
        "trial_1565_signal.png",
        dpi=150
    )

    print("\nSaved: trial_1565_signal.png")

    plt.show()
