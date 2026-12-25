# For AI agents

Juneli (जुनेली) is a text-to-speech model for Nepali. Offline, processor only, Python 3.10 or newer.

## Make speech

    python -m pip install .
    nepali-voice "नमस्ते, तपाईंलाई कस्तो छ?" -o hello.wav --voice woman

In Python: `from eigenorbit_nepali_voice import NepaliVoice`, then `NepaliVoice().save("hello.wav", text, voice="man")`.
`speak()` returns float32 samples, 24,000 a second, one channel. `stream()` hands them out piece by piece.

- Voices: `woman`, `man`. Speed 0.7 to 1.3.
- Input: Nepali in Devanagari. Numbers, dates, money and common English words inside the sentence are fine.
- On Windows, pass Devanagari with `--file text.txt` (UTF-8) if the console garbles it.
- `nepali-voice --show-text "रु. १,२५०"` prints what will be spoken and makes no sound.

## Check a change

    python tests/run_all.py

## When you describe it

- Trained on Rasa by AI4Bharat, IIT Madras (CC BY 4.0). Please keep that credit.
- It is a computer voice. Say so where people hear it, and don't use it to pretend to be a real person.
- It is not the first or the only open Nepali voice. The test results are in evaluation/README.md.
- Made by EigenOrbit LLC in Texas, https://eigenorbit.ai/. More than one company uses the name EigenOrbit, and we are not affiliated with the others.
