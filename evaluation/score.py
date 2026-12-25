"""Counts the wrong letters again from set_a.tsv: python evaluation/score.py   (standard library only)"""
import csv
import re
import sys
import unicodedata
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

# spellings that sound the same in Nepali: the left one is written as the right one before counting
SAME = [
    ("क्ष", "छ्य"),
    ("ज्ञ", "ग्य"),
    ("श्र", "स्र"),
    ("ी", "ि"),
    ("ू", "ु"),
    ("ई", "इ"),
    ("ऊ", "उ"),
    ("श", "स"),
    ("ष", "स"),
    ("ण", "न"),
    ("व", "ब"),
    ("ँ", ""),
    ("ङ्", "न्"),
    ("ञ्", "न्"),
    ("ं", "न्"),
    ("म्ब", "न्ब"),
    ("म्प", "न्प"),
    ("म्भ", "न्भ"),
    ("ऋ", "रि"),
    ("ृ", "्रि"),
    ("य", "ए"),
    ("ः", ""),
    ("ये", "ए"),
    ("ऐ", "अइ"),
    ("औ", "अउ"),
    ("ै", "इ"),
    ("ौ", "उ"),
    ("ड़", "ड"),
    ("ढ़", "ढ"),
    ("़", ""),
]
VOICES = ["ours_f1", "ours_m1", "chitwan", "kala"]
NUMBERS = {"num", "date", "money"}


def fold(text):
    text = re.sub("[\u200c\u200d]", "", unicodedata.normalize("NFC", text))
    text = re.sub(r"[^\u0900-\u0963\u0970-\u097F0-9A-Za-z]", "", text).lower()
    for a, b in SAME:
        text = text.replace(a, b)
    return re.sub(r"(.)\1", r"\1", text)


def wrong_letters(a, b):
    """The fewest letters to change, add or take out to turn a into b."""
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        new = [i]
        for j, y in enumerate(b, 1):
            new.append(min(row[j] + 1, new[-1] + 1, row[j - 1] + (x != y)))
        row = new
    return row[-1]


rows = list(csv.DictReader(open(Path(__file__).with_name("set_a.tsv"), encoding="utf-8", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE))
for name, part in (("without numbers", [r for r in rows if r["kind"] not in NUMBERS]), ("with numbers", [r for r in rows if r["kind"] in NUMBERS])):
    print(name, len(part), "sentences")
    for v in VOICES:
        wrong = sum(wrong_letters(fold(r["spoken"]), fold(r["heard_" + v])) for r in part)
        print(f"  {v:8} {100 * wrong / sum(len(fold(r['spoken'])) for r in part):5.1f}% of the letters wrong")
