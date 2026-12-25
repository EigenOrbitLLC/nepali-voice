"""The voice itself: spoken Nepali text in, sound out. Needs only numpy and onnxruntime, and runs on an ordinary processor.

    from eigenorbit_nepali_voice import NepaliVoice
    voice = NepaliVoice()
    sound = voice.speak("नमस्ते, तपाईंलाई कस्तो छ?", voice="woman")   # float32, 24,000 samples a second, one channel
    voice.save("hello.wav", "नमस्ते।", voice="man")
"""
import json
import re
import threading
import unicodedata
import wave
from pathlib import Path

import numpy as np

from . import english  # noqa: F401  (plugs the English word list into textnorm)
from .textnorm import normalize, sentences

RATE = 24000
VOICES = {"woman": "f", "man": "m"}
CONSONANTS = "कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ"
VIRAMA = "\u094d"
PAUSE = {"।": 0.22, "?": 0.26, "!": 0.22, ",": 0.10}      # seconds of silence after a piece that ends in this sign
SPELLING = (("ॐ", "ओम्"), ("॥", "।"), ("ॅ", "्या"), ("ऑ", "अ"), ("ॉ", "ा"), ("ऽ", ""))


class NepaliVoice:
    """Loads three small ONNX networks: letters to rhythm and sound picture, a refining step, and sound picture to sound."""

    def __init__(self, folder=None, threads=2):
        import onnxruntime as ort
        folder = Path(folder) if folder else Path(__file__).parent / "model"
        opt = ort.SessionOptions()
        opt.intra_op_num_threads, opt.inter_op_num_threads, opt.log_severity_level = threads, 1, 3
        load = lambda name: ort.InferenceSession(str(folder / name), opt, providers=["CPUExecutionProvider"])
        self._letters, self._step, self._wave = load("letters.onnx"), load("step.onnx"), load("wave.onnx")
        self.info = json.loads((folder / "voice.json").read_text(encoding="utf-8"))
        self._id = {sign: i for i, sign in enumerate(self.info["symbols"])}
        self._window = np.hanning(self.info["nfft"] + 1)[:-1].astype(np.float32)
        self._lock = threading.Lock()

    # ---------------------------------------------------------------- use these
    def speak(self, text, voice="woman", speed=1.0, seed=0, spoken=False):
        """Any Nepali text -> all of its sound as one float32 array. speed 0.7 to 1.3 keeps the pitch. spoken=True skips the text rules."""
        parts = list(self.stream(text, voice, speed, seed, spoken))
        return np.concatenate(parts) if parts else np.zeros(0, np.float32)

    def stream(self, text, voice="woman", speed=1.0, seed=0, spoken=False):
        """The same, handed out piece by piece, so that the first words can play while the rest is still being made."""
        if voice not in VOICES:
            raise ValueError(f"voice must be one of {sorted(VOICES)}, not {voice!r}")
        pieces = sentences(text if spoken else normalize(text), 120)
        for n, piece in enumerate(pieces):
            with self._lock:
                sound = self._say(piece, voice, seed + n, speed)
            yield sound
            if n < len(pieces) - 1:
                yield np.zeros(int(RATE * PAUSE.get(piece.rstrip()[-1:], 0.08)), np.float32)

    def save(self, path, text, voice="woman", speed=1.0, seed=0):
        """Speak into a 16-bit WAV file. Returns its length in seconds."""
        sound = self.speak(text, voice, speed, seed)
        with wave.open(str(path), "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(RATE)
            f.writeframes((np.clip(sound, -1, 1) * 32767).astype("<i2").tobytes())
        return len(sound) / RATE

    # ---------------------------------------------------------------- inside
    def _signs(self, text):
        """Letters -> numbers. A consonant with a virama is one sign of its own."""
        text = unicodedata.normalize("NFC", unicodedata.normalize("NFD", text).replace("\u093c", ""))
        text = re.sub("[\u200c\u200d\u093c]", "", text)
        for old, new in SPELLING:
            text = text.replace(old, new)
        text = re.sub(r"\s+", " ", text).strip()
        ids, i = self._id, 0
        out = [ids[" "]]
        while i < len(text):
            c = text[i]
            if c in CONSONANTS and text[i + 1:i + 2] == VIRAMA:
                out.append(ids[c + VIRAMA])
                i += 2
                continue
            if c in ids:
                out.append(ids[c])
            elif not c.isalnum() and out[-1] != ids[" "]:
                out.append(ids[" "])
            i += 1
        if out[-1] not in (ids["।"], ids["?"], ids["!"]):
            out.append(ids["।"])
        return out + [ids[" "]]

    def _say(self, piece, voice, seed, speed, steps=4, temperature=0.6, style="CONV"):
        ids = np.array([self._signs(piece)], np.int64)
        speaker = np.array([self.info["speakers"][VOICES[voice]]], np.int64)
        manner = np.array([self.info["styles"][style]], np.int64)
        hidden, mean, log_length, c = self._letters.run(None, dict(ids=ids, spk=speaker, sty=manner))
        length = np.maximum(1, np.round((np.exp(log_length[0]) - 1) / speed)).astype(np.int64)
        hidden, mean = np.repeat(hidden, length, 1), np.repeat(mean, length, 1)
        y = (np.random.default_rng(seed).standard_normal(mean.shape) * temperature).astype(np.float32)
        times = np.linspace(0, 1, steps + 1, dtype=np.float32)
        for a, b in zip(times[:-1], times[1:]):
            y = y + (b - a) * self._step.run(None, dict(y=y, t=np.array([a], np.float32), mu=mean, h=hidden, c=c))[0]
        mel = (y.transpose(0, 2, 1) * self.info["std"] + self.info["mean"]).astype(np.float32)
        return self._sound(*self._wave.run(None, dict(mel=mel)))

    def _sound(self, real, imag):
        """Spectrum -> sound: inverse Fourier transform, overlapping frames added up."""
        n, hop = self.info["nfft"], self.info["hop"]
        frames = np.fft.irfft(real[0] + 1j * imag[0], n, axis=1).astype(np.float32) * self._window
        total = n + hop * (len(frames) - 1)
        x, weight, square, k = np.zeros(total, np.float32), np.zeros(total, np.float32), self._window ** 2, n // hop
        for r in range(k):                                    # every k-th frame does not overlap: add them in k passes
            z = frames[r::k]
            x[r * hop:r * hop + z.size] += z.reshape(-1)
            weight[r * hop:r * hop + z.size] += np.tile(square, len(z))
        edge = (n - hop) // 2
        x = x[edge:-edge] / np.maximum(weight[edge:-edge], 1e-3)
        x[:240] *= np.linspace(0, 1, 240, dtype=np.float32)   # 10 ms fade in and out
        x[-240:] *= np.linspace(1, 0, 240, dtype=np.float32)
        return x
