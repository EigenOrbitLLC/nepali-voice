"""Counts the big comparison again: python evaluation/compare.py   (standard library only, about a minute)

compare_sentences.tsv holds the 147 sentences, compare_heard.tsv what two recognisers wrote down from each voice.
Prints the wrong letters in %, a 95% range, and the gap to our woman's voice sentence by sentence."""
import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from letters import fold, wrong_letters

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).parent
OURS = "ours, woman"
DRAWS = 4000


def table(name):
    with open(HERE / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def percent(pairs):
    return 100 * sum(w for w, _ in pairs) / sum(n for _, n in pairs)


def middle95(values):
    values = sorted(values)
    return values[round(0.025 * DRAWS)], values[round(0.975 * DRAWS) - 1]


sentences = {r["id"]: r for r in table("compare_sentences.tsv")}
spoken = {i: fold(r["spoken"]) for i, r in sentences.items()}
counted = {}
for r in table("compare_heard.tsv"):
    pair = wrong_letters(spoken[r["id"]], fold(r["heard"])), len(spoken[r["id"]])
    counted.setdefault(r["recogniser"], {}).setdefault(r["voice"], {})[r["id"]] = pair

for title, ids in (
    ("both sets", sorted(spoken)),
    ("FLEURS", sorted(i for i in spoken if sentences[i]["set"] == "fleurs")),
    ("Common Voice", sorted(i for i in spoken if sentences[i]["set"] == "common_voice")),
):
    chance = random.Random(1)
    draws = [chance.choices(ids, k=len(ids)) for _ in range(DRAWS)]
    for recogniser, voices in counted.items():
        print(f"\n{title}, {len(ids)} sentences, heard by {recogniser}")
        base = [percent([voices[OURS][i] for i in d]) for d in draws]
        for voice in sorted(voices, key=lambda v: percent([voices[v][i] for i in ids])):
            drawn = [percent([voices[voice][i] for i in d]) for d in draws]
            low, high = middle95(drawn)
            gap_low, gap_high = middle95([a - b for a, b in zip(drawn, base)])
            line = f"  {voice:28} {percent([voices[voice][i] for i in ids]):5.1f}%  ({low:.1f} to {high:.1f})"
            print(line if voice == OURS else line + f"   gap to our woman {gap_low:+.1f} to {gap_high:+.1f}")
