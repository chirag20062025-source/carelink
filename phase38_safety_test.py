
from patient_menu import PatientMenu


def run_test(name, gestures, expected):
    menu = PatientMenu()
    notifications = []

    for gesture in gestures:
        result = menu.handle_gesture(gesture)
        if result is not None:
            notifications.append(result)

    passed = notifications == expected

    print(f"{'PASS' if passed else 'FAIL'}: {name}")
    print("Expected:", expected)
    print("Actual:  ", notifications)
    print()

    return passed


def main():
    print("\n===== CARELINK PHASE 38 SAFETY TEST =====\n")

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
            "Three repeated SELECT commands",
            ["SELECT", "SELECT", "SELECT"],
            []
        ),
        (
            "Confirmed WATER request",
            ["NEXT", "SELECT", "NEXT"],
            ["WATER"]
        ),
        (
            "Cancelled WATER request",
            ["NEXT", "SELECT", "SELECT"],
            []
        ),
        (
            "Confirmed PAIN request",
            ["NEXT", "NEXT", "NEXT",
             "SELECT", "NEXT"],
            ["PAIN"]
        ),
        (
            "Navigation only",
            ["NEXT", "NEXT", "NEXT"],
            []
        )
    ]

    passed = 0

    for name, gestures, expected in scenarios:
        if run_test(name, gestures, expected):
            passed += 1

    print("===== FINAL RESULTS =====")
    print("Total:", len(scenarios))
    print("Passed:", passed)
    print("Failed:", len(scenarios) - passed)


if __name__ == "__main__":
    main()
