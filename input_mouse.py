import threading
import time
from typing import Callable, Optional

try:
    import mouse  
except ImportError as exc:  
    raise ImportError("mouse package is required; install with 'pip install mouse'") from exc

EventCallback = Callable[[str, float], None]

class MouseListener:

    def __init__(self, button: str, callback: EventCallback) -> None:
        self.button = button
        self.callback = callback
        self._press_time: Optional[float] = None
        self._handlers = []
        self._lock = threading.Lock()

    def start(self) -> None:
        self.stop()
        self._handlers.append(mouse.on_button(lambda e=None, *a: self._on_event(e, *a), buttons=(self.button,), types=("down", "up")))

    def stop(self) -> None:
        for h in self._handlers:
            try:
                mouse.unhook(h)
            except KeyError:
                pass
        self._handlers.clear()
        self._press_time = None

    def update_button(self, button: str) -> None:
        with self._lock:
            self.button = button
        self.start()

    def _on_event(self, event=None, *args) -> None:
        if event is None and args:
            event = args[0]
        if event is None:
            return
        with self._lock:
            if event.event_type == "down":
                if self._press_time is None:
                    self._press_time = time.monotonic()
                    self.callback("signal_on", self._press_time)
            elif event.event_type == "up":
                if self._press_time is None:
                    return
                ts = time.monotonic()
                self.callback("signal_off", ts)
                self._press_time = None
