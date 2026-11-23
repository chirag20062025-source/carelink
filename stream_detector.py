
import numpy as np
from scipy.signal import find_peaks

from simulator import t, signal, FS


class StreamBlinkDetector:
    def __init__(self, fs=200):
        self.fs = fs
        self.samples = []
        self.blink_times = []
        self.last_blink = -10.0
        self.last_emitted = -10.0

        self.gap = 0.7
        self.min_distance = 0.15
        self.confirm_delay = 0.12

    def process_sample(self, value, current_time):
        self.samples.append(float(value))

        # Keep a short rolling buffer
        max_samples = int(self.fs * 3)
        if len(self.samples) > max_samples:
            self.samples.pop(0)

        if len(self.samples) >= 15:
            data = np.array(self.samples)

            smoothed = np.convolve(
                np.pad(data, (2, 2), mode="edge"),
                np.ones(5) / 5,
                mode="valid"
            )

            peaks, _ = find_peaks(
                -smoothed,
                prominence=30,
                distance=int(self.min_distance * self.fs)
            )

            # Only accept confirmed peaks near the end
            for peak in peaks:
                age = (len(data) - 1 - peak) / self.fs

                if not (self.confirm_delay <= age <=
                        self.confirm_delay + 1 / self.fs):
                    continue

                blink_time = current_time - age

                if blink_time - self.last_blink >= self.min_distance:
                    self.last_blink = blink_time
                    self.blink_times.append(blink_time)
                    print(f"Blink detected at {blink_time:.2f}s")

        # Finalize only after the gesture has ended
        if (self.blink_times and
                current_time - self.blink_times[-1] > self.gap):

            count = len(self.blink_times)
            duration = (
                self.blink_times[-1] - self.blink_times[0]
            )

            if count >= 5 and duration >= 1.0:
                gesture = "SELECT"
            elif count == 2:
                gesture = "NEXT"
            else:
                gesture = None

            self.blink_times = []

            return gesture

        return None


def main():
    detector = StreamBlinkDetector(FS)

    print("\n===== CARELINK STREAMING TEST =====")

    events = []

    for current_time, value in zip(t, signal):
        gesture = detector.process_sample(value, current_time)

        if gesture:
            events.append((current_time, gesture))
            print(
                f"\n[{current_time:.2f}s] "
                f"GESTURE CONFIRMED: {gesture}\n"
            )

    print("\n===== FINAL RESULTS =====")

    for event_time, gesture in events:
        print(f"{event_time:.2f}s -> {gesture}")


if __name__ == "__main__":
    main()
