
from patient_menu import PatientMenu


def run_sequence(name, gestures, expected_notifications):
    menu = PatientMenu()
    notifications = []

    for gesture in gestures:
        result = menu.handle_gesture(gesture)

        if result is not None:
            notifications.append(result)

    passed = notifications == expected_notifications

    status = "PASS" if passed else "FAIL"

    print(f"{status}: {name}")
    print("  Expected:", expected_notifications)
    print("  Actual:  ", notifications)

    return passed


def main():
    print("\n===== CARELINK ADVANCED SAFETY TEST =====\n")

    scenarios = [
        (
            "Single accidental SELECT",
            ["SELECT"],
            []
        ),
        (
            "Repeated SELECT commands",
            ["SELECT", "SELECT"],
            []
        ),
        (
            "Cancelled WATER request",
            ["NEXT", "SELECT", "NEXT"],
            []
        ),
        (
            "Confirmed WATER request",
            ["NEXT", "SELECT", "SELECT"],
            ["WATER"]
        ),
        (
            "Navigation without selection",
            ["NEXT", "NEXT", "NEXT"],
            []
        ),
        (
            "Confirmed PAIN request",
            ["NEXT", "NEXT", "NEXT",
             "SELECT", "SELECT"],
            ["PAIN"]
        )
    ]

    passed = 0

    for name, gestures, expected in scenarios:
        if run_sequence(name, gestures, expected):
            passed += 1

    print("\n===== FINAL RESULTS =====")
    print("Scenarios:", len(scenarios))
    print("Passed:", passed)
    print("Failed:", len(scenarios) - passed)


if __name__ == "__main__":
    main()
