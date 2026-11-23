
import unittest
from unittest.mock import patch

from patient_menu import PatientMenu


class Phase41TimeoutTests(unittest.TestCase):

    def setUp(self):
        self.clock = 100.0

        self.patcher = patch(
            "patient_menu.time.monotonic",
            side_effect=lambda: self.clock
        )
        self.patcher.start()

        self.menu = PatientMenu()

    def tearDown(self):
        self.patcher.stop()

    def test_confirmation_within_timeout(self):
        self.menu.handle_gesture("SELECT")

        self.clock += 5

        result = self.menu.handle_gesture("NEXT")

        self.assertEqual(result, "HELP")

    def test_confirmation_after_timeout(self):
        self.menu.handle_gesture("SELECT")

        self.clock += 11

        result = self.menu.handle_gesture("NEXT")

        self.assertIsNone(result)
        self.assertIsNone(self.menu.pending_selection)

    def test_exact_timeout_boundary(self):
        self.menu.handle_gesture("SELECT")

        self.clock += 10

        result = self.menu.handle_gesture("NEXT")

        self.assertIsNone(result)
        self.assertIsNone(self.menu.pending_selection)

    def test_automatic_expiry_check(self):
        self.menu.handle_gesture("SELECT")

        self.clock += 12

        expired = self.menu.check_timeout()

        self.assertTrue(expired)
        self.assertIsNone(self.menu.pending_selection)

    def test_cancel_before_timeout(self):
        self.menu.handle_gesture("SELECT")

        self.clock += 3

        result = self.menu.handle_gesture("SELECT")

        self.assertIsNone(result)
        self.assertIsNone(self.menu.pending_selection)

    def test_timeout_then_new_selection(self):
        self.menu.handle_gesture("SELECT")

        self.clock += 11
        self.menu.check_timeout()

        self.menu.handle_gesture("NEXT")
        self.menu.handle_gesture("SELECT")

        self.assertEqual(
            self.menu.pending_selection,
            "WATER"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
