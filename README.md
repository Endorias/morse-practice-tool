# Morse Practice Tool

A small Tkinter app that listens for Morse keying from the keyboard (or mouse) and an audio tone, decodes it, and shows timing bars plus the decoded text in real time.

## Features
- Keyboard or mouse button keying with optional sidetone playback
- Live audio tone detection at a configurable frequency and threshold
- Adjustable WPM, frequency, and input source from the UI
- Rolling timeline of dits/dahs and live decoded text

## Requirements
- Python 3.9+
- System audio input/output (uses PortAudio via `sounddevice`)
- Windows may require running the terminal as Administrator for low-level keyboard/mouse hooks

Install Python packages:

```bash
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

## Basic usage
- Press **Start** to begin capturing.
- Key Morse with the configured keyboard key (default `m`) or enable **Use mouse** and pick a button.
- A sidetone plays while you hold the key/button; release to end the element.
- The audio listener also triggers on an external tone near the set frequency and above the threshold.
- Adjust **Freq**, **Threshold**, and **WPM** as needed, then click **Apply**.
- Click **Reset** to clear the decoded text and recent timeline.

