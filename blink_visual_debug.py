
import numpy as np
import matplotlib.pyplot as plt
import stress_test

stress_test.rng = np.random.default_rng(42)

TARGETS = {122, 332}

for trial in range(1, 333):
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

    if trial not in TARGETS:
        continue

    smoothed = np.convolve(
        np.pad(signal, (2, 2), mode="edge"),
        np.ones(5) / 5,
        mode="valid"
    )

    plt.figure(figsize=(10, 4))
    plt.plot(t, signal, alpha=0.4, label="Raw signal")
    plt.plot(t, smoothed, label="Smoothed signal")

    for blink in blinks:
        plt.axvline(
            blink, color="red",
            linestyle="--", alpha=0.7
        )

    plt.xlim(1.6, 3.0)
    plt.title(f"CareLink - Trial {trial}")
    plt.xlabel("Time (seconds)")
    plt.ylabel("Sensor value")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    filename = f"trial_{trial}_signal.png"
    plt.savefig(filename, dpi=150)
    print("Saved:", filename)
    plt.close()
