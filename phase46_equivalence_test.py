
import numpy as np
import stress_test

from stream_detector_v9 import StreamBlinkDetector as V9
from stream_detector_v10 import StreamBlinkDetector as V10


SEEDS = [42, 123, 456, 789, 2027]
TRIALS_PER_SEED = 2000


def run_detector(detector_class, t, signal):
    detector = detector_class(stress_test.FS)
    detected = []

    for current_time, value in zip(t, signal):
        gesture = detector.process_sample(
            float(value),
            float(current_time)
        )

        if gesture is not None:
            detected.append(
                (float(current_time), gesture)
            )

    return detected, detector


def main():
    print("\n===== CARELINK PHASE 46 =====")
    print("V9 vs V10 Independent Equivalence Testing")
    print("=" * 55)

    total_trials = 0
    equivalent = 0
    mismatches = 0

    v9_correct = 0
    v10_correct = 0

    diagnostic_records = 0
    mismatch_examples = []

    for seed in SEEDS:
        stress_test.rng = np.random.default_rng(seed)

        seed_equivalent = 0
        seed_mismatches = 0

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
                blinks = [
                    2.0 + i * gap for i in range(6)
                ]
                expected = ["SELECT"]

            elif test_type == 3:
                blinks = []
                expected = []

            else:
                count = int(
                    stress_test.rng.integers(3, 5)
                )
                blinks = [
                    2.0 + i * 0.35
                    for i in range(count)
                ]
                expected = []

            t, signal = stress_test.generate_signal(
                blinks, noise, amplitude, width
            )

            output_v9, detector_v9 = run_detector(
                V9, t, signal
            )

            output_v10, detector_v10 = run_detector(
                V10, t, signal
            )

            gestures_v9 = [
                gesture for _, gesture in output_v9
            ]
            gestures_v10 = [
                gesture for _, gesture in output_v10
            ]

            if gestures_v9 == expected:
                v9_correct += 1

            if gestures_v10 == expected:
                v10_correct += 1

            diagnostic_records += len(
                detector_v10.diagnostic_history
            )

            total_trials += 1

            if output_v9 == output_v10:
                equivalent += 1
                seed_equivalent += 1

            else:
                mismatches += 1
                seed_mismatches += 1

                if len(mismatch_examples) < 10:
                    mismatch_examples.append({
                        "seed": seed,
                        "trial": trial + 1,
                        "expected": expected,
                        "v9": output_v9,
                        "v10": output_v10,
                    })

        print(
            f"Seed {seed}: "
            f"{seed_equivalent}/{TRIALS_PER_SEED} "
            f"equivalent, "
            f"{seed_mismatches} mismatches"
        )

    print("\n===== OVERALL RESULTS =====")
    print("Total trials:", total_trials)
    print("Equivalent outputs:", equivalent)
    print("Mismatches:", mismatches)

    print(
        "Equivalence rate:",
        f"{100 * equivalent / total_trials:.3f}%"
    )

    print("\n===== CLASSIFICATION ACCURACY =====")
    print(
        "V9 correct:",
        f"{v9_correct}/{total_trials}"
    )
    print(
        "V10 correct:",
        f"{v10_correct}/{total_trials}"
    )

    print("\n===== DIAGNOSTICS =====")
    print(
        "V10 diagnostic records:",
        diagnostic_records
    )

    if mismatch_examples:
        print("\n===== MISMATCH EXAMPLES =====")
        for example in mismatch_examples:
            print(example)

    print("\n===== FINAL VERDICT =====")

    if mismatches == 0:
        print(
            "PASS: V9 and V10 produced identical "
            "gesture outputs and detection times "
            "on all tested synthetic signals."
        )
    else:
        print(
            "FAIL: V9 and V10 produced different "
            "outputs on some synthetic signals."
        )

    print(
        "\nNOTE: This is synthetic equivalence "
        "testing, not clinical validation."
    )


if __name__ == "__main__":
    main()
