import json
import os
import tkinter as tk
from tkinter import ttk, messagebox

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "pomodoro_config.json")

DEFAULT_SETTINGS = {
    "work_minutes": 25,
    "short_break_minutes": 5,
    "long_break_minutes": 15,
    "sessions_before_long_break": 4,
}


class PomodoroApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Pomodoro Timer")
        self.root.geometry("420x360")
        self.root.resizable(False, False)

        self.settings = self.load_settings()

        self.running = False
        self.on_break = False
        self.completed_work_sessions = 0
        self.total_seconds = self.settings["work_minutes"] * 60
        self.remaining_seconds = self.total_seconds
        self.after_id = None

        self.build_ui()
        self.refresh_ui()

    def load_settings(self):
        if not os.path.exists(CONFIG_PATH):
            return DEFAULT_SETTINGS.copy()
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            merged = DEFAULT_SETTINGS.copy()
            merged.update({k: int(v) for k, v in loaded.items() if k in DEFAULT_SETTINGS})
            return merged
        except (ValueError, TypeError, json.JSONDecodeError, OSError):
            return DEFAULT_SETTINGS.copy()

    def save_settings(self):
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(self.settings, f, indent=2)

    def build_ui(self):
        style = ttk.Style()
        style.configure("Title.TLabel", font=("Arial", 24, "bold"))
        style.configure("State.TLabel", font=("Arial", 11))

        self.title_label = ttk.Label(self.root, text="00:00", style="Title.TLabel")
        self.title_label.pack(pady=(24, 8))

        self.state_label = ttk.Label(self.root, text="Ready", style="State.TLabel")
        self.state_label.pack(pady=(0, 16))

        controls = ttk.Frame(self.root)
        controls.pack(pady=8)

        self.start_btn = ttk.Button(controls, text="Start", command=self.start_timer)
        self.start_btn.grid(row=0, column=0, padx=5)

        self.pause_btn = ttk.Button(controls, text="Pause", command=self.pause_timer)
        self.pause_btn.grid(row=0, column=1, padx=5)

        self.skip_btn = ttk.Button(controls, text="Skip", command=self.skip_phase)
        self.skip_btn.grid(row=0, column=2, padx=5)

        self.reset_btn = ttk.Button(controls, text="Reset", command=self.reset_timer)
        self.reset_btn.grid(row=0, column=3, padx=5)

        stats = ttk.Frame(self.root)
        stats.pack(pady=(18, 12))
        ttk.Label(stats, text="Completed focus sessions:").grid(row=0, column=0, sticky="w", padx=(0, 8))
        self.sessions_label = ttk.Label(stats, text="0")
        self.sessions_label.grid(row=0, column=1)

        settings_box = ttk.LabelFrame(self.root, text="Settings (minutes)")
        settings_box.pack(fill="x", padx=20, pady=(10, 0))

        self.work_var = tk.StringVar(value=str(self.settings["work_minutes"]))
        self.short_var = tk.StringVar(value=str(self.settings["short_break_minutes"]))
        self.long_var = tk.StringVar(value=str(self.settings["long_break_minutes"]))
        self.cycle_var = tk.StringVar(value=str(self.settings["sessions_before_long_break"]))

        self._add_setting_row(settings_box, "Work", self.work_var, 0)
        self._add_setting_row(settings_box, "Short break", self.short_var, 1)
        self._add_setting_row(settings_box, "Long break", self.long_var, 2)
        self._add_setting_row(settings_box, "Sessions before long", self.cycle_var, 3)

        ttk.Button(settings_box, text="Apply Settings", command=self.apply_settings).grid(
            row=4, column=0, columnspan=2, pady=(10, 8)
        )

    def _add_setting_row(self, parent, label, variable, row):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=8, pady=4)
        entry = ttk.Entry(parent, width=8, textvariable=variable)
        entry.grid(row=row, column=1, sticky="w", padx=8, pady=4)

    def format_time(self, seconds):
        minutes = seconds // 60
        sec = seconds % 60
        return f"{minutes:02d}:{sec:02d}"

    def refresh_ui(self):
        self.title_label.config(text=self.format_time(self.remaining_seconds))
        phase = "Break" if self.on_break else "Focus"
        state = "Running" if self.running else "Paused"
        self.state_label.config(text=f"{phase} · {state}")
        self.sessions_label.config(text=str(self.completed_work_sessions))

    def start_timer(self):
        if not self.running:
            self.running = True
            self.tick()
            self.refresh_ui()

    def pause_timer(self):
        self.running = False
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.refresh_ui()

    def reset_timer(self):
        self.pause_timer()
        self.on_break = False
        self.remaining_seconds = self.settings["work_minutes"] * 60
        self.total_seconds = self.remaining_seconds
        self.refresh_ui()

    def skip_phase(self):
        self.pause_timer()
        self.switch_phase()

    def apply_settings(self):
        try:
            updated = {
                "work_minutes": max(1, int(self.work_var.get())),
                "short_break_minutes": max(1, int(self.short_var.get())),
                "long_break_minutes": max(1, int(self.long_var.get())),
                "sessions_before_long_break": max(1, int(self.cycle_var.get())),
            }
        except ValueError:
            messagebox.showerror("Invalid input", "Please provide positive whole numbers.")
            return

        self.settings.update(updated)
        self.save_settings()
        self.reset_timer()

    def tick(self):
        if not self.running:
            return

        if self.remaining_seconds > 0:
            self.remaining_seconds -= 1
            self.refresh_ui()
            self.after_id = self.root.after(1000, self.tick)
            return

        self.running = False
        self.refresh_ui()
        self.root.bell()
        self.switch_phase(auto_start=True)

    def switch_phase(self, auto_start=False):
        if not self.on_break:
            self.completed_work_sessions += 1
            long_break_due = self.completed_work_sessions % self.settings["sessions_before_long_break"] == 0
            next_minutes = self.settings["long_break_minutes"] if long_break_due else self.settings["short_break_minutes"]
            self.on_break = True
        else:
            next_minutes = self.settings["work_minutes"]
            self.on_break = False

        self.remaining_seconds = next_minutes * 60
        self.total_seconds = self.remaining_seconds
        self.refresh_ui()
        if auto_start:
            self.start_timer()


def main():
    root = tk.Tk()
    PomodoroApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
