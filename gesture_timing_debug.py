
import numpy as np
import stress_test

from stream_detector_v3 import StreamBlinkDetector

TARGET = 197
stress_test.rng = np.random.default_rng(42)


class DebugDetector(StreamBlinkDetector):

    def __init__(self, fs=200):
        super().__init__(fs)
        self.previous_count = 0

    def process_sample(self, value, current_time):
        before = list(self.blink_times)
        previous_blink = self.last_blink

        gesture = super().process_sample(value, current_time)

        if self.last_blink != previous_blink:
            print(
                f"[{current_time:.3f}s] "
                f"Blink registered: {self.last_blink:.3f}s"
            )

        if gesture:
            print(
                f"[{current_time:.3f}s] "
                f"GESTURE EMITTED: {gesture}"
            )

        # Detect when a gesture sequence is cleared
        if before and not self.blink_times:
            print(
                f"[{current_time:.3f}s] "
                f"Gesture finalized"
            )
            print("Previous blink sequence:", before)

        return gesture


print("\n===== CARELINK GESTURE TIMING DEBUG =====")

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

    # Preserve the exact random sequence
    t, signal = stress_test.generate_signal(
        blinks, noise, amplitude, width
    )

    if trial != TARGET:
        continue

    print("\nTRIAL 197")
    print("Expected blinks:", blinks)
    print("Noise:", round(noise, 2))
    print("Amplitude:", round(amplitude, 2))
    print("Width:", round(width, 3))

    detector = DebugDetector(stress_test.FS)

    for current_time, value in zip(t, signal):
        detector.process_sample(value, current_time)

    print("\nFinal pending blinks:", detector.blink_times)

print("\nDebug complete.")
