"""Counts the wrong letters again from set_a.tsv: python evaluation/score.py   (standard library only)"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from letters import fold, wrong_letters

sys.stdout.reconfigure(encoding="utf-8")
VOICES = ["ours_f1", "ours_m1", "chitwan", "kala"]
NUMBERS = {"num", "date", "money"}

rows = list(csv.DictReader(open(Path(__file__).with_name("set_a.tsv"), encoding="utf-8", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE))
for name, part in (("without numbers", [r for r in rows if r["kind"] not in NUMBERS]), ("with numbers", [r for r in rows if r["kind"] in NUMBERS])):
    print(name, len(part), "sentences")
    for v in VOICES:
        wrong = sum(wrong_letters(fold(r["spoken"]), fold(r["heard_" + v])) for r in part)
        print(f"  {v:8} {100 * wrong / sum(len(fold(r['spoken'])) for r in part):5.1f}% of the letters wrong")
