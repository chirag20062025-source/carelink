
OPTIONS = [
    "HELP",
    "WATER",
    "FOOD",
    "PAIN",
    "TOILET",
    "TOO HOT / COLD",
    "TURN ME",
    "YES",
    "NO"
]


class PatientMenu:
    def __init__(self):
        self.index = 0
        self.pending_selection = None

    def current_option(self):
        if self.pending_selection is not None:
            return f"CONFIRM: {self.pending_selection}?"
        return OPTIONS[self.index]

    def handle_gesture(self, gesture):
        if gesture not in ("NEXT", "SELECT"):
            return None

        if self.pending_selection is not None:
            if gesture == "SELECT":
                print("Selection cancelled:",
                      self.pending_selection)
                self.pending_selection = None
                return None

            if gesture == "NEXT":
                selected = self.pending_selection
                self.pending_selection = None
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
            print("Awaiting confirmation:",
                  self.pending_selection)

        return None


if __name__ == "__main__":
    menu = PatientMenu()

    print("\n===== CARELINK MENU TEST =====")
    print("D = NEXT")
    print("F = SELECT")
    print("Q = Quit")

    while True:
        print("\nCurrent:", menu.current_option())

        command = input(
            "Enter gesture (D/F/Q): "
        ).strip().lower()

        if command == "d":
            menu.handle_gesture("NEXT")
        elif command == "f":
            menu.handle_gesture("SELECT")
        elif command == "q":
            print("CareLink closed.")
            break
        else:
            print("Invalid command.")
