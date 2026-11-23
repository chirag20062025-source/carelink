
from collections import deque


class StreamBlinkDetector:
    def __init__(self, fs=200):
        self.fs = fs
        self.window = deque(maxlen=5)

        self.baseline = None
        self.in_blink = False
        self.blink_start = None
        self.last_blink = -10.0
        self.blink_times = []

        # Blink detection
        self.threshold = 30.0
        self.release_threshold = 15.0
        self.min_duration = 0.025
        self.max_duration = 0.40
        self.min_distance = 0.15

        # Gesture classification
        self.gesture_gap = 0.70
        self.select_count = 5

    def process_sample(self, value, current_time):
        self.window.append(float(value))

        if len(self.window) < 5:
            return None

        smoothed = sum(self.window) / len(self.window)

        if self.baseline is None:
            self.baseline = smoothed

        # Slowly follow the resting signal
        if not self.in_blink:
            self.baseline = (
                0.995 * self.baseline
                + 0.005 * smoothed
            )

        drop = self.baseline - smoothed

        # Start detecting a blink
        if not self.in_blink and drop >= self.threshold:
            self.in_blink = True
            self.blink_start = current_time

        # Finish detecting a blink
        elif self.in_blink and drop <= self.release_threshold:
            duration = current_time - self.blink_start

            if self.min_duration <= duration <= self.max_duration:
                if (
                    self.blink_start - self.last_blink
                    >= self.min_distance
                ):
                    self.blink_times.append(self.blink_start)
                    self.last_blink = self.blink_start

            self.in_blink = False
            self.blink_start = None

        # Wait for a quiet period before deciding
        if self.blink_times:
            elapsed = current_time - self.blink_times[-1]

            if elapsed > self.gesture_gap:
                count = len(self.blink_times)
                duration = (
                    self.blink_times[-1]
                    - self.blink_times[0]
                )

                if count >= self.select_count and duration >= 1.0:
                    gesture = "SELECT"
                elif count == 2:
                    gesture = "NEXT"
                else:
                    gesture = None

                self.blink_times = []
                return gesture

        return None


if __name__ == "__main__":
    print("CareLink V2 detector ready.")
