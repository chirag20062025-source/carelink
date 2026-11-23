
import tkinter as tk
import unittest

from patient_gui import CareLinkApp


class CareLinkGUITests(unittest.TestCase):

    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.app = CareLinkApp(self.root)

    def tearDown(self):
        self.app.reset_test()
        self.root.destroy()

    def send(self, *gestures):
        for gesture in gestures:
            self.app.apply_gesture(gesture)

    def test_initial_state(self):
        self.assertEqual(
            self.app.menu.current_option(), "HELP"
        )
        self.assertIsNone(
            self.app.menu.pending_selection
        )

    def test_navigation(self):
        self.send("NEXT", "NEXT", "NEXT")
        self.assertEqual(
            self.app.menu.current_option(), "PAIN"
        )
        self.assertEqual(
            self.app.option_label.cget("text"), "PAIN"
        )

    def test_confirmation(self):
        self.send("NEXT", "SELECT")

        self.assertEqual(
            self.app.menu.pending_selection, "WATER"
        )
        self.assertEqual(
            self.app.option_label.cget("text"),
            "CONFIRM: WATER?"
        )

        self.send("NEXT")

        self.assertIsNone(
            self.app.menu.pending_selection
        )
        self.assertEqual(
            self.app.menu.current_option(), "HELP"
        )
        self.assertEqual(
            self.app.message_label.cget("text"),
            "CONFIRMED: WATER"
        )

    def test_cancellation(self):
        self.send("NEXT", "SELECT", "SELECT")

        self.assertIsNone(
            self.app.menu.pending_selection
        )
        self.assertEqual(
            self.app.menu.current_option(), "WATER"
        )
        self.assertEqual(
            self.app.message_label.cget("text"),
            "Request cancelled"
        )

    def test_repeated_select(self):
        self.send("SELECT", "SELECT")

        self.assertIsNone(
            self.app.menu.pending_selection
        )
        self.assertEqual(
            self.app.message_label.cget("text"),
            "Request cancelled"
        )

    def test_reset(self):
        self.send("NEXT", "SELECT")
        self.app.reset_test()

        self.assertEqual(
            self.app.menu.current_option(), "HELP"
        )
        self.assertIsNone(
            self.app.menu.pending_selection
        )

    def test_instructions(self):
        self.send("SELECT")

        self.assertIn(
            "Confirm",
            self.app.instructions_label.cget("text")
        )

        self.send("SELECT")

        self.assertIn(
            "MENU",
            self.app.instructions_label.cget("text")
        )

    def test_false_select_next_risk(self):
        # Documents a remaining unsafe sequence:
        # an unintended SELECT followed by NEXT
        # confirms HELP under the current rules.
        self.send("SELECT", "NEXT")

        self.assertEqual(
            self.app.message_label.cget("text"),
            "CONFIRMED: HELP"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
