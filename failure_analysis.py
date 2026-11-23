
import io
import contextlib
import numpy as np

from stream_detector import StreamBlinkDetector
from stress_test import (
    FS, DURATION, TRIALS, generate_signal
)

# Same random seed as the original stress test
import stress_test
stress_test.rng = np.random.default_rng(42)

failures = []
counts = {
    "false_command": 0,
    "missed_command": 0,
    "wrong_command": 0
}

print("\n===== CARELINK V1 FAILURE ANALYSIS =====")

for trial in range(35):
    test_type = trial % 5

    noise = stress_test.rng.uniform(1, 12)
    amplitude = stress_test.rng.uniform(45, 100)
    width = stress_test.rng.uniform(0.04, 0.09)

    if test_type == 0:
        blinks = [1.0, 3.0, 5.0]
        expected = []

    elif test_type == 1:
        gap = stress_test.rng.uniform(0.25, 0.55)
        blinks = [2.0, 2.0 + gap]
        expected = ["NEXT"]

    elif test_type == 2:
        gap = stress_test.rng.uniform(0.25, 0.45)
        blinks = [2.0 + i * gap for i in range(6)]
        expected = ["SELECT"]

    elif test_type == 3:
        blinks = []
        expected = []

    else:
        count = int(stress_test.rng.integers(3, 5))
        blinks = [2.0 + i * 0.35 for i in range(count)]
        expected = []

    t, signal = generate_signal(
        blinks, noise, amplitude, width
    )

    detector = StreamBlinkDetector(FS)
    detected = []
    blink_log = io.StringIO()

    with contextlib.redirect_stdout(blink_log):
        for time, value in zip(t, signal):
            gesture = detector.process_sample(value, time)
            if gesture:
                detected.append(gesture)

    if detected != expected:
        if not expected and detected:
            category = "false_command"
        elif expected and not detected:
            category = "missed_command"
        else:
            category = "wrong_command"

        counts[category] += 1

        failures.append({
            "trial": trial + 1,
            "category": category,
            "expected": expected,
            "detected": detected,
            "intended_blinks": len(blinks),
            "noise": round(noise, 2),
            "amplitude": round(amplitude, 2),
            "width": round(width, 3),
            "blink_log": blink_log.getvalue().strip()
        })

print("\n===== FAILURE SUMMARY =====")
print("Total trials:", 35)
print("Total failures:", len(failures))
print("False commands:", counts["false_command"])
print("Missed commands:", counts["missed_command"])
print("Wrong commands:", counts["wrong_command"])

print("\n===== FAILURE DETAILS =====")

for failure in failures:
    print(f"\nTrial {failure['trial']}")
    print("Category:", failure["category"])
    print("Expected:", failure["expected"])
    print("Detected:", failure["detected"])
    print("Intended blinks:", failure["intended_blinks"])
    print("Noise:", failure["noise"])
    print("Amplitude:", failure["amplitude"])
    print("Width:", failure["width"])
    print("Detected blink log:")
    print(failure["blink_log"] or "No blinks detected")
