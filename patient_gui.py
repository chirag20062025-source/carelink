
import tkinter as tk

from patient_menu import PatientMenu
from stream_detector_v9 import StreamBlinkDetector
from simulator import t, signal, FS


class CareLinkApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CareLink - Patient Communication")
        self.root.geometry("900x650")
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
            text="Blink-Based Patient Communication",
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
        self.option_label.pack(expand=True)

        self.status_label = tk.Label(
            root,
            text="Ready to start",
            font=("Arial", 17),
            fg="white",
            bg="#101827"
        )
        self.status_label.pack(pady=15)

        self.message_label = tk.Label(
            root,
            text="",
            font=("Arial", 22, "bold"),
            fg="#34D399",
            bg="#101827"
        )
        self.message_label.pack(pady=10)

        self.start_button = tk.Button(
            root,
            text="START STREAMING SIMULATION",
            command=self.start_simulation,
            font=("Arial", 14, "bold"),
            bg="#2563EB",
            fg="white",
            padx=20,
            pady=12
        )
        self.start_button.pack(pady=12)

        self.reset_button = tk.Button(
            root,
            text="RESET TEST",
            command=self.reset_test,
            font=("Arial", 12),
            bg="#475569",
            fg="white",
            padx=15,
            pady=8
        )
        self.reset_button.pack(pady=5)

        self.instructions_label = tk.Label(
            root,
            text="D = NEXT | F = SELECT",
            font=("Arial", 12),
            fg="#FBBF24",
            bg="#101827"
        )
        self.instructions_label.pack(pady=10)

        tk.Label(
            root,
            text="Keyboard controls are for testing only"
                 " | ESC = Exit",
            font=("Arial", 11),
            fg="#94A3B8",
            bg="#101827"
        ).pack(pady=5)

        root.bind("<d>", self.keyboard_next)
        root.bind("<D>", self.keyboard_next)
        root.bind("<f>", self.keyboard_select)
        root.bind("<F>", self.keyboard_select)
        root.bind("<Escape>", lambda event: root.destroy())

        self.update_instructions()

    def update_instructions(self):
        if self.menu.pending_selection is not None:
            self.instructions_label.config(
                text="CONFIRMATION: D = Confirm | F = Cancel"
            )
        else:
            self.instructions_label.config(
                text="MENU: D = Next | F = Select"
            )

    def keyboard_next(self, event=None):
        if not self.running:
            self.apply_gesture("NEXT")

    def keyboard_select(self, event=None):
        if not self.running:
            self.apply_gesture("SELECT")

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
        self.status_label.config(text="Test reset")
        self.message_label.config(text="")
        self.start_button.config(state="normal")

        self.update_instructions()

    def start_simulation(self):
        if self.running:
            return

        if self.menu.pending_selection is not None:
            self.status_label.config(
                text="Confirm or cancel pending request first"
            )
            return

        self.detector = StreamBlinkDetector(FS)
        self.menu = PatientMenu()
        self.sample_index = 0
        self.running = True

        self.option_label.config(
            text=self.menu.current_option()
        )
        self.status_label.config(
            text="Streaming samples..."
        )
        self.message_label.config(text="")
        self.start_button.config(state="disabled")

        self.update_instructions()
        self.process_next_sample()

    def process_next_sample(self):
        if not self.running:
            return

        batch_size = 10

        for _ in range(batch_size):
            if self.sample_index >= len(signal):
                self.finish_simulation()
                return

            current_time = float(t[self.sample_index])
            value = float(signal[self.sample_index])

            gesture = self.detector.process_sample(
                value, current_time
            )

            if gesture:
                self.apply_gesture(gesture)

            self.sample_index += 1

        delay_ms = round(batch_size / FS * 1000)

        self.job = self.root.after(
            delay_ms, self.process_next_sample
        )

    def apply_gesture(self, gesture):
        was_pending = (
            self.menu.pending_selection is not None
        )

        selected = self.menu.handle_gesture(gesture)

        self.option_label.config(
            text=self.menu.current_option()
        )

        if selected is not None:
            self.status_label.config(
                text="Patient request confirmed"
            )
            self.message_label.config(
                text=f"CONFIRMED: {selected}",
                fg="#34D399"
            )

        elif was_pending and gesture == "SELECT":
            self.status_label.config(
                text="Selection cancelled"
            )
            self.message_label.config(
                text="Request cancelled",
                fg="#FBBF24"
            )

        elif self.menu.pending_selection is not None:
            self.status_label.config(
                text="D = Confirm | F = Cancel"
            )
            self.message_label.config(
                text="Awaiting confirmation",
                fg="#FBBF24"
            )

        elif gesture == "NEXT":
            self.status_label.config(
                text="NEXT detected"
            )
            self.message_label.config(text="")

        self.update_instructions()

    def finish_simulation(self):
        self.running = False
        self.job = None
        self.start_button.config(state="normal")

        if self.menu.pending_selection is not None:
            self.status_label.config(
                text="Simulation complete - confirmation pending"
            )
        else:
            self.status_label.config(
                text="Simulation complete"
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = CareLinkApp(root)
    root.mainloop()
