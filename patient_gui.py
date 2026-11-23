
import tkinter as tk

from patient_menu import PatientMenu
from stream_detector_v9 import StreamBlinkDetector
from simulator import t, signal, FS


class CareLinkApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CareLink - Live Blink Simulation")
        self.root.geometry("900x600")
        self.root.configure(bg="#101827")

        self.menu = PatientMenu()
        self.detector = StreamBlinkDetector(FS)

        self.sample_index = 0
        self.running = False
        self.job = None

        tk.Label(
            root,
            text="CARELINK",
            font=("Arial", 30, "bold"),
            fg="white",
            bg="#101827"
        ).pack(pady=25)

        tk.Label(
            root,
            text="Streaming Blink Communication",
            font=("Arial", 16),
            fg="#94A3B8",
            bg="#101827"
        ).pack()

        self.option_label = tk.Label(
            root,
            text=self.menu.current_option(),
            font=("Arial", 48, "bold"),
            fg="#38BDF8",
            bg="#101827",
            wraplength=800
        )
        self.option_label.pack(pady=35)

        self.status_label = tk.Label(
            root,
            text="Ready",
            font=("Arial", 16),
            fg="#FACC15",
            bg="#101827"
        )
        self.status_label.pack(pady=10)

        self.message_label = tk.Label(
            root,
            text="No request confirmed",
            font=("Arial", 17),
            fg="#22C55E",
            bg="#101827"
        )
        self.message_label.pack(pady=10)

        self.start_button = tk.Button(
            root,
            text="Start Simulation",
            font=("Arial", 14),
            command=self.start_simulation
        )
        self.start_button.pack(pady=10)

        self.reset_button = tk.Button(
            root,
            text="Reset",
            font=("Arial", 14),
            command=self.reset_test
        )
        self.reset_button.pack(pady=5)

        self.instructions_label = tk.Label(
            root,
            text="",
            font=("Arial", 13),
            fg="#94A3B8",
            bg="#101827"
        )
        self.instructions_label.pack(pady=15)

        self.root.bind("<KeyPress-d>", self.keyboard_next)
        self.root.bind("<KeyPress-f>", self.keyboard_select)
        self.root.bind("<Escape>", lambda event: self.root.destroy())

        self.update_instructions()

        # PHASE 42: Start automatic timeout monitoring
        self.timeout_job = self.root.after(
            100, self.check_confirmation_timeout
        )

    def update_instructions(self):
        if self.menu.pending_selection is not None:
            text = "CONFIRMATION: D = Confirm | F = Cancel"
        else:
            text = "MENU: D = Next | F = Select"

        self.instructions_label.config(text=text)

    def keyboard_next(self, event=None):
        if not self.running:
            self.apply_gesture("NEXT")

    def keyboard_select(self, event=None):
        if not self.running:
            self.apply_gesture("SELECT")

    def check_confirmation_timeout(self):
        if self.menu.check_timeout():
            self.option_label.config(
                text=self.menu.current_option()
            )
            self.status_label.config(
                text="Confirmation timed out"
            )
            self.message_label.config(
                text="Request cancelled automatically"
            )
            self.update_instructions()

        self.timeout_job = self.root.after(
            100, self.check_confirmation_timeout
        )

    def apply_gesture(self, gesture):
        was_pending = self.menu.pending_selection is not None

        # Detect expiry before handling the incoming gesture.
        if self.menu.check_timeout():
            was_pending = False
            self.status_label.config(
                text="Confirmation timed out"
            )
            self.message_label.config(
                text="Request cancelled automatically"
            )
            self.option_label.config(
                text=self.menu.current_option()
            )
            self.update_instructions()
            return

        selected = self.menu.handle_gesture(gesture)

        self.option_label.config(
            text=self.menu.current_option()
        )
        self.update_instructions()

        if selected is not None:
            self.status_label.config(
                text="Patient request confirmed"
            )
            self.message_label.config(
                text=f"CONFIRMED: {selected}"
            )

        elif was_pending and gesture == "SELECT":
            self.status_label.config(
                text="Selection cancelled"
            )
            self.message_label.config(
                text="Request cancelled"
            )

        elif self.menu.pending_selection is not None:
            self.status_label.config(
                text="D = Confirm | F = Cancel"
            )
            self.message_label.config(
                text="Awaiting confirmation"
            )

        elif gesture == "NEXT":
            self.status_label.config(
                text="NEXT detected"
            )

    def reset_test(self):
        self.running = False

        if self.job is not None:
            self.root.after_cancel(self.job)
            self.job = None

        self.menu = PatientMenu()
        self.detector = StreamBlinkDetector(FS)
        self.sample_index = 0

        self.option_label.config(
            text=self.menu.current_option()
        )
        self.status_label.config(text="Ready")
        self.message_label.config(
            text="No request confirmed"
        )
        self.start_button.config(state="normal")
        self.update_instructions()

    def start_simulation(self):
        if self.menu.pending_selection is not None:
            self.status_label.config(
                text="Confirm or cancel the pending request first"
            )
            return

        self.reset_test()
        self.running = True
        self.start_button.config(state="disabled")
        self.status_label.config(
            text="Streaming simulated blink signal"
        )
        self.process_next_sample()

    def process_next_sample(self):
        if not self.running:
            return

        for _ in range(10):
            if self.sample_index >= len(signal):
                self.finish_simulation()
                return

            current_time = float(t[self.sample_index])
            value = float(signal[self.sample_index])

            gesture = self.detector.process_sample(
                value, current_time
            )

            if gesture is not None:
                self.apply_gesture(gesture)

            self.sample_index += 1

        self.job = self.root.after(
            50, self.process_next_sample
        )

    def finish_simulation(self):
        self.running = False
        self.job = None
        self.start_button.config(state="normal")
        self.status_label.config(
            text="Simulation completed"
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = CareLinkApp(root)
    root.mainloop()
