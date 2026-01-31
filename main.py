import queue
import threading
import time
import tkinter as tk
from typing import Dict, Optional, Tuple

from input_audio import AudioToneListener
from input_keyboard import KeyboardListener
from input_mouse import MouseListener
from morse import MorseDecoder
from tone_player import TonePlayer
from ui import MorseUI

Event = Tuple[str, float, str]

def main() -> None:
    settings = {
        "key": "m",
        "frequency": 700.0,
        "threshold": 0.02,
        "wpm": 8.0,
        "samplerate": 44100,
        "use_mouse": False,
        "mouse_button": "left",
    }

    event_queue: "queue.Queue[Event]" = queue.Queue()
    decoder = MorseDecoder(settings["wpm"])
    tone = TonePlayer(frequency=settings["frequency"], samplerate=settings["samplerate"], volume=0.4)

    def emit_event(kind: str, ts: float, source: str) -> None:
        event_queue.put((kind, ts, source))

    kbd_listener = KeyboardListener(settings["key"], lambda kind, ts: emit_event(kind, ts, "keyboard"))
    mouse_listener = MouseListener(settings["mouse_button"], lambda kind, ts: emit_event(kind, ts, "mouse"))
    audio_listener = AudioToneListener(
        samplerate=settings["samplerate"],
        frequency=settings["frequency"],
        threshold=settings["threshold"],
        callback=lambda kind, ts: emit_event(kind, ts, "audio"),
    )

    root = tk.Tk()

    def apply_settings(new_values: Dict[str, float]) -> None:
        key = new_values.get("key", settings["key"])
        freq = float(new_values.get("frequency", settings["frequency"]))
        threshold = float(new_values.get("threshold", settings["threshold"]))
        wpm = float(new_values.get("wpm", settings["wpm"]))
        use_mouse = bool(new_values.get("use_mouse", settings["use_mouse"]))
        mouse_button = str(new_values.get("mouse_button", settings["mouse_button"]))
        settings.update(
            {
                "key": key,
                "frequency": freq,
                "threshold": threshold,
                "wpm": wpm,
                "use_mouse": use_mouse,
                "mouse_button": mouse_button,
            }
        )
        if running:
            audio_listener.update_settings(settings["samplerate"], freq, threshold)
            if use_mouse:
                kbd_listener.stop()
                mouse_listener.update_button(mouse_button)
                mouse_listener.start()
            else:
                mouse_listener.stop()
                kbd_listener.update_key(key)
        tone.update(freq=freq)
        decoder.set_wpm(wpm)

    def reset_all() -> None:
        decoder.reset()
        while not event_queue.empty():
            try:
                event_queue.get_nowait()
            except queue.Empty:
                break
        ui.update_decoded("")
        ui.segments.clear()

    running = False

    def toggle_run(active: bool) -> None:
        nonlocal running
        running = active
        if running:
            if settings["use_mouse"]:
                mouse_listener.update_button(settings["mouse_button"])
                mouse_listener.start()
            else:
                kbd_listener.start()
            audio_listener.start()
            tone.start()
        else:
            tone.stop_playback()
            tone.stop()
            kbd_listener.stop()
            mouse_listener.stop()
            audio_listener.stop()
            reset_all()
        ui.set_running(running)

    ui = MorseUI(root, apply_settings, reset_all, toggle_run)

    last_on: Optional[Tuple[float, str]] = None

    def drain_events() -> None:
        nonlocal last_on
        try:
            while True:
                kind, ts, source = event_queue.get_nowait()
                if kind == "signal_on":
                    last_on = (ts, source)
                    decoder.start_signal(ts)
                    if source in ("keyboard", "mouse"):
                        tone.play()
                elif kind == "signal_off":
                    decoder.end_signal(ts)
                    if source in ("keyboard", "mouse"):
                        tone.stop_playback()
                    if last_on:
                        start_ts, src = last_on
                        ui.add_segment(start_ts, ts, src)
                        last_on = None
        except queue.Empty:
            pass
        if running:
            decoder.force_flush()
            ui.update_decoded(decoder.get_text())
            ui.render()
        root.after(20, drain_events)

    ui.tick()
    toggle_run(True) 
    root.after(20, drain_events)
    root.mainloop()

if __name__ == "__main__":
    main()
