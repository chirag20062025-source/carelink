
import numpy as np
import stress_test
from stream_detector_v9 import StreamBlinkDetector

SEEDS = [42, 123, 456, 789, 2027]
TRIALS_PER_SEED = 2000

print("\n===== CARELINK V9 INDEPENDENT VALIDATION =====")

total_passed = 0
total_failed = 0

for seed in SEEDS:
    stress_test.rng = np.random.default_rng(seed)

    passed = 0
    failed = 0
    failure_examples = []

    for trial in range(TRIALS_PER_SEED):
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

        t, signal = stress_test.generate_signal(
            blinks, noise, amplitude, width
        )

        detector = StreamBlinkDetector(stress_test.FS)

        detected = []

        for current_time, value in zip(t, signal):
            gesture = detector.process_sample(
                value, current_time
            )

            if gesture:
                detected.append(gesture)

        if detected == expected:
            passed += 1
        else:
            failed += 1

            if len(failure_examples) < 3:
                failure_examples.append(
                    (trial + 1, expected, detected)
                )

    total_passed += passed
    total_failed += failed

    print(
        f"Seed {seed}: "
        f"{passed}/{TRIALS_PER_SEED} passed, "
        f"{failed} failed"
    )

    for example in failure_examples:
        print("  Failure:", example)

print("\n===== OVERALL RESULTS =====")
print("Total trials:", total_passed + total_failed)
print("Passed:", total_passed)
print("Failed:", total_failed)

print(
    "Pass rate:",
    f"{100 * total_passed / (total_passed + total_failed):.3f}%"
)
