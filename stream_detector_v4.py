
import numpy as np
from scipy.signal import find_peaks
from collections import deque


class StreamBlinkDetector:
    def __init__(self, fs=200):
        self.fs = fs
        self.samples = deque(maxlen=int(fs * 3))

        self.blink_times = []
        self.last_blink = -10.0
        self.last_peak_checked = -10.0

        self.gap = 0.7
        self.min_distance = 0.15
        self.confirm_delay = 0.15

        # Allow time for a peak to be confirmed
        # before finalizing a gesture.
        self.finalization_delay = (
            self.gap + self.confirm_delay + 0.05
        )

    def process_sample(self, value, current_time):
        self.samples.append(float(value))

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
                distance=max(
                    1, int(self.min_distance * self.fs)
                )
            )

            for peak in peaks:
                age = (len(data) - 1 - peak) / self.fs

                if age < self.confirm_delay:
                    continue

                peak_time = current_time - age

                if peak_time <= self.last_peak_checked + 1e-6:
                    continue

                self.last_peak_checked = peak_time

                if peak_time - self.last_blink >= self.min_distance:
                    self.last_blink = peak_time
                    self.blink_times.append(peak_time)

        # Finalize only after allowing sufficient
        # time for delayed blink registration.
        if self.blink_times:
            elapsed = current_time - self.blink_times[-1]

            if elapsed > self.finalization_delay:
                count = len(self.blink_times)

                duration = (
                    self.blink_times[-1]
                    - self.blink_times[0]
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


if __name__ == "__main__":
    print("CareLink V4 detector ready.")
