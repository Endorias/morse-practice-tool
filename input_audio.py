import math
import queue
import threading
import time
from typing import Callable, Optional

import numpy as np

try:
    import sounddevice as sd  
except ImportError as exc:  
    raise ImportError("sounddevice package is required; install with 'pip install sounddevice'") from exc

EventCallback = Callable[[str, float], None]

class AudioToneListener:
    def __init__(self, samplerate: int, frequency: float, threshold: float, callback: EventCallback) -> None:
        self.samplerate = samplerate
        self.frequency = frequency
        self.threshold = threshold
        self.callback = callback
        self._stream: Optional[sd.InputStream] = None
        self._active = False
        self._event_queue: "queue.Queue[float]" = queue.Queue()
        self._worker: Optional[threading.Thread] = None

    def start(self) -> None:
        self.stop()
        self._active = True
        self._worker = threading.Thread(target=self._run, daemon=True)
        self._worker.start()

    def stop(self) -> None:
        self._active = False
        if self._stream is not None:
            self._stream.close()
            self._stream = None
        if self._worker is not None:
            self._worker.join(timeout=0.5)
            self._worker = None

    def update_settings(self, samplerate: int, frequency: float, threshold: float) -> None:
        self.samplerate = samplerate
        self.frequency = frequency
        self.threshold = threshold
        if self._active:
            self.start()

    def _run(self) -> None:
        blocksize = 1024
        self._stream = sd.InputStream(
            channels=1,
            callback=self._callback,
            samplerate=self.samplerate,
            blocksize=blocksize,
        )
        self._stream.start()
        tone_on = False
        while self._active:
            try:
                mag = self._event_queue.get(timeout=0.2)
            except queue.Empty:
                continue
            ts = time.monotonic()
            if mag >= self.threshold and not tone_on:
                tone_on = True
                self.callback('signal_on', ts)
            elif mag < self.threshold and tone_on:
                tone_on = False
                self.callback('signal_off', ts)

    def _callback(self, indata, frames, _time_info, _status) -> None:
        data = indata[:frames, 0]
        k = int(0.5 + (frames * self.frequency) / self.samplerate)
        w = (2.0 * math.pi / frames) * k
        cosine = math.cos(w)
        sine = math.sin(w)
        coeff = 2 * cosine
        q0 = q1 = q2 = 0.0
        for sample in data:
            q0 = coeff * q1 - q2 + sample
            q2, q1 = q1, q0
        real = (q1 - q2 * cosine)
        imag = (q2 * sine)
        magnitude = math.sqrt(real * real + imag * imag) / frames
        self._event_queue.put(magnitude)
