import time
from typing import List, Optional

# Basic Morse code mapping
MORSE_MAP = {
    'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.', 'F': '..-.',
    'G': '--.', 'H': '....', 'I': '..', 'J': '.---', 'K': '-.-', 'L': '.-..',
    'M': '--', 'N': '-.', 'O': '---', 'P': '.--.', 'Q': '--.-', 'R': '.-.',
    'S': '...', 'T': '-', 'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-',
    'Y': '-.--', 'Z': '--..',
    '0': '-----', '1': '.----', '2': '..---', '3': '...--', '4': '....-',
    '5': '.....', '6': '-....', '7': '--...', '8': '---..', '9': '----.',
}

REVERSE_MAP = {v: k for k, v in MORSE_MAP.items()}

class MorseDecoder:
    """Converts timed key/tone segments into decoded text."""

    def __init__(self, wpm: float = 8.0) -> None:
        self.set_wpm(wpm)
        self.current_symbols: List[str] = []
        self.decoded: List[str] = []
        self.last_signal_off: Optional[float] = None
        self.pending_on: Optional[float] = None

    def set_wpm(self, wpm: float) -> None:
        self.unit = 1.2 / max(wpm, 1e-3)
        self.dot_cutoff = 1.2 * self.unit  
        self.letter_gap = 2.5 * self.unit
        self.word_gap = 6.0 * self.unit

    def start_signal(self, ts: float) -> None:
        self.pending_on = ts
        if self.last_signal_off is not None:
            gap = ts - self.last_signal_off
            if gap >= self.word_gap:
                self._flush_letter(add_space=True)
            elif gap >= self.letter_gap:
                self._flush_letter(add_space=False)

    def end_signal(self, ts: float) -> None:
        if self.pending_on is None:
            return
        duration = ts - self.pending_on
        self.pending_on = None
        symbol = '.' if duration <= self.dot_cutoff else '-'
        self.current_symbols.append(symbol)
        self.last_signal_off = ts

    def _flush_letter(self, add_space: bool) -> None:
        if self.current_symbols:
            code = ''.join(self.current_symbols)
            letter = REVERSE_MAP.get(code, '?')
            self.decoded.append(letter)
            self.current_symbols.clear()
        if add_space:
            if self.decoded and self.decoded[-1] != ' ':
                self.decoded.append(' ')

    def force_flush(self) -> None:
        now = time.monotonic()
        if self.last_signal_off is None:
            return
        gap = now - self.last_signal_off
        if gap >= self.letter_gap:
            self._flush_letter(add_space=gap >= self.word_gap)

    def get_text(self) -> str:
        return ''.join(self.decoded)

    def reset(self) -> None:
        self.current_symbols.clear()
        self.decoded.clear()
        self.last_signal_off = None
        self.pending_on = None
