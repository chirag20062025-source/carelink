
import tkinter as tk
import unittest

from patient_gui import CareLinkApp


class Phase42GUITimeoutTests(unittest.TestCase):

    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.app = CareLinkApp(self.root)

    def tearDown(self):
        self.app.reset_test()

        if self.app.timeout_job is not None:
            self.root.after_cancel(self.app.timeout_job)

        self.root.destroy()

    def test_gui_timeout(self):
        # Navigate to WATER
        self.app.apply_gesture("NEXT")

        # Select WATER
        self.app.apply_gesture("SELECT")

        self.assertEqual(
            self.app.menu.pending_selection,
            "WATER"
        )

        # Simulate an expired confirmation
        self.app.menu.pending_since -= 11

        # Execute the GUI timeout handler
        self.app.check_confirmation_timeout()

        # Verify the pending request was cancelled
        self.assertIsNone(
            self.app.menu.pending_selection
        )

        self.assertEqual(
            self.app.option_label.cget("text"),
            "WATER"
        )

        self.assertEqual(
            self.app.status_label.cget("text"),
            "Confirmation timed out"
        )

        self.assertEqual(
            self.app.message_label.cget("text"),
            "Request cancelled automatically"
        )

        # NEXT must navigate, not confirm WATER
        self.app.apply_gesture("NEXT")

        self.assertEqual(
            self.app.menu.current_option(),
            "FOOD"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)

