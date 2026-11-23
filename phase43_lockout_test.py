
import unittest
from unittest.mock import patch

from patient_menu_v2 import PatientMenu


class Phase43LockoutTests(unittest.TestCase):

    def setUp(self):
        self.clock = 100.0
        self.patcher = patch(
            "patient_menu_v2.time.monotonic",
            side_effect=lambda: self.clock
        )
        self.patcher.start()
        self.menu = PatientMenu()

    def tearDown(self):
        self.patcher.stop()

    def test_immediate_next_blocked(self):
        self.menu.handle_gesture("SELECT")
        self.clock += 0.5

        result = self.menu.handle_gesture("NEXT")

        self.assertIsNone(result)
        self.assertEqual(
            self.menu.pending_selection, "HELP"
        )

    def test_next_before_two_seconds_blocked(self):
        self.menu.handle_gesture("SELECT")
        self.clock += 1.99

        result = self.menu.handle_gesture("NEXT")

        self.assertIsNone(result)
        self.assertEqual(
            self.menu.pending_selection, "HELP"
        )

    def test_next_at_two_seconds_confirms(self):
        self.menu.handle_gesture("SELECT")
        self.clock += 2.0

        result = self.menu.handle_gesture("NEXT")

        self.assertEqual(result, "HELP")

    def test_next_after_two_seconds_confirms(self):
        self.menu.handle_gesture("SELECT")
        self.clock += 5.0

        result = self.menu.handle_gesture("NEXT")

        self.assertEqual(result, "HELP")

    def test_timeout_still_works(self):
        self.menu.handle_gesture("SELECT")
        self.clock += 10.0

        result = self.menu.handle_gesture("NEXT")

        self.assertIsNone(result)
        self.assertIsNone(
            self.menu.pending_selection
        )

    def test_select_still_cancels(self):
        self.menu.handle_gesture("SELECT")
        self.clock += 1.0

        result = self.menu.handle_gesture("SELECT")

        self.assertIsNone(result)
        self.assertIsNone(
            self.menu.pending_selection
        )

    def test_accidental_rapid_sequence(self):
        self.menu.handle_gesture("SELECT")
        self.clock += 0.3

        result = self.menu.handle_gesture("NEXT")

        self.assertIsNone(result)

        self.clock += 10.0
        self.assertTrue(self.menu.check_timeout())

        self.assertIsNone(
            self.menu.pending_selection
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
