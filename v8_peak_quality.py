
import numpy as np
from scipy.signal import find_peaks

import stress_test
from stream_detector_v8 import StreamBlinkDetector

TARGET = 1565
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

    detector = StreamBlinkDetector(stress_test.FS)

    print("\n===== V8 PEAK QUALITY TRACE =====")
    print("Intended blinks:", blinks)

    for current_time, value in zip(t, signal):
        previous = detector.last_blink

        gesture = detector.process_sample(
            value, current_time
        )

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
                distance=int(0.15 * detector.fs)
            )

            if len(peaks):
                times = current_time - (
                    len(data) - 1 - peaks
                ) / detector.fs

                index = int(np.argmin(
                    np.abs(times - peak_time)
                ))

                baseline = np.percentile(
                    smoothed, 85
                )

                depth = (
                    baseline - smoothed[peaks[index]]
                )

                prominence = properties[
                    "prominences"
                ][index]

                print(
                    f"Peak: {peak_time:.3f}s | "
                    f"Registered: {current_time:.3f}s | "
                    f"Prominence: {prominence:.2f} | "
                    f"Depth: {depth:.2f}"
                )

        if gesture:
            print(
                f"Gesture: {gesture} "
                f"at {current_time:.3f}s"
            )

print("\nTrace complete.")
