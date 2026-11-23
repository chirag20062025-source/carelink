
import time

OPTIONS = [
    "HELP",
    "WATER",
    "FOOD",
    "PAIN",
    "TOILET",
    "TOO HOT / COLD",
    "TURN ME",
    "YES",
    "NO",
]

CONFIRM_TIMEOUT = 10.0
CONFIRM_LOCKOUT = 2.0


class PatientMenu:
    def __init__(self):
        self.index = 0
        self.pending_selection = None
        self.pending_since = None

    def current_option(self):
        if self.pending_selection is not None:
            return f"CONFIRM: {self.pending_selection}?"
        return OPTIONS[self.index]

    def check_timeout(self):
        if self.pending_selection is None:
            return False

        elapsed = time.monotonic() - self.pending_since

        if elapsed >= CONFIRM_TIMEOUT:
            print("Confirmation timed out:",
                  self.pending_selection)
            self.pending_selection = None
            self.pending_since = None
            return True

        return False

    def handle_gesture(self, gesture):
        if self.check_timeout():
            return None

        if gesture not in ("NEXT", "SELECT"):
            return None

        if self.pending_selection is not None:
            elapsed = time.monotonic() - self.pending_since

            if gesture == "SELECT":
                print("Selection cancelled:",
                      self.pending_selection)
                self.pending_selection = None
                self.pending_since = None
                return None

            if gesture == "NEXT":
                if elapsed < CONFIRM_LOCKOUT:
                    print(
                        "NEXT ignored: confirmation lockout"
                    )
                    return None

                selected = self.pending_selection
                self.pending_selection = None
                self.pending_since = None
                self.index = 0

                print("\nMESSAGE CONFIRMED:", selected)
                print(
                    "Caregiver notification (simulation):",
                    selected
                )
                print("Menu reset to:",
                      self.current_option())

                return selected

        if gesture == "NEXT":
            self.index = (self.index + 1) % len(OPTIONS)
            print("Showing:", self.current_option())

        elif gesture == "SELECT":
            self.pending_selection = self.current_option()
            self.pending_since = time.monotonic()
            print(
                "Awaiting confirmation:",
                self.pending_selection
            )

        return None
