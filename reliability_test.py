
import numpy as np
from stream_detector import StreamBlinkDetector

FS = 200
DURATION = 12
BASELINE = 180
AMPLITUDE = 85

rng = np.random.default_rng(42)


def generate_signal(blink_times, noise=2):
    t = np.arange(0, DURATION, 1 / FS)
    signal = BASELINE + rng.normal(0, noise, len(t))

    for blink in blink_times:
        signal -= AMPLITUDE * np.exp(
            -0.5 * ((t - blink) / 0.06) ** 2
        )

    return t, signal


def run_detector(t, signal):
    detector = StreamBlinkDetector(FS)
    gestures = []

    for time, value in zip(t, signal):
        gesture = detector.process_sample(value, time)

        if gesture:
            gestures.append(gesture)

    return gestures


def test_case(name, blinks, expected, noise=2):
    t, signal = generate_signal(blinks, noise)
    detected = run_detector(t, signal)

    passed = detected == expected

    print(f"\nTEST: {name}")
    print("Expected:", expected)
    print("Detected:", detected)
    print("Result:", "PASS" if passed else "FAIL")

    return passed


def main():
    print("\n===== CARELINK RELIABILITY TEST =====")

    results = []

    results.append(test_case(
        "Natural single blinks",
        [1, 3, 5, 7],
        []
    ))

    results.append(test_case(
        "Double blink command",
        [2, 2.4],
        ["NEXT"]
    ))

    results.append(test_case(
        "Fast blink selection",
        [2, 2.35, 2.7, 3.05, 3.4, 3.75],
        ["SELECT"]
    ))

    results.append(test_case(
        "Double blink with noise",
        [2, 2.4],
        ["NEXT"],
        noise=8
    ))

    results.append(test_case(
        "Fast blink with noise",
        [2, 2.35, 2.7, 3.05, 3.4, 3.75],
        ["SELECT"],
        noise=8
    ))

    results.append(test_case(
        "No blinking - noise only",
        [],
        [],
        noise=8
    ))

    results.append(test_case(
        "Three blinks - ignore",
        [2, 2.35, 2.7],
        []
    ))

    results.append(test_case(
        "Four blinks - ignore",
        [2, 2.35, 2.7, 3.05],
        []
    ))

    passed = sum(results)
    total = len(results)

    print("\n==============================")
    print("FINAL RELIABILITY RESULTS")
    print("==============================")
    print(f"Passed: {passed}/{total}")
    print(f"Failed: {total - passed}/{total}")
    print(f"Test pass rate: {passed / total * 100:.1f}%")

    if passed == total:
        print("All synthetic test cases passed.")
    else:
        print("Some cases failed. Detector needs improvement.")


if __name__ == "__main__":
    main()
