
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
        self.finalization_margin = self.confirm_delay + 0.03

        self.weak_prominence = 20
        self.nearby_window = 0.20

        self.peak_records = []

        # V10: diagnostic information
        self.last_diagnostics = None
        self.diagnostic_history = []

    def process_sample(self, value, current_time):
        self.samples.append(float(value))

        if len(self.samples) >= 15:
            data = np.array(self.samples)

            smoothed = np.convolve(
                np.pad(data, (2, 2), mode="edge"),
                np.ones(5) / 5,
                mode="valid"
            )

            peaks, properties = find_peaks(
                -smoothed,
                prominence=12,
                distance=max(
                    1, int(self.min_distance * self.fs)
                )
            )

            baseline = np.percentile(smoothed, 85)

            for i, peak in enumerate(peaks):
                age = (len(data) - 1 - peak) / self.fs

                if age < self.confirm_delay:
                    continue

                peak_time = current_time - age

                if peak_time <= self.last_peak_checked + 1e-6:
                    continue

                prominence = float(
                    properties["prominences"][i]
                )
                depth = float(baseline - smoothed[peak])

                if depth < 30:
                    continue

                if prominence < 12:
                    continue

                self.last_peak_checked = peak_time

                if peak_time - self.last_blink >= self.min_distance:
                    self.last_blink = peak_time
                    self.blink_times.append(peak_time)

                    self.peak_records.append(
                        (peak_time, prominence, depth)
                    )

        if self.blink_times:
            elapsed = current_time - self.blink_times[-1]

            if elapsed > self.gap + self.finalization_margin:
                filtered = []

                for peak_time, prominence, depth in self.peak_records:
                    weak = prominence < self.weak_prominence

                    nearby_strong = any(
                        abs(other_time - peak_time)
                        <= self.nearby_window
                        and other_prominence >= self.weak_prominence
                        for other_time, other_prominence, _ in self.peak_records
                        if other_time != peak_time
                    )

                    if not (weak and nearby_strong):
                        filtered.append(
                            (peak_time, prominence, depth)
                        )

                count = len(filtered)

                duration = (
                    filtered[-1][0] - filtered[0][0]
                    if filtered else 0.0
                )

                if count >= 5 and duration >= 1.0:
                    gesture = "SELECT"
                elif count == 2:
                    gesture = "NEXT"
                else:
                    gesture = None

                prominences = [p for _, p, _ in filtered]
                depths = [d for _, _, d in filtered]

                self.last_diagnostics = {
                    "gesture": gesture,
                    "blink_count": count,
                    "duration": round(duration, 4),
                    "mean_prominence": (
                        float(np.mean(prominences))
                        if prominences else 0.0
                    ),
                    "min_prominence": (
                        float(min(prominences))
                        if prominences else 0.0
                    ),
                    "mean_depth": (
                        float(np.mean(depths))
                        if depths else 0.0
                    ),
                    "min_depth": (
                        float(min(depths))
                        if depths else 0.0
                    ),
                }

                self.diagnostic_history.append(
                    self.last_diagnostics.copy()
                )

                self.blink_times = []
                self.peak_records = []

                return gesture

        return None


if __name__ == "__main__":
    print("CareLink V10 diagnostic detector ready.")
