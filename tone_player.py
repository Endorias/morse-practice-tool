import math
import threading
from typing import Optional

import numpy as np

try:
    import sounddevice as sd  
except ImportError as exc:  
    raise ImportError("sounddevice package is required; install with 'pip install sounddevice'") from exc

class TonePlayer:

    def __init__(self, frequency: float = 700.0, samplerate: int = 44100, volume: float = 0.2) -> None:
        self.frequency = frequency
        self.samplerate = samplerate
        self.volume = volume
        self._stream: Optional[sd.OutputStream] = None
        self._playing = False
        self._phase = 0.0
        self._lock = threading.Lock()

    def start(self) -> None:
        self.stop()
        self._stream = sd.OutputStream(
            samplerate=self.samplerate,
            channels=1,
            callback=self._callback,
            blocksize=0,
        )
        self._stream.start()

    def stop(self) -> None:
        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
            self._stream = None
        self._playing = False
        self._phase = 0.0

    def play(self) -> None:
        with self._lock:
            self._playing = True

    def stop_playback(self) -> None:
        with self._lock:
            self._playing = False

    def update(self, freq: float) -> None:
        self.frequency = freq

    def _callback(self, outdata, frames, _time_info, _status) -> None:
        with self._lock:
            playing = self._playing
            freq = self.frequency
        if not playing:
            outdata.fill(0.0)
            return
        # Generate continuous sine wave based on current phase
        phase_increment = freq / self.samplerate
        t = (self._phase + phase_increment * np.arange(frames)) % 1.0
        wave = self.volume * np.sin(2 * math.pi * t)
        outdata[:, 0] = wave
        self._phase = float(t[-1])
