
import tkinter as tk
from patient_menu import PatientMenu
from carelink_main import detect_gestures
from simulator import t, signal, FS

# Patient menu
patient = PatientMenu()

# Window
root = tk.Tk()
root.title("CareLink - Blink Communication")
root.geometry("900x600")
root.configure(bg="#101827")

tk.Label(
    root,
    text="CARELINK",
    font=("Arial", 30, "bold"),
    fg="white",
    bg="#101827"
).pack(pady=25)

tk.Label(
    root,
    text="Blink-Controlled Patient Communication",
    font=("Arial", 16),
    fg="#94A3B8",
    bg="#101827"
).pack()

option_label = tk.Label(
    root,
    text=patient.current_option(),
    font=("Arial", 65, "bold"),
    fg="#38BDF8",
    bg="#101827"
)
option_label.pack(expand=True)

status_label = tk.Label(
    root,
    text="Ready for simulation",
    font=("Arial", 17),
    fg="white",
    bg="#101827"
)
status_label.pack(pady=15)

message_label = tk.Label(
    root,
    text="",
    font=("Arial", 22, "bold"),
    fg="#34D399",
    bg="#101827"
)
message_label.pack(pady=10)

running = False


def apply_gesture(gesture):
    if gesture == "NEXT":
        patient.handle_gesture("NEXT")
        option_label.config(text=patient.current_option())
        status_label.config(text="Double blink detected - NEXT")
        message_label.config(text="")

    elif gesture == "SELECT":
        selected = patient.handle_gesture("SELECT")
        option_label.config(text=patient.current_option())
        status_label.config(text="Fast blinking detected - SELECT")
        message_label.config(text=f"SELECTED: {selected}")


def run_simulation():
    global running

    if running:
        return

    running = True
    start_button.config(state="disabled")
    status_label.config(text="Simulation running...")
    message_label.config(text="")

    events = detect_gestures(signal, t, FS)

    # Schedule events according to their simulated times
    for event_time, gesture in events:
        delay_ms = int(event_time * 1000)
        root.after(
            delay_ms,
            lambda g=gesture: apply_gesture(g)
        )

    finish_ms = int(t[-1] * 1000) + 500
    root.after(finish_ms, finish_simulation)


def finish_simulation():
    global running
    running = False
    start_button.config(state="normal")
    status_label.config(text="Simulation complete")


def manual_next():
    apply_gesture("NEXT")


def manual_select():
    apply_gesture("SELECT")


controls = tk.Frame(root, bg="#101827")
controls.pack(pady=20)

start_button = tk.Button(
    controls,
    text="START BLINK SIMULATION",
    command=run_simulation,
    font=("Arial", 14, "bold"),
    bg="#2563EB",
    fg="white",
    padx=20,
    pady=15
)
start_button.pack(pady=10)

tk.Button(
    controls,
    text="NEXT (D)",
    command=manual_next,
    font=("Arial", 12),
    padx=20
).pack(side="left", padx=10)

tk.Button(
    controls,
    text="SELECT (F)",
    command=manual_select,
    font=("Arial", 12),
    padx=20
).pack(side="left", padx=10)

root.bind("<d>", lambda event: manual_next())
root.bind("<f>", lambda event: manual_select())
root.bind("<Escape>", lambda event: root.destroy())

tk.Label(
    root,
    text="D = NEXT | F = SELECT | ESC = Exit",
    font=("Arial", 12),
    fg="#94A3B8",
    bg="#101827"
).pack(pady=15)

root.mainloop()
