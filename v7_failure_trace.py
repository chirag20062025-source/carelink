
import numpy as np
import stress_test
from stream_detector_v7 import StreamBlinkDetector

TARGETS = {1565, 1752}

# Reproduce the independent 2000-trial test
stress_test.rng = np.random.default_rng(20261121)


class TracedDetector(StreamBlinkDetector):
    def __init__(self, fs=200):
        super().__init__(fs)
        self.registered = []
        self.gestures = []
        self.finalized = []

    def process_sample(self, value, current_time):
        before = list(self.blink_times)
        previous_blink = self.last_blink

        gesture = super().process_sample(
            value, current_time
        )

        if self.last_blink != previous_blink:
            self.registered.append((
                round(float(current_time), 3),
                round(float(self.last_blink), 3)
            ))

        if before and not self.blink_times:
            self.finalized.append((
                round(float(current_time), 3),
                [round(float(x), 3) for x in before],
                gesture
            ))

        if gesture:
            self.gestures.append((
                round(float(current_time), 3),
                gesture
            ))

        return gesture


print("\n===== CARELINK V7 FAILURE TRACE =====")

for trial in range(1, max(TARGETS) + 1):
    test_type = (trial - 1) % 5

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

    # Generate every signal to preserve RNG state
    t, signal = stress_test.generate_signal(
        blinks, noise, amplitude, width
    )

    if trial not in TARGETS:
        continue

    detector = TracedDetector(stress_test.FS)

    for current_time, value in zip(t, signal):
        detector.process_sample(value, current_time)

    print(f"\n===== TRIAL {trial} =====")
    print("Expected gestures:", expected)
    print("Intended blink times:",
          [round(x, 3) for x in blinks])
    print("Noise:", round(noise, 2))
    print("Amplitude:", round(amplitude, 2))
    print("Width:", round(width, 3))

    print("\nRegistered blinks:")
    for registration_time, peak_time in detector.registered:
        print(
            f"  Registered at {registration_time:.3f}s"
            f" | Peak at {peak_time:.3f}s"
        )

    print("\nFinalized sequences:")
    for time, sequence, gesture in detector.finalized:
        print(
            f"  At {time:.3f}s"
            f" | Peaks: {sequence}"
            f" | Gesture: {gesture}"
        )

    print("\nEmitted gestures:", detector.gestures)

print("\nAnalysis complete.")
