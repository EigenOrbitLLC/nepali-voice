"""All checks: python tests/run_all.py   (about 20 seconds, needs numpy and onnxruntime)"""
import csv
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

for stream in (sys.stdout, sys.stderr):
    stream.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
from eigenorbit_nepali_voice import RATE, NepaliVoice, normalize  # noqa: E402

bad = []


def check(name, ok, note=""):
    print("ok  " if ok else "FAIL", name, note)
    if not ok:
        bad.append(name)


# 1. text rules: 100 written sentences against the way a person says them
plain = lambda t: " ".join(t.replace("।", "").split())
rows = list(csv.DictReader(open(HERE / "sentences.tsv", encoding="utf-8", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE))
wrong = [r["id"] for r in rows if plain(normalize(r["text"])) not in [plain(x) for x in [r["gold"], *(r["alternatives"] or "").split("|")] if x]]
check("text rules", len(wrong) <= 2, f"{len(rows) - len(wrong)} of {len(rows)} as expected, others: {wrong}")
left = [r["id"] for r in rows if any(c.isascii() and c.isalnum() for c in normalize(r["text"]))]
check("no digit or Latin letter is ever left over", not left, left)
check("odd input does not crash", all(isinstance(normalize(x), str) for x in ("", " ", "😀", "a" * 5000, "१" * 400, "\u200d\u094d", "rock''n", "\u0130Rs 5", "9" * 5000 + "th", "#" + "9" * 5000, "9," * 5000 + "9 km")))
check("a misspelled month is still a month", normalize("5 Sepember") == normalize("5 September") and normalize("\u017fep 5") == normalize("Sep 5"))

# 2. the voices
voice = NepaliVoice()
for who in ("woman", "man"):
    x = voice.speak("नमस्ते, तपाईंलाई कस्तो छ?", who)
    check(f"{who}'s voice speaks", x.dtype == np.float32 and 1.0 < len(x) / RATE < 4.0 and 0.1 < np.abs(x).max() <= 1.0 and np.isfinite(x).all(), f"{len(x) / RATE:.2f} s")
a, b = voice.speak("एउटै वाक्य।"), voice.speak("एउटै वाक्य।")
check("the same words give the same sound", np.array_equal(a, b))
slow, fast = voice.speak("आज पानी पर्छ होला?", speed=0.8), voice.speak("आज पानी पर्छ होला?", speed=1.25)
check("speed changes the length", len(slow) > 1.3 * len(fast), f"{len(slow) / RATE:.2f} s and {len(fast) / RATE:.2f} s")
check("nothing to say gives no sound", len(voice.speak(" ")) == 0)
with tempfile.TemporaryDirectory() as folder:
    out = Path(folder) / "x.wav"
    seconds = voice.save(out, "धन्यवाद।")
    with wave.open(str(out)) as f:
        check("the WAV file is right", (f.getframerate(), f.getnchannels(), f.getsampwidth()) == (RATE, 1, 2) and abs(f.getnframes() / RATE - seconds) < 0.001)

# 3. the English word list
r = subprocess.run([sys.executable, "-X", "utf8", str(HERE / "check_english.py")], capture_output=True, text=True, encoding="utf-8")
check("English words", " 0 failed" in r.stdout, r.stdout.splitlines()[0] if r.stdout else r.stderr[-300:])

print(f"\n{len(bad)} failed" if bad else "\nall fine")
raise SystemExit(bool(bad))
