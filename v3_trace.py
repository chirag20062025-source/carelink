
import numpy as np
import stress_test

from stream_detector_v3 import StreamBlinkDetector

TARGETS = {122, 197, 332}
stress_test.rng = np.random.default_rng(42)


class TracedDetector(StreamBlinkDetector):
    def __init__(self, fs=200):
        super().__init__(fs)
        self.registered = []
        self.gestures = []

    def process_sample(self, value, current_time):
        previous = self.last_blink

        gesture = super().process_sample(
            value, current_time
        )

        if self.last_blink != previous:
            self.registered.append(
                round(self.last_blink, 3)
            )

        if gesture:
            self.gestures.append(
                (round(current_time, 3), gesture)
            )

        return gesture


print("\n===== CARELINK V3 INTERNAL TRACE =====")

for trial in range(1, max(TARGETS) + 1):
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

    # Generate every signal to preserve RNG sequence.
    t, signal = stress_test.generate_signal(
        blinks, noise, amplitude, width
    )

    if trial not in TARGETS:
        continue

    detector = TracedDetector(stress_test.FS)

    for current_time, value in zip(t, signal):
        detector.process_sample(value, current_time)

    print(f"\n===== TRIAL {trial} =====")
    print("Expected blink times:",
          [round(x, 3) for x in blinks])
    print("Registered blink times:", detector.registered)
    print("Gestures emitted:", detector.gestures)
    print("Last peak checked:",
          round(detector.last_peak_checked, 3))


print("\nTrace complete.")
