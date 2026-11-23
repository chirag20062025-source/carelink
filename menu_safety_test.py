
from patient_menu import PatientMenu


def check(condition, message):
    if not condition:
        raise AssertionError(message)
    print("PASS:", message)


def test_navigation():
    menu = PatientMenu()

    check(
        menu.current_option() == "HELP",
        "Initial option is HELP"
    )

    menu.handle_gesture("NEXT")

    check(
        menu.current_option() == "WATER",
        "NEXT navigates to WATER"
    )


def test_confirmation():
    menu = PatientMenu()

    menu.handle_gesture("NEXT")

    result = menu.handle_gesture("SELECT")

    check(
        result is None,
        "First SELECT does not notify caregiver"
    )

    check(
        menu.current_option() == "CONFIRM: WATER?",
        "Confirmation screen appears"
    )

    result = menu.handle_gesture("SELECT")

    check(
        result == "WATER",
        "Second SELECT confirms WATER"
    )

    check(
        menu.current_option() == "HELP",
        "Menu resets after confirmation"
    )


def test_cancellation():
    menu = PatientMenu()

    menu.handle_gesture("NEXT")
    menu.handle_gesture("SELECT")

    result = menu.handle_gesture("NEXT")

    check(
        result is None,
        "Cancellation does not send notification"
    )

    check(
        menu.pending_selection is None,
        "Pending request cleared"
    )

    check(
        menu.current_option() == "WATER",
        "Menu returns to WATER after cancellation"
    )


def test_no_accidental_notification():
    menu = PatientMenu()

    menu.handle_gesture("NEXT")
    menu.handle_gesture("NEXT")
    menu.handle_gesture("SELECT")

    check(
        menu.pending_selection == "FOOD",
        "FOOD requires confirmation"
    )

    check(
        menu.current_option() == "CONFIRM: FOOD?",
        "FOOD confirmation displayed"
    )


if __name__ == "__main__":
    print("\n===== CARELINK MENU SAFETY TEST =====\n")

    test_navigation()
    test_confirmation()
    test_cancellation()
    test_no_accidental_notification()

    print("\nAll menu safety tests passed.")
