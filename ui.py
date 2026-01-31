import time
import tkinter as tk
from tkinter import ttk
from typing import Callable, List, Tuple

Segment = Tuple[float, float, str]

class MorseUI:
    """Tkinter UI for live Morse visualization and controls."""

    def __init__(
        self,
        root: tk.Tk,
        on_settings_changed: Callable[[dict], None],
        on_reset: Callable[[], None],
        on_toggle_run: Callable[[bool], None],
    ) -> None:
        self.root = root
        self.on_settings_changed = on_settings_changed
        self.on_reset = on_reset
        self.on_toggle_run = on_toggle_run
        self.root.title("Morse Visualizer")
        self._build_layout()
        self.segments: List[Segment] = []
        self.window_seconds = 8.0
        self.running = False

    def _build_layout(self) -> None:
        frm = ttk.Frame(self.root, padding=8)
        frm.grid(row=0, column=0, sticky="nsew")
        self.root.rowconfigure(0, weight=1)
        self.root.columnconfigure(0, weight=1)

        # Settings row
        settings = ttk.LabelFrame(frm, text="Settings")
        settings.grid(row=0, column=0, sticky="ew", padx=4, pady=4)
        settings.columnconfigure(12, weight=1)

        ttk.Label(settings, text="Key").grid(row=0, column=0, sticky="w")
        self.key_var = tk.StringVar(value="m")
        ttk.Entry(settings, width=8, textvariable=self.key_var).grid(row=0, column=1, padx=4)

        self.use_mouse = tk.BooleanVar(value=False)
        ttk.Checkbutton(settings, text="Use mouse", variable=self.use_mouse).grid(row=0, column=2, padx=4)
        ttk.Label(settings, text="Button").grid(row=0, column=3, sticky="w")
        self.mouse_button = tk.StringVar(value="left")
        ttk.OptionMenu(settings, self.mouse_button, "left", "left", "right", "middle").grid(row=0, column=4, padx=4)

        ttk.Label(settings, text="Freq (Hz)").grid(row=0, column=5, sticky="w")
        self.freq_var = tk.StringVar(value="700")
        ttk.Entry(settings, width=8, textvariable=self.freq_var).grid(row=0, column=6, padx=4)

        ttk.Label(settings, text="Threshold").grid(row=0, column=7, sticky="w")
        self.thresh_var = tk.StringVar(value="0.02")
        ttk.Entry(settings, width=8, textvariable=self.thresh_var).grid(row=0, column=8, padx=4)

        ttk.Label(settings, text="WPM").grid(row=0, column=9, sticky="w")
        self.wpm_var = tk.StringVar(value="8")
        ttk.Entry(settings, width=6, textvariable=self.wpm_var).grid(row=0, column=10, padx=4, sticky="w")

        ttk.Button(settings, text="Apply", command=self._apply).grid(row=0, column=11, padx=4)
        ttk.Button(settings, text="Reset", command=self.on_reset).grid(row=0, column=12, padx=4)

        self.run_var = tk.StringVar(value="Start")
        ttk.Button(settings, textvariable=self.run_var, command=self._toggle_run).grid(row=0, column=13, padx=4)

        # Canvas
        self.canvas = tk.Canvas(frm, height=160, bg="white")
        self.canvas.grid(row=1, column=0, sticky="nsew", pady=6)
        frm.rowconfigure(1, weight=1)

        # Decoded text
        decoded_frame = ttk.LabelFrame(frm, text="Decoded")
        decoded_frame.grid(row=2, column=0, sticky="ew")
        self.decoded_var = tk.StringVar(value="")
        ttk.Label(decoded_frame, textvariable=self.decoded_var, anchor="w").grid(row=0, column=0, sticky="w", padx=4, pady=4)

    def _apply(self) -> None:
        try:
            freq = float(self.freq_var.get())
            threshold = float(self.thresh_var.get())
            wpm = float(self.wpm_var.get())
        except ValueError:
            return
        self.on_settings_changed(
            {
                "key": self.key_var.get() or "space",
                "frequency": freq,
                "threshold": threshold,
                "wpm": wpm,
                "use_mouse": self.use_mouse.get(),
                "mouse_button": self.mouse_button.get(),
            }
        )

    def _toggle_run(self) -> None:
        self.running = not self.running
        self.run_var.set("Stop" if self.running else "Start")
        self.on_toggle_run(self.running)

    def set_running(self, running: bool) -> None:
        self.running = running
        self.run_var.set("Stop" if running else "Start")

    def add_segment(self, start: float, end: float, source: str) -> None:
        self.segments.append((start, end, source))

    def update_decoded(self, text: str) -> None:
        self.decoded_var.set(text)

    def render(self) -> None:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        self.segments = [s for s in self.segments if s[1] >= cutoff]
        self.canvas.delete("all")
        width = self.canvas.winfo_width() or 400
        height = self.canvas.winfo_height() or 160
        for start, end, source in self.segments:
            x0 = max(start, cutoff)
            x1 = end
            t0 = (x0 - cutoff) / self.window_seconds
            t1 = (x1 - cutoff) / self.window_seconds
            px0 = int(t0 * width)
            px1 = int(t1 * width)
            color = "#2b8a3e" if source == "keyboard" else "#1c7ed6"
            self.canvas.create_rectangle(px0, 20, px1, height - 20, fill=color, outline="")
        self.canvas.create_line(0, height - 1, width, height - 1, fill="#ccc")

    def tick(self) -> None:
        self.render()
        self.root.after(40, self.tick)
