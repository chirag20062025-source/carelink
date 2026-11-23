
import contextlib
import io
import random
from unittest.mock import patch

import patient_menu
import patient_menu_v2


def run_sequence(module, events):
    clock = [100.0]
    menu = module.PatientMenu()
    confirmed = []

    def fake_time():
        return clock[0]

    with patch.object(
        module.time, "monotonic", side_effect=fake_time
    ):
        with contextlib.redirect_stdout(io.StringIO()):
            for event_time, gesture in events:
                clock[0] = 100.0 + event_time
                result = menu.handle_gesture(gesture)

                if result is not None:
                    confirmed.append((event_time, result))

            clock[0] = 120.0
            menu.check_timeout()

    return confirmed


def create_trials(seed=20261123, count=5000):
    rng = random.Random(seed)
    trials = []

    for _ in range(count):
        # Simulated unintended SELECT followed by NEXT
        delay = rng.uniform(0.1, 5.0)
        trials.append((
            "accidental",
            [(0.0, "SELECT"), (delay, "NEXT")]
        ))

    for _ in range(count):
        # Simulated intentional confirmation
        delay = rng.uniform(1.0, 6.0)
        trials.append((
            "intentional",
            [(0.0, "SELECT"), (delay, "NEXT")]
        ))

    return trials


def evaluate(module, trials):
    false_confirmations = 0
    successful_confirmations = 0
    intentional_total = 0
    accidental_total = 0

    for category, events in trials:
        confirmed = run_sequence(module, events)

        if category == "accidental":
            accidental_total += 1
            if confirmed:
                false_confirmations += 1

        elif category == "intentional":
            intentional_total += 1
            if confirmed:
                successful_confirmations += 1

    return {
        "false": false_confirmations,
        "accidental_total": accidental_total,
        "success": successful_confirmations,
        "intentional_total": intentional_total,
    }


def main():
    trials = create_trials()

    original = evaluate(patient_menu, trials)
    experimental = evaluate(patient_menu_v2, trials)

    print("\nCARELINK PHASE 44 COMPARISON")
    print("=" * 55)

    for name, result in [
        ("Original", original),
        ("V2 Lockout", experimental),
    ]:
        false_rate = (
            result["false"]
            / result["accidental_total"]
            * 100
        )

        success_rate = (
            result["success"]
            / result["intentional_total"]
            * 100
        )

        print(f"\n{name}")
        print(
            f"False confirmation rate: {false_rate:.2f}%"
        )
        print(
            f"Intentional success rate: {success_rate:.2f}%"
        )

    print("\nIMPORTANT:")
    print(
        "These are hypothetical timing simulations, "
        "not real patient measurements."
    )


if __name__ == "__main__":
    main()
