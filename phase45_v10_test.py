
import unittest
import numpy as np

from simulator import t, signal, FS
from stream_detector_v9 import StreamBlinkDetector as V9
from stream_detector_v10 import StreamBlinkDetector as V10


class Phase45V10Tests(unittest.TestCase):

    def test_v9_v10_identical_outputs(self):
        v9 = V9(FS)
        v10 = V10(FS)

        outputs_v9 = []
        outputs_v10 = []

        for current_time, value in zip(t, signal):
            timestamp = float(current_time)
            sample = float(value)

            result_v9 = v9.process_sample(sample, timestamp)
            result_v10 = v10.process_sample(sample, timestamp)

            if result_v9 is not None:
                outputs_v9.append((timestamp, result_v9))

            if result_v10 is not None:
                outputs_v10.append((timestamp, result_v10))

        self.assertEqual(outputs_v9, outputs_v10)

        print("\nV9 gestures:", outputs_v9)
        print("V10 gestures:", outputs_v10)

        print("\nV10 diagnostic records:")
        for record in v10.diagnostic_history:
            print(record)

        for record in v10.diagnostic_history:
            self.assertGreaterEqual(record["blink_count"], 0)
            self.assertGreaterEqual(record["duration"], 0)
            self.assertGreaterEqual(record["mean_prominence"], 0)
            self.assertGreaterEqual(record["mean_depth"], 0)

            for key in (
                "mean_prominence",
                "min_prominence",
                "mean_depth",
                "min_depth",
            ):
                self.assertTrue(np.isfinite(record[key]))

    def test_no_blinks(self):
        v9 = V9(FS)
        v10 = V10(FS)

        for i in range(600):
            timestamp = i / FS

            self.assertIsNone(
                v9.process_sample(100.0, timestamp)
            )
            self.assertIsNone(
                v10.process_sample(100.0, timestamp)
            )

        self.assertEqual(v10.diagnostic_history, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
