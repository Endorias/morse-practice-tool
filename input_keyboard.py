import threading
import time
from typing import Callable, Optional

try:
    import keyboard  
except ImportError as exc:  
    raise ImportError("keyboard package is required; install with 'pip install keyboard'") from exc

EventCallback = Callable[[str, float], None]

class KeyboardListener:
    """Listens for a single configured key and emits signal on/off events."""

    def __init__(self, key: str, callback: EventCallback) -> None:
        self.key = key
        self.callback = callback
        self._press_time: Optional[float] = None
        self._lock = threading.Lock()
        self._handlers = []

    def start(self) -> None:
        self.stop()
        self._handlers.append(keyboard.on_press_key(self.key, self._on_press))
        self._handlers.append(keyboard.on_release_key(self.key, self._on_release))

    def stop(self) -> None:
        for h in self._handlers:
            try:
                keyboard.unhook(h)
            except KeyError:

                pass
        self._handlers.clear()
        self._press_time = None

    def update_key(self, key: str) -> None:
        with self._lock:
            self.key = key
        self.start()

    def _on_press(self, _event) -> None:
        with self._lock:
            if self._press_time is not None:
                return
            self._press_time = time.monotonic()
            self.callback('signal_on', self._press_time)

    def _on_release(self, _event) -> None:
        with self._lock:
            if self._press_time is None:
                return
            ts = time.monotonic()
            self.callback('signal_off', ts)
            self._press_time = None
