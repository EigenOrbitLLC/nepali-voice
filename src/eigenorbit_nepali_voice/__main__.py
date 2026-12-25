"""nepali-voice "नमस्ते, तपाईंलाई कस्तो छ?" -o hello.wav --voice man"""
import argparse
import sys

from . import VOICES, NepaliVoice, __version__, normalize


def main(argv=None):
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(prog="nepali-voice", description="Speak Nepali text into a WAV file. Works offline.")
    p.add_argument("text", nargs="?", help="the text; leave it out to read it from standard input")
    p.add_argument("-f", "--file", help="read the text from this UTF-8 file")
    p.add_argument("-o", "--out", default="nepali.wav", help="WAV file to write (default: nepali.wav)")
    p.add_argument("--voice", choices=sorted(VOICES), default="woman")
    p.add_argument("--speed", type=float, default=1.0, help="0.7 to 1.3, the pitch stays the same (default: 1.0)")
    p.add_argument("--show-text", action="store_true", help="print how numbers, dates and English words will be spoken, and make no sound")
    p.add_argument("--version", action="version", version=__version__)
    a = p.parse_args(argv)
    if not 0.7 <= a.speed <= 1.3:
        p.error("--speed must be between 0.7 and 1.3")
    text = open(a.file, encoding="utf-8").read() if a.file else a.text if a.text is not None else sys.stdin.read()
    if not normalize(text):
        p.error("there is nothing to speak in this text")
    if a.show_text:
        print(normalize(text))
        return 0
    seconds = NepaliVoice().save(a.out, text, a.voice, a.speed)
    print(f"{a.out}: {seconds:.1f} seconds, {a.voice}'s voice")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
