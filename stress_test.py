
import numpy as np
from stream_detector_v9 import StreamBlinkDetector
FS = 200
DURATION = 8
TRIALS = 2000
rng = np.random.default_rng(20261121)


def generate_signal(blinks, noise, amplitude, width):
    t = np.arange(0, DURATION, 1 / FS)

    signal = 180 + rng.normal(0, noise, len(t))

    for blink in blinks:
        signal -= amplitude * np.exp(
            -0.5 * ((t - blink) / width) ** 2
        )

    return t, signal


def run_detector(t, signal):
    detector = StreamBlinkDetector(FS)
    results = []

    for time, value in zip(t, signal):
        gesture = detector.process_sample(value, time)

        if gesture:
            results.append(gesture)

    return results


def main():
    print("\n===== CARELINK STRESS TEST =====")

    passed = 0
    failed = 0

    failures = []

    for trial in range(TRIALS):

        test_type = trial % 5

        noise = rng.uniform(1, 12)
        amplitude = rng.uniform(45, 100)
        width = rng.uniform(0.04, 0.09)

        if test_type == 0:
            # Natural single blinks
            blinks = [1.0, 3.0, 5.0]
            expected = []

        elif test_type == 1:
            # Double blink with variable timing
            gap = rng.uniform(0.25, 0.55)
            blinks = [2.0, 2.0 + gap]
            expected = ["NEXT"]

        elif test_type == 2:
            # Rapid blinking
            gap = rng.uniform(0.25, 0.45)
            blinks = [2.0 + i * gap for i in range(6)]
            expected = ["SELECT"]

        elif test_type == 3:
            # Noise without blinking
            blinks = []
            expected = []

        else:
            # Three or four blinks must be ignored
            count = int(rng.integers(3, 5))
            blinks = [2.0 + i * 0.35 for i in range(count)]
            expected = []

        t, signal = generate_signal(
            blinks, noise, amplitude, width
        )

        detected = run_detector(t, signal)

        if detected == expected:
            passed += 1
        else:
            failed += 1

            failures.append({
                "trial": trial + 1,
                "type": test_type,
                "expected": expected,
                "detected": detected,
                "noise": round(noise, 2),
                "amplitude": round(amplitude, 2),
                "width": round(width, 3)
            })

    print("\n===== FINAL RESULTS =====")
    print("Total trials:", TRIALS)
    print("Passed:", passed)
    print("Failed:", failed)
    print(f"Pass rate: {passed / TRIALS * 100:.2f}%")

    if failures:
        print("\nFirst 10 failures:")

        for failure in failures[:10]:
            print(failure)

    else:
        print("\nAll randomized synthetic tests passed.")


if __name__ == "__main__":
    main()
