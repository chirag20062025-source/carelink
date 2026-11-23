
import numpy as np
from scipy.signal import find_peaks
from collections import deque


class StreamBlinkDetector:
    def __init__(self, fs=200):
        self.fs = fs
        self.samples = deque(maxlen=fs * 3)

        self.blink_times = []
        self.last_blink = -10.0
        self.last_peak_checked = -10.0

        self.gap = 0.7
        self.min_distance = 0.15
        self.confirm_delay = 0.15
        self.finalization_margin = 0.02

    def process_sample(self, value, current_time):
        self.samples.append(float(value))

        if len(self.samples) >= 15:
            data = np.array(self.samples)

            smoothed = np.convolve(
                np.pad(data, (2, 2), mode="edge"),
                np.ones(5) / 5,
                mode="valid"
            )

            # Detect local valleys with a lower
            # candidate prominence threshold.
            peaks, properties = find_peaks(
                -smoothed,
                prominence=12,
                distance=max(
                    1, int(self.min_distance * self.fs)
                )
            )

            # Estimate baseline using the upper
            # portion of the signal distribution.
            baseline = np.percentile(smoothed, 85)

            for peak in peaks:
                age = (len(data) - 1 - peak) / self.fs

                if age < self.confirm_delay:
                    continue

                peak_time = current_time - age

                if peak_time <= self.last_peak_checked + 1e-6:
                    continue

                local_depth = baseline - smoothed[peak]
                prominence = properties["prominences"][
                    np.where(peaks == peak)[0][0]
                ]

                # Candidate must be sufficiently deep,
                # even if its local prominence is low.
                if local_depth < 30:
                    continue

                if prominence < 12:
                    continue

                self.last_peak_checked = peak_time

                if peak_time - self.last_blink >= self.min_distance:
                    self.last_blink = peak_time
                    self.blink_times.append(peak_time)

        if self.blink_times:
            elapsed = current_time - self.blink_times[-1]

            if elapsed > self.gap + self.confirm_delay + 0.03:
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
    print("CareLink V6 detector ready.")
