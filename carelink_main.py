
import numpy as np
from scipy.signal import find_peaks

from simulator import t, signal, FS
from patient_menu import PatientMenu


def detect_gestures(signal, t, fs):
    # Smooth the signal without edge artifacts
    smoothed = np.convolve(
        np.pad(signal, (2, 2), mode="edge"),
        np.ones(5) / 5,
        mode="valid"
    )

    # Find individual blink peaks
    peaks, _ = find_peaks(
        -smoothed,
        prominence=30,
        distance=int(0.15 * fs)
    )

    blink_times = t[peaks]

    # Group closely spaced blinks
    groups = []

    for blink_time in blink_times:
        if not groups or blink_time - groups[-1][-1] > 0.7:
            groups.append([blink_time])
        else:
            groups[-1].append(blink_time)

    # Convert groups into gesture events
    events = []

    for group in groups:
        count = len(group)
        duration = group[-1] - group[0]

        if count >= 5 and duration >= 1.0:
            action = "SELECT"
        elif count == 2:
            action = "NEXT"
        else:
            continue

        events.append((group[0], action))

    return events


def main():
    menu = PatientMenu()

    print("\n===== CARELINK AUTOMATIC SIMULATION =====")
    print("Starting option:", menu.current_option())

    events = detect_gestures(signal, t, FS)

    for event_time, gesture in events:
        print(f"\n[{event_time:.2f}s] Detected: {gesture}")
        menu.handle_gesture(gesture)

    print("\nSimulation complete.")
    print("Final menu option:", menu.current_option())


if __name__ == "__main__":
    main()
