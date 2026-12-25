"""English (and romanised Nepali) words inside a Nepali sentence -> the Devanagari a Nepali speaker would say.

    from eigenorbit_nepali_voice.lexicon.english_ne import say_english, replace_english, spell_letters
    replace_english("मेरो laptop को battery सकियो, WiFi password के हो?")
    -> 'मेरो ल्यापटपको ब्याट्री सकियो, वाइफाइ पासवर्ड् के हो?'

Standard library only, no network. Data files sit next to this file:
    english_ne.tsv        our own lexicon (word, devanagari, kind)                       needed
    english_ne_dict.tsv   a larger list, not part of this release                       optional
    english_ne_model.tsv  letter statistics that tell romanised Nepali from English      optional
The spelling is meant to be spoken: a virama (्) is written wherever a Nepali reader would otherwise add
a vowel, so "test" is टेस्ट्, not टेस्ट. Our own code (EigenOrbit LLC), Apache-2.0."""
from __future__ import annotations

import os
import re
import unicodedata
from functools import lru_cache

__all__ = ["say_english", "replace_english", "spell_letters", "warm_up"]
HERE = os.path.dirname(os.path.abspath(__file__))
VIRAMA, ZWJ = "\u094d", "\u200d"
DEVA = "\u0900-\u0963\u0970-\u097f"                      # Devanagari letters and signs, not danda or digits

# ------------------------------------------------------------------ sounds -> Devanagari
# One ASCII letter per sound. q = th in "thin", d = th in "this", W = wh, N = ng, E = the a of "cat",
# a = the inherent vowel, A = long a. Hindi/Nepali-only letters (t, B, S...) are used by the romanised part.
CONS = dict(zip("kKgGNcCjJTDtqdXnpfbBvmyrlwWsSh",
                "क ख ग घ ङ च छ ज झ ट ड त थ द ध न प फ ब भ भ म य र ल व ह्व स श ह".split()))
SIGN = {"a": "", "A": "ा", "i": "ि", "I": "ी", "u": "ु", "U": "ू", "e": "े", "o": "ो", "E": "्या", "Q": "ै", "O": "ौ"}
FULL = {"a": "अ", "A": "आ", "i": "इ", "I": "ई", "u": "उ", "U": "ऊ", "e": "ए", "o": "ओ", "E": "ए", "Q": "ऐ", "O": "औ"}


def _assemble(code: str, strict: bool = True) -> str:
    """"TesT" -> टेस्ट्. A cluster always gets its virama; strict adds the one at the end of the word too."""
    out = []
    for word in code.split():
        word = re.sub(r"([bcCdDfgGjJkKlmnNpqrsStTvwy])\1", r"\1", word)
        word = re.sub("(?<!o)i$", "I", re.sub("([ie])(?=[aA])|i(?=[eouE])", r"\g<0>y", word))
        s, last = "", ""
        for n, c in enumerate(word):
            nxt = word[n + 1:n + 2]
            if c in CONS:
                if last and last in CONS:
                    s += VIRAMA + (ZWJ if last == "r" and c == "y" and not s[:-1].endswith(VIRAMA) else "")
                s += CONS[c]
                if not nxt and strict and last in CONS and last:
                    s += VIRAMA
            elif c in SIGN:
                if last and last in CONS:
                    if c == "E" and last == "r" and not (n > 1 and word[n - 2] in CONS):
                        s += VIRAMA + ZWJ + "या"                         # र्‍याम, not र्याम
                    elif c == "E" and last == "y":
                        s += "ा"
                    else:
                        s += SIGN[c]
                else:
                    s += FULL[c]
            last = c
        out.append(s)
    return " ".join(out)


# ------------------------------------------------------------------ letters and numbers said in English
LETTER = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ",
                  "ए बी सी डी ई एफ जी एच आई जे के एल एम एन ओ पी क्यु आर एस टी यु भी डब्लु एक्स वाई जेड".split()))
LETTER["X"] = "एक्स" + VIRAMA
ONES = ("जिरो वान टु थ्री फोर फाइभ सिक्स् सेभेन एट नाइन टेन इलेभेन ट्वेल्भ् थर्टिन फोर्टिन फिफ्टिन सिक्स्टिन सेभेन्टिन "
        "एटिन नाइन्टिन").split()
TENS = "- - ट्वेन्टी थर्टी फोर्टी फिफ्टी सिक्स्टी सेभेन्टी एटी नाइन्टी".split()
ORDINALS = {1: "फर्स्ट्", 2: "सेकेन्ड्", 3: "थर्ड्", 5: "फिफ्थ्", 8: "एट्थ्", 9: "नाइन्थ्", 12: "ट्वेल्फ्थ्"}
# 0-99 in Nepali, from our own earlier normaliser (MIT); used only for a number glued to a unit, as in 10kg
NE = ("शून्य एक दुई तीन चार पाँच छ सात आठ नौ दश एघार बाह्र तेह्र चौध पन्ध्र सोह्र सत्र अठार उन्नाइस बीस एक्काइस बाइस तेइस चौबीस "
      "पच्चीस छब्बीस सत्ताइस अट्ठाइस उनन्तीस तीस एकतीस बत्तीस तेत्तीस चौँतीस पैँतीस छत्तीस सैँतीस अठतीस उनन्चालीस चालीस एकचालीस "
      "बयालीस त्रिचालीस चवालीस पैँतालीस छयालीस सतचालीस अठचालीस उनन्चास पचास एकाउन्न बाउन्न त्रिपन्न चवन्न पचपन्न छपन्न सन्ताउन्न "
      "अन्ठाउन्न उनन्साठी साठी एकसट्ठी बयसट्ठी त्रिसट्ठी चौँसट्ठी पैँसट्ठी छयसट्ठी सतसट्ठी अठसट्ठी उनन्सत्तरी सत्तरी एकहत्तर बहत्तर "
      "त्रिहत्तर चौहत्तर पचहत्तर छयहत्तर सतहत्तर अठहत्तर उनासी असी एकासी बयासी त्रियासी चौरासी पचासी छयासी सतासी अठासी उनान्नब्बे "
      "नब्बे एकान्नब्बे बयान्नब्बे त्रियान्नब्बे चौरान्नब्बे पन्चान्नब्बे छयान्नब्बे सन्तान्नब्बे अन्ठान्नब्बे उनान्सय").split()


def spell_letters(s: str) -> str:
    """Letter names, one word each: "ABC" -> ए बी सी. Anything that is not a Latin letter is skipped."""
    return " ".join(LETTER[c] for c in _fold(s).upper() if c in LETTER)


def _acronym(s: str) -> str:
    """Letter names run together, the way acronyms are written: ATM -> एटीएम, XP -> एक्स्पी."""
    return "".join(LETTER[c] for c in s.upper() if c in LETTER)


def _en_two(n: int) -> str:
    return ONES[n] if n < 20 else TENS[n // 10] + (" " + ONES[n % 10] if n % 10 else "")


def _en_number(d: str) -> str:
    """The way digits inside a name are read: 12 twelve, 320 three twenty, 1080 ten eighty, 007 one by one."""
    if "." in d:
        a, b = d.split(".", 1)
        return _en_number(a) + " पोइन्ट् " + (_en_number(b) if len(b) == 2 and b[0] != "0" else " ".join(ONES[int(c)] for c in b if c.isdigit()))
    n = int(d)
    if d[0] == "0" and len(d) > 1 or len(d) > 4:
        return " ".join(ONES[int(c)] for c in d)
    if n < 100:
        return _en_two(n)
    if n < 1000:
        h, r = divmod(n, 100)
        return ONES[h] + (" हन्ड्रेड" if not r else " " + (_en_two(r) if r > 9 else "जिरो " + ONES[r]))
    h, r = divmod(n, 100)
    if not h % 10 and r < 10:                               # 2000, 2007
        return ONES[h // 10] + " थाउजेन्ड्" + (" " + _en_two(r) if r else "")
    return _en_two(h) + " " + (_en_two(r) if r > 9 else ("जिरो " + ONES[r] if r else "हन्ड्रेड"))


def _ne_number(d: str) -> str:
    """Nepali cardinal for a number glued to a unit: 10 दश, 2.5 दुई दशमलव पाँच."""
    whole, _, frac = d.partition(".")
    n, parts = int(whole or 0), []
    for size, name in ((10 ** 7, "करोड"), (10 ** 5, "लाख"), (1000, "हजार"), (100, "सय")):
        q, n = divmod(n, size)
        if q:
            parts += [_ne_number(str(q)), name]
    if n or not parts:
        parts.append(NE[n])
    if frac:
        parts.append("दशमलव " + " ".join(NE[int(c)] for c in frac))
    return " ".join(parts)


# ------------------------------------------------------------------ lexicon
WORD: dict = {}         # lower case: English words, romanised Nepali
NAME: dict = {}         # lower case: people, places, brands
ACRO: dict = {}         # as written: USB, VoLTE
UNIT: dict = {}         # as written: kg, kWh
NEPALI: set = set()     # which WORD keys are romanised Nepali (no English endings are added to those)
_DICT = b""
_loaded = False


def _load() -> None:
    global _loaded, _DICT
    _loaded = True
    table = {"word": WORD, "roman_nepali": WORD, "name": NAME, "acronym": ACRO, "unit": UNIT}
    try:
        with open(os.path.join(HERE, "english_ne.tsv"), encoding="utf-8") as f:
            next(f)
            for line in f:
                key, dev, kind = line.rstrip("\n").split("\t")
                if kind in ("acronym", "unit"):
                    table[kind][key] = dev
                else:
                    table[kind].setdefault(key.lower(), dev)
                    if kind == "roman_nepali":
                        NEPALI.add(key.lower())
    except FileNotFoundError:
        pass
    try:
        with open(os.path.join(HERE, "english_ne_dict.tsv"), "rb") as f:
            _DICT = b"\n" + f.read().replace(b"\r\n", b"\n")
    except FileNotFoundError:
        _DICT = b""


def _dictionary(word: str) -> tuple:
    """(devanagari, wins) from the sorted file, by binary search in the raw bytes; ("", False) if absent.
    wins: the word only looks like a known word plus an ending ("carpet"), so this entry goes first."""
    lo, hi, key = 0, len(_DICT), word.encode("ascii", "ignore")
    while lo < hi:
        mid = (lo + hi) // 2
        a = _DICT.rfind(b"\n", lo, mid + 1)
        if a < 0:
            a = _DICT.rfind(b"\n", 0, mid + 1)
        b = _DICT.find(b"\n", a + 1)
        if b < 0:
            b = len(_DICT)
        line = _DICT[a + 1:b]
        k, _, rest = line.partition(b"\t")
        if k == key:
            dev = rest.decode("utf-8")
            return (dev[1:], True) if dev[:1] == "!" else (dev, False)
        if k < key:
            lo = b
            if lo >= len(_DICT) - 1:
                break
        else:
            hi = a
    return "", False


# ------------------------------------------------------------------ how a reader says a spelling
def _read(dev: str) -> list:
    """Units [letter, vowel, own vowel?, place in dev]. An inherent vowel is written "a", or "" where the reader drops it:
    at the end after a single consonant, and between vowel-consonant and consonant-vowel."""
    units, start = [], 0
    for n, ch in enumerate(dev + " "):
        if "क" <= ch <= "ह":
            units.append([ch, "a", True, n])
        elif ch == VIRAMA and len(units) > start:
            units[-1][1:3] = ["", False]
        elif "ा" <= ch <= "ौ" and len(units) > start:
            units[-1][1:3] = [ch, False]
        elif "अ" <= ch <= "औ":
            units.append(["", ch, False, n])
        elif ch == " ":
            last = len(units) - 1
            if last > start and units[last][2] and units[last - 1][1] and units[last][0] not in "यव":
                units[last][1] = ""
            for i in range(last - 1, start, -1):
                if units[i][2] and units[i - 1][1] and units[i + 1][0] and units[i + 1][1]:
                    units[i][1] = ""
            start = len(units)
    return units


def _heard(dev: str) -> str:
    return "".join(u[0] + u[1] for u in _read(dev))


def _firm(dev: str) -> str:
    """The same reading with every silent vowel inside the word marked: अनलक -> अन्लक."""
    for u in reversed(_read(dev)[:-1]):
        if u[2] and not u[1]:
            dev = dev[: u[3] + 1] + VIRAMA + dev[u[3] + 1:]
    return dev


# ------------------------------------------------------------------ endings of known words
# a spelling whose last sound is a vowel: a vowel sign, a vowel letter, or a bare consonant that keeps its own (ड्र "draw")
_VOWEL_END = re.compile("[अ-औा-ौ]$|(?:^|[ " + VIRAMA + "])[क-ह]$")
_SIBILANT = re.compile("[सजच]" + VIRAMA + "?$")


def _add_s(dev: str) -> str:
    if _VOWEL_END.search(dev):
        if dev.endswith("ी"):
            return dev[:-1] + "िज"
        return (dev[:-1] + "इ" if dev.endswith("ाई") else dev) + "ज"
    if _SIBILANT.search(dev):
        return dev.rstrip(VIRAMA) + "ेज"
    return dev.rstrip(VIRAMA) + VIRAMA + "स" + VIRAMA


def _add_vowel(dev: str, full: str, sign: str) -> str:
    """Attach an ending that starts with a vowel: टेस्ट् + इङ -> टेस्टिङ, प्ले + इङ -> प्लेइङ, बाई + अर -> बायर."""
    if dev.endswith("ी"):
        dev = dev[:-1] + "ि"
    if dev.endswith("ङ"):                                                   # hang, hanger: ह्याङ, ह्याङ्गर
        return dev + VIRAMA + "ग" + sign
    if dev.endswith("ाई"):
        dev = dev[:-1] + "इ"
    if dev.endswith("इ") and full == "इङ":                                  # buying बाइङ
        return dev + full[1:]
    if _VOWEL_END.search(dev):
        if full[0] in "अए" and dev.endswith("ाइ"):
            return dev[:-1] + "य" + sign
        if full[0] in "अए" and dev.endswith("ाउ"):
            return dev[:-1] + "व" + sign
        if full[0] in "अए" and dev[-1] in "िे":
            return dev + "य" + sign
        return dev + full
    return dev.rstrip(VIRAMA) + sign


def _add_ed(dev: str) -> str:
    if _VOWEL_END.search(dev):
        if dev.endswith("ी"):
            return dev[:-1] + "िड"
        return (dev[:-1] + "इ" if dev.endswith("ाई") else dev) + "ड"
    if re.search("[टड]" + VIRAMA + "?$", dev):
        return dev.rstrip(VIRAMA) + "ेड"
    return dev.rstrip(VIRAMA) + VIRAMA + "ड" + VIRAMA


def _add_ly(dev: str) -> str:
    if re.search("[अय]ल$|िकल$|.फुल$", dev):                                 # usual, usually: युजुअल, युजुअली
        return dev[:-1] + "ली"
    return dev + VIRAMA + "ली" if dev.endswith("ल") else _short_i(dev) + "ली"           # final, finally: फाइनल, फाइनल्ली


def _add_ly_le(dev: str) -> str:
    if not dev.endswith("ल"):
        return dev + "ली"
    return dev[:-1] + (VIRAMA if "क" <= dev[-2:-1] <= "ह" else "") + "ली"               # simple, simply: सिम्पल, सिम्प्ली


def _short_i(dev: str) -> str:
    return dev[:-1] + "ि" if dev.endswith("ी") else dev[:-1] + "इ" if dev.endswith("ाई") else dev


def _add_y(dev: str) -> str:
    return _add_vowel(dev, "ई", "ी")


def _plus(ending: str):
    return lambda dev: _short_i(dev) + ending


def _plus_vowel(full: str, sign: str):
    return lambda dev: _add_vowel(dev, full, sign)


ENDINGS_EN = (          # spelling, what it may have replaced ("2": a doubled consonant), what to do
    ("'s", ("",), _add_s), ("ies", ("y",), _add_s), ("es", ("e", ""), _add_s), ("s", ("",), _add_s),
    ("ied", ("y",), _add_ed), ("ed", ("2", "", "e"), _add_ed),
    ("ying", ("y", "ie"), _plus_vowel("इङ", "िङ")), ("ing", ("2", "", "e"), _plus_vowel("इङ", "िङ")),
    ("ier", ("y",), _plus_vowel("अर", "र")), ("iest", ("y",), _plus_vowel("एस्ट्", "ेस्ट्")),
    ("er", ("2", "", "e"), _plus_vowel("अर", "र")), ("or", ("", "e"), _plus_vowel("अर", "र")),
    ("est", ("2", "", "e"), _plus_vowel("एस्ट्", "ेस्ट्")),
    ("ically", ("ic",), _plus("ली")), ("ily", ("y",), _plus("ली")), ("ly", ("",), _add_ly), ("ly", ("le",), _add_ly_le),
    ("iness", ("y",), _plus("नेस")), ("ness", ("",), _plus("नेस")), ("less", ("",), _plus("लेस")), ("ful", ("",), _plus("फुल")),
    ("ment", ("",), _plus("मेन्ट्")), ("able", ("2", "", "e"), _plus_vowel("एबल", "ेबल")), ("ship", ("",), _plus("सिप")),
    ("hood", ("",), _plus("हुड")), ("like", ("",), _plus("लाइक")), ("wise", ("",), _plus("वाइज")),
    ("ish", ("2", "", "e"), _plus_vowel("इस", "िस")), ("y", ("2", "", "e"), _add_y),
)
_BY_LAST = {c: [x for x in ENDINGS_EN if x[0][-1] == c] for c in {x[0][-1] for x in ENDINGS_EN}}
PREFIXES_EN = (("un", "अन"), ("non", "नन"), ("re", "रि"), ("pre", "प्रि"), ("mis", "मिस"), ("dis", "डिस"), ("over", "ओभर"),
               ("under", "अन्डर"), ("super", "सुपर"), ("mini", "मिनि"), ("multi", "मल्टि"), ("micro", "माइक्रो"), ("mega", "मेगा"),
               ("inter", "इन्टर"), ("anti", "एन्टी"), ("auto", "अटो"), ("tele", "टेलि"), ("cyber", "साइबर"), ("semi", "सेमी"),
               ("ultra", "अल्ट्रा"), ("extra", "एक्स्ट्रा"), ("cross", "क्रस"), ("co", "को"), ("self", "सेल्फ्"), ("sub", "सब"))
# written short, said long: never the base of another word ("mar" is not in "market", "min" not in "mining")
SHORT = set("""jan feb mar apr jun jul aug sep sept oct nov dec mon tue tues wed thu thurs fri sat sun corp inc dept govt tel ext qty
amt st jr sr dr mr mrs ms prof etc vs ltd pvt approx min er com org net edu gov io np www cannot""".split())
# small words that are not halves of a compound
SMALL = SHORT | set("""the this that then than these those and are but her his hers their there for not per can may was were has had have with
all any ate age ant ion ton end into she they them our its ours you your from will would did does nor yet via ago aid ale ape ash
ask bee bin bit bye fee fig fin gas gem gum hen hid hit hum jam led leg lot low mad met mix mud nap nut odd old one ore owe own ran rat
raw red rid rip rob rub sad saw say see sew sin sip sit six sob sore tan tar ten tie tin tip two use vet vow wet who why win won yes
sing king ring wing bring string""".split()) - set("king ring wing string".split())


def _base(word: str, names: bool = False) -> str:
    """An English word of our own lexicon that may take an ending; in lower case."""
    if word in NEPALI or word in SHORT:
        return ""
    return WORD.get(word, "") or (NAME.get(word, "") if names else "")


def _join_words(a: str, b: str) -> str:
    """Two spoken words into one if a reader still says both right, else with a space (which is always safe)."""
    if "अ" <= b[0] <= "औ":                                                  # चेकआउट, but फायर एक्जिट
        return a + (" " if b[0] not in "अआ" or a[-1] in VIRAMA + "ाइउ" else "") + b
    want = _heard(a) + _heard(b)
    row = len(re.search("(?:[क-ह]" + VIRAMA + ")*[क-ह]?$", a)[0].replace(VIRAMA, "")) \
        + len(re.match("(?:[क-ह]" + VIRAMA + ")*[क-ह]", b)[0].replace(VIRAMA, ""))
    if row < 4:
        for left in (a, a + VIRAMA, _firm(a), _firm(a) + VIRAMA):
            for right in (b, _firm(b)):
                if VIRAMA * 2 not in left and _heard(left + right) == want:
                    return left + right
    return a + " " + b


# verbs that do not lose an e although a longer word with e exists (sing, singe)
NO_E = set("sing cast ring swing sting do go be see cloth".split())


def _ending(word: str, depth: int, deep: bool) -> str:
    """Known word plus an English ending. deep: the known word may itself be built from two parts."""
    for end, olds, act in _BY_LAST.get(word[-1:], ()):
        if not word.endswith(end):
            continue
        stem = word[: len(word) - len(end)]
        if len(stem) < (2 if end[:2] == "ie" else 3) and stem not in ("tv", "go", "do", "dj", "pc", "id"):
            continue
        if end == "s" and (stem[-1] in "sui" or stem[-1] == "a" and stem not in WORD):      # bus, crisis, Christmas
            continue
        if end == "es" and stem[-1] not in "sxzhocgvi" and stem + "e" not in WORD or end == "y" and (deep or len(stem) < 4 and stem[-1] in "aeiou"):
            continue
        if "2" in olds and stem + "e" in WORD and stem not in NO_E:                         # huger: huge; pasting: paste
            olds = ("e",)
        for old in olds:
            if old == "2":
                if len(stem) < 4 or stem[-1] != stem[-2] or stem in WORD:                   # running, but calling
                    continue
                base = stem[:-1]
            else:
                base = stem + old
            dev = (_build(base, depth + 1) if len(base) > 4 else "") if deep else _base(base, depth == 0 and end in ("s", "'s"))
            if dev:
                out = act(dev)
                keep = re.sub("[a" + "ा-ौअ-औ]+$", "", _heard(dev))
                return out if _heard(out).startswith(keep) else act(_firm(dev))
    return ""


@lru_cache(maxsize=4096)
def _build(word: str, depth: int = 0) -> str:
    """A word made of known pieces: teach + er, play + ground, un + happy; "" if it is not."""
    dev = _ending(word, depth, False)
    n = len(word)
    if dev or n < 6 or "olog" in word:
        return dev or (_ending(word, depth, True) if depth < 2 else "")
    best, size = "", 0
    for i in range(3, n - 2):
        a, b = word[:i], word[i:]
        if a not in WORD or b not in WORD:
            continue
        if n < 7 and i == 3 or min(i, n - i) <= size or a in SMALL or b in SMALL:
            continue
        left, right = _base(a), _base(b)
        if left and right:
            best, size = _join_words(left, right), min(i, n - i)
    if best:
        return best
    for pre, dev in PREFIXES_EN:
        rest = word[len(pre):]
        if word.startswith(pre) and len(rest) >= 4 and rest not in SMALL and _base(rest):
            return _join_words(dev, _base(rest))
    return _ending(word, depth, True) if depth < 2 else ""


# ------------------------------------------------------------------ letter-to-sound rules (our own)
# Columns: left context (starts at the margin, may be missing), letters, right context (may be missing), sounds.
# First match wins; "-" is silence.
V, C = "[aeiouy]", "[bcdfghjklmnpqrstvwxz]"               # in the table: V, C and S1, "still in the first syllable"
_RULES_TEXT = r"""
            pph                         f
            ea      dow                 e
c|h         o       ver                 a
^C+         y       o                   Ay
            iz      ation               Aij
            is      ation               Aij
VC*         a       (?:tors?$|tives?$|tory$|cy$|bilit) e
VC+         a       (?:li[zs]|lis|lys|lo|ni[zs]|nag) a
VC+         a       (?:nit|nic|lu|bul|lac) E
VC+         a       (?:mpl|pt|st|ff|gr|lf) A
^tr         a       ns                  A
^(?:gr|br|pl) a     n(?:$|[dtcs])       A
^(?:cl|gl|gr|p|br) a ss                 A
^           a       (?:l[mrsw]|lth|r[oi]) a
^           a       (?:pp[oea]|part|hea|bro|bou|fra|cro|chi) a
^           a       (?:l|rr|rV|s|t|ff)  e
S1          a       (?:tiv|sty|tent|pab) e
b           ank                         QNk
S1          arr     V                   Er
VC+         ally    $                   alI
^(?:c|b|h)|t all    [eio]               al
VC*[lgmdn]  ar      s?$                 ar
VC*         ard     s?$                 ArD
VC*         ar      s?$                 Ar
VC+         er      (?:al|at|an|en|ab|ing|ed|y$|ou|ie) ar
^int        er      V                   ar
            err     V                   er
VC+         e       n(?:$|s$|ed$|ers?$|ing$) a
            el      (?:$|s$|ed$|ing$)   al
^d          e       s[ctp]              i
^r          e       (?:[fptbcg][rl]|s[pt]|sc) i
^           e       (?:st|sp|sc|ss|cl|cr) i
^(?:r|d)    e       (?:gul|put|lica|cim|dica|fini|cora|mon|bit$|side|pre) e
^           e       (?:l[ie](?!ct)|d[iu]|pi|le[mpgv]) e
^           e       n[edct]             e
S1          e       qu                  i
^br         ea      k                   e
^gr         ea      t                   e
h           ea      d                   e
            ea      pon                 e
            ea      ns$                 i
^(?:l|r|b)  ea      d                   i
            ea      v(?:e|es|ing|ed)$   i
^(?:r|id)   ea      l                   iya
            ear     (?:ing|ance|er|y)   iyar
^k          ey                          i
g           eo      n                   a
            irr                         ir
S1          i       (?:[gbv]r[ae]|cl[eo]) Ai
            i       v(?:es|ed|al)$      Ai
VC*[cvn]    i       ted$                Ai
VC+         i       t(?:ed|ing|or|ors)$ i
            ie      n[ct]               iya
            ie      t(?:y|ies)$         Aye
^           i       sl                  Ai
^i          sl                          l
^pr         o       v(?:e|ed|es|ing|er)$ u
^pr         o                           o
^p          o       st                  o
VC*         o       (?:gr|sc|ch[iu]|pl|br|cr|th) o
l           o       th$                 a
b           o       dy                  a
c           o       m(?:e|es|er|ers|ing)$ a
^c          o       py                  a
VC+         o       [pmn](?:er|ers|ed|ing)$ a
VC+         o       (?:nal|nous|rous)   a
S1          o       [gpm]ic             a
l           o       gues?$              a
tt|[rw]t    o       ns?$                a
VC*(?:tr|ot|pt) o   ns?$                o
            ng      ly                  N
            ae      o                   i
^p          ae      d                   i
            ch      (?:iro|ondr|asm|ao|em) k
[bcdgkptv]  re      (?:$|s$|d$)         ar
            ia      t(?:ion|or|ing)s?$  iye
b           io                          Ayo
d           io      d                   Ayo
^(?:gl|l|m|x|g|c) y (?:co|ce|so|lo|ro|ra|to|pr|an) Ai
^           sch     (?:[mnlwu]|i[lnf])  s
^all        ow                          Au
^d          ow      n                   Au
^b          ow      l                   o
[hnldr]     ow      s$                  o
l|orr       ower                        or
sh          oe                          u
^tran       s       [aeiou]             j
[aeo]y|ie|ee|oe|ow|aw|ew s $            j
            sten    (?:er|ing|ed)       sen
            sch     ed                  sk
^(?:di|mi)  sch                         sc
            tury    $                   carI
            tu      (?:te|ne|de|tion|nat|la) cyu
^wi         th      .                   d
r           th      er                  d
o           th      ing                 d
^s          u       (?:pp|gg)           a
VC*[fmbp]   u       C(?:V)              yu
            d       u[ae]               j
            nch                         nc
            nc      tion                N
            nct     u                   Nc
^(?:i|e|no|co) nc   [aourl]             nk
r           g       ed$                 j
r           g       e[td]|ive           g
^(?:h|t|th) y       C                   Ai
            y       c?l[ei]             Ai
sk          y                           Ai
^C+         y       ing                 Ai
^C+         y       e                   Ay
n           ch      ro                  k
^           a       $                   e
            air     (?:$|C)             eyar
            air     V                   er
            ayer    $                   eyar
^           are     $                   Ar
            are     (?:$|s$|d$|ful|less) eyar
            aring   $                   eyariN
S1st        ary     $                   erI
            ary     $                   arI
            arry    $                   ErI
            arr     V                   er
S1w         ar      (?:$|C)             Ar
VC+         ar      (?:$|s$|ds?$)       ar
            ar      (?:$|C)             Ar
            area    $                   eriyA
            ari     [aou]               eriy
S1          ar      [aei]               Er
            ar      V                   Ar
S1w         alk     (?:$|C|s|ing|er)    Ak
            alk     (?:$|C|s|ing|er)    ak
            alm     (?:$|C|s)           Am
            alf     (?:$|C)             Af
            all     (?:$|C|s$|ing$|er$) al
            all     ow                  al
            all     V                   El
            al      [td]                al
VC*         al      (?:$|s$|ly$)        al
            augh    t                   a
            augh    .*                  Af
            au      nt                  A
            au                          a
            aw      [aei]               aw
            aw                          a
            ay      (?:ed|s)$           e
            ay      V                   ey
            ay                          e
            ain     $                   en
            ai                          e
            ae                          e
            aa                          A
            a       tion|sion|t?ci|ti[aeo] e
            a       (?:st|ng|bl|pl|cl|tl|dl|gl)es?$ e
S1          a       C(?:ed?|es|er|ers|ing|y|or|ors|our|al|els?|ous|en|ens|ely)$ e
            a       C(?:e|es|ed|ing|er|ers|ement|eful|eless|ely)$ e
            a       Ci[aou]             e
[wW]h?|qu   a       (?:ve|ke|de|le|st|x|ck|g) E
S1wh?       a                           A
qu          a                           A
            a       $                   A
^           a       (?:l|r|s|t|ff)      a
^           a       [bgwm][aeou]        a
^           a                           E
S1          a       n(?:ce|t|ts|ces)$   A
            a       n(?:ce|cy|t|ts|tly)$ e
S1          a       stle                A
S1          a       (?:ss|sk|sp|ft|th|ph|lf|nch|st)s?(?:$|er|ed|ing) A
VC+         a       (?:ss|sk|sp|ft|ph|st|m)(?:$|s$|er$) A
VC+         a       n$                  a
VC+         a       C(?:V)              A
            a       C?$                 E
S1          a                           E
VC+         a       n[dgkt]             E
            a       CC                  E
            a                           A
m           b       (?:$|s$|ed$|ing$)   -
            bb                          b
            b       t$                  -
            b                           b
            sch                         sk
            tch                         c
^psy        ch                          k
            ch      ol                  k
            ch      [rlnt]              k
S1          ch      (?:or|ao|em|ar[ai]|oi) k
^(?:ar|or)  ch      (?:i[tvd]|e[so]|ae) k
ar          ch      (?:y|ic|ies|al|ist)s?$ k
[et]e       ch      (?:$|n|i[cq])       k
            che     $                   s
^ma         ch      in                  s
            ch                          c
            ck                          k
            cc      [eiy]               ks
            cc                          k
            cqu                         kw
s           c       [eiy]               -
            c       [eiy]               s
            c                           k
            dg      [eiy]               j
            dd                          D
            dj                          j
            d                           D
S1          e       $                   i
            e       $                   -
            eau     $                   o
            eau                         yu
            ea      $                   iyA
cr          ea      t                   iye
th          ea      t                   iyA
            ear     $                   iyar
            ear     s$                  iyar
^h          ear     t                   Ar
            ear     (?:d|C)             ar
            ea      (?:d(?:$|s$|y|i)|th|lth|sure|vy|v[ei]|nt|ns|ps|lous|su) e
            ea                          i
            eer                         iyar
            ee                          i
            eigh    t$                  e
            eigh                        e
c           ei                          i
            eign                        en
            ei      n$                  i
            ei                          e
            eople                       ipal
            eo                          iyo
^           eu                          yu
            eur     $                   ar
[rlj]       eu                          u
            eu                          yu
[rlj]|ch    ew                          u
            ew                          yu
            ewa                         iwA
S1          ey      $                   e
            ey      (?:$|s$)            i
            ey                          e
            ere     $                   iyar
VC*         ery     $                   arI
S1          eri     [aou]               iriy
            eri     [aou]               eriy
S1          er      o$                  ir
            erie                        iri
            er      (?:$|C)             ar
            err     V                   er
            er                          er
S1          ed      $                   eD
[td]        ed      (?:$|ly$)           eD
            ed      (?:$|ly$)           D
[sxzcg]|sh|ch es    $                   ej
            es      $                   -s
            el      (?:$|s$|ed$|ing$)   el
            e       C(?:e|es|ed)$       i
VC*         e       (?:ment|less|ful|ness|ly|ty|some|way|work|land|board|time|line)s?$ -
^sp         e       ci                  e
S1          e       Ci[aou]             i
^t          ele                         eli
^           e       mp|mb               e
^           ex      [aeiouh]            ekj
^           exc     [ei]                eks
^           ex                          eks
^           e       n                   i
^           e       CV                  i
^(?:r|d|b|pr) e     CV                  i
            e       CC                  e
            e                           e
            ff                          f
            f                           f
^           gh                          g
            gh                          -
n           g       (?:$|s$|th)         -
            gge     st                  je
            gg                          g
^           gn                          n
            g       n$                  -
            gue     (?:$|s$|d$)         g
            graph                       grAf
n           gu      [aeiy]              gw
            gu      [aeiy]              g
^           ge      (?:t|ar|es|ck)      ge
^be         g       in                  g
^           gi      (?:rl|v|ft|gg|ll|lt|t) gi
i|ea|u      g       er(?:$|s$)          g
r           g       er(?:$|s$)          g
n           g       ers?$               g
            g       [eiy]               j
            g                           g
^           hon     [eo]                an
^           hour                        Awar
V           h       (?:$|C)             -
            h                           h
^           i       $                   Ai
            igh                         Ai
            ign     (?:$|s$|ed$|ing$|er$|ment$) Ain
            i       nd(?:$|s$|er$|ing$|ful$) Ai
            i       ld$                 Ai
S1          ie      $                   Ai
S1          ies     $                   Aij
            ies     $                   ij
[pf]l|f     ied     $                   AiD
            ied     $                   iD
            ie      $                   i
            iew                         yu
            ie      [flv]|ce|ge         i
            ie      nd                  e
^sc         ien                         Ain
            ie      n[ct]               iye
S1          ier     (?:$|s$)            Ayar
            ier     (?:$|s$)            iyar
S1          ie      t                   Aye
            ie                          iye
[st]        ion                         an
g           ion                         an
S1          io                          Ayo
            ious                        iyas
            io      [nr]                iya
            io                          iyo
S1          ia      (?:l|n|r|b|g|m)     Aya
            ia      $                   iyA
            ia      [ln]                iya
            iate                        iyeT
            ia                          iyA
            iu      [ms]                iya
            ire     (?:$|s$|d$)         Ayar
            ir      C                   ar
            ir      $                   ar
S1          i       r(?:us|al|on|ate)   Ai
            irr                         ir
^(?:r|l|g|sh|qu|dr) i ve(?:r|rs|n)$    i
S1          i       C(?:e|es|ed|er|ers|ing|ings|le|les)$ Ai
[pbt]l|br   i       C(?:e|es|ed|er|ers|ing)$ Ai
VC*[lfwb]   i       nes?$               Ai
VC*         i       ne(?:$|s$|d$|r$)    i
VC*[rvl]    i       ves?$               Ai
VC*         i       ve(?:$|s$|ly$|ness$) i
[aeo]d?v    i       ces?$               Ai
VC*         i       ces?$               i
o[srx]|[iu][nr] i te(?:$|s$|ly$)       i
            i       (?:[bdfklmprtz]|s)(?:e|es|ed|er|ers|ing)$ Ai
            i       que                 i
^           i       (?:d[elo]|tem|con|r[io]|s[ol]|v[oy]|vi) Ai
^b          i       C                   i
^tr         i       [pca][aoly]         Ai
^m          i       cro                 Ai
S1          i       C(?:al|ot|ent|us|or|a|o|ate|ary|nal)$ Ai
            i                           i
            j                           j
^           kn                          n
            kh                          K
            kk                          k
            k                           k
V(?:C*[bcdfgkptzv]|C*ss|C*st) le (?:$|s$|d$) al
            l       (?:k$|m$|d$)        l
            ll                          l
            l                           l
            mm                          m
            mn      $                   m
            m                           m
            ngth                        nq
            nge     (?:$|s$|d$)         nj
[ae]        nger    (?:$|s$)            njar
            nge     ls?$                nje
            ngi     n                   nji
            ngu     [aeio]              Ngw
            ng      (?:$|s$)            N
            ng      (?:le|er|V|r|l)     Ng
            ng                          Ng
            nk                          Nk
            nc      [hkaour]            Nk
            nct                         Nk
            nq                          N
            nx                          Nk
            nn                          n
            n                           n
^d          oe      s                   a
            oe                          o
bl|fl       oo      d                   a
            oo      d(?:$|s$)           u
            oor                         or
            oo                          u
            oar                         or
            oa                          o
            oi                          oi
            oy      V                   oy
            oy                          oi
            ough    t                   a
^thr        ough                        u
^(?:r|t|en|c) ough                      af
            ough                        o
            ould                        uD
^           our                         Awar
S1h         our                         Awar
fl          our                         Awar
S1j         our                         ar
VC*         our     $                   ar
            our                         or
^y          ou      ng                  a
^y          ou                          u
            ou      (?:ntr|pl|bl|sin|ch$|ch[ei]|nger) a
            oup                         up
r           ou      t                   u
            ou      l                   o
            ous     (?:$|ly$|ness$)     as
            ou                          Au
            ower                        Awar
^           ow      n                   o
            ow      (?:n$|ns$)          Au
[gkh]n|gr|^|[st]h|bl|fl ow n?$         o
^(?:n|h|c|w|br|pl|ch|v|pr) ow          Au
            ow      (?:d|el|l|s)        Au
            ow                          o
wh          ole                         ol
^m|pr|rem   o       v                   u
            ove     (?:$|s$|r$|rs$|d$)  av
S1s|c       ome     $                   am
            ome     $                   om
w           or                          ar
S1          o       (?:r[td]|rce)(?:$|s) o
            ore     (?:$|s$|d$|r$)      or
            ory     $                   arI
VC*         or      (?:$|s$|ed$|ing$)   ar
p|f         or      [tdc]               or
            orr                         ar
            or      (?:$|C)             ar
            or      V                   or
            ology                       olojI
            ologist                     olojisT
            ography                     ogrAfI
            onomy                       onomI
            ometer                      omiTar
            o       x                   a
            o       C(?:e|es|ed|er|ers|ing|y)$ o
            o       (?:ld|lt|lk|ll$|ls$|st$|sts$|th$) o
VC*         o       [nmdt](?:$|s$|ed$|ing$) a
VC+         ol      $                   ol
            o       ph                  o
            o       (?:V|$)             o
            o       CC                  a
            o       C$                  a
            o       CV                  o
            o                           a
            ph                          f
^           ps                          s
^           pn                          n
            pp                          p
            p                           p
            que     (?:$|s$)            k
            qu                          kw
            q                           k
            rh                          r
            rr                          r
            r                           r
            ssion                       san
            ssure                       sar
V           sion                        jan
            sion                        san
V           sual                        jual
V           sure                        jar
^           sure                        syor
            sch                         sk
            sh                          s
            ss                          s
            sten    $                   sen
            stle    (?:$|s$|r$)         sal
V           sm      $                   jam
[ao]u|o|i|ea|oi|ee s e(?:$|s$|d$|r$)    j
V           s       ing$                j
S1[aeiou]+  s       y$                  j
^re|^pre|^de s      [eiou]              j
[ui]|ea     s       (?:i[^sv]|o[nr]|er|a[nr]) j
            s                           s
^           tho     [mp]                To
^           tha     i                   TA
^           th      (?:e$|is$|at$|ese$|ose$|ey$|em$|en$|ere$|eir$|us$|ough$|an$|y$) d
V           th      er(?:$|s$|n$)       d
V           th      e$                  d
            thm                         dam
            th                          q
s           tion                        can
            tion                        san
            tience                      siyens
            ti      [ao]                si
            tient                       siyenT
            ture                        car
            tur     [aei]               car
            tua                         cua
            tt                          T
            t                           T
^           uni     (?:nst|mp|nt|nf|ns|nv) ani
^           un      (?:C|[aeo])         an
^           u       C(?:V|$)            yu
S1[gb]      ui                          i
[bg]        uy                          Ai
s?[rlj]|fr|cr ui                        u
            ui      $                   wi
            ui                          ui
[rljq]      ue      (?:$|s$|d$)         u
            ue      (?:$|s$|d$)         yu
            ue                          ue
            ual                         ual
            ua                          uA
            uo                          uo
[rljh]      ure     (?:$|s$|d$)         ur
            ure     (?:$|s$|d$|ly$)     yor
            urr                         ar
            ur      (?:$|C)             ar
[mdcs]      ur      V                   yur
            ur      V                   ur
[rljh]      u       C(?:e|es|ed|er|ers|ing)$ u
S1st        u       (?:dy|di[eo]d?)$    a
S1st        u       C(?:V)              u
S1[rlj]     u       C(?:V)              u
S1s         u       (?:p|g)             u
            u       C(?:e|es|ed|er|ers|ing)$ yu
S1          u       C(?:V)              yu
VC*         u       C(?:V)              u
            u       $                   u
VC*         u       (?:l|t)(?:$|l$)     u
^(?:p|b|f)  u       (?:ll|sh|t$|tch|dd) u
            u                           a
            v                           v
^           wr                          r
            wh      o                   h
            wh                          W
            w                           w
^           x                           j
            x                           ks
^           y       V                   y
            y       V                   y
S1          y       $                   Ai
f           y       $                   Ai
(?:re|up|ap|im|ti|om)pl y $            Ai
S1          y       C(?:e|es|er|ed|ing)$ Ai
S1c         y       (?:b|c|l)           Ai
S1h         y       (?:p|d|g|b)         Ai
S1ps        y                           Ai
^d          y                           Ai
            y       C(?:e|es|er|ed|ing)$ Ai
            y       $                   i
            y                           i
            zz                          j
            z                           j
"""
_RULES: dict = {}


def _compile_rules() -> None:
    def rx(p, tail):
        return re.compile("(?:" + p.replace("S1", "^C*").replace("V", V).replace("C", C) + ")" + tail) if p else None
    for line in _RULES_TEXT.strip("\n").split("\n"):
        f = line.split()
        left = f.pop(0) if line[0] != " " else ""
        _RULES.setdefault(f[0][0], []).append((rx(left, "$"), f[0], rx(f[1] if len(f) == 3 else "", ""), f[-1].replace("-", "")))


def _sounds(word: str) -> str:
    """Letter-to-sound for a lower-case ASCII word."""
    if not _RULES:
        _compile_rules()
    i, out, n = 0, "", len(word)
    while i < n:
        for left, letters, right, sound in _RULES.get(word[i], ()):
            if word.startswith(letters, i) and (left is None or left.search(word, 0, i)) \
                    and (right is None or right.match(word, i + len(letters))):
                out += sound
                i += len(letters)
                break
        else:
            i += 1
    return out


def _by_rule(word: str) -> str:
    code = _sounds(word)
    if not re.search("[aAiIuUeoEQO]", code):
        return _acronym(word)
    code = re.sub("a$", "A" if re.search("[aAiuUeoE].*[^aAiuUeoE]a$", code) else "a", code)
    return _assemble(code)


# ------------------------------------------------------------------ romanised Nepali
# Spelled like an English word; the Nepali one is meant when a neighbour or an ending is romanised Nepali too: "mero man", "manma"
NE_SENSE = dict(x.split(":") for x in """man:मन the:थे sun:सुन pal:पल mat:मत hat:हात bar:बार tin:तीन kin:किन pan:पान dal:दाल gore:गोरे
kale:काले mare:मरे mere:मेरे are:अरे hare:हरे ban:वन bus:बस sang:सङ्ग din:दिन das:दश dash:दश cha:छ chan:छन् chin:छिन bat:बात jam:जाम
mail:मैल sir:सर kam:काम gang:गाङ pain:पाइन paint:पाइन्ट sale:साले sane:साने male:मैले bane:बने gain:गाइन hum:हम ram:राम sham:शाम
an:अन so:सो to:तो no:नो us:उस ta:त ma:म ho:हो hos:होस् mar:मार mas:मास bal:बल gal:गाल kal:काल nun:नुन dude:दूध rang:रङ rani:रानी
pat:पात par:पर tar:तार mane:माने pate:पाते khan:खान than:ठान then:थेन tara:तर tala:तल mala:मला kati:कति pani:पनि ali:अलि
ago:आगो band:बन्द bare:बारे had:हाड has:हाँस her:हेर hide:हिँडे jan:जान path:पाठ rat:रात sat:सात tab:तब tap:ताप tel:तेल""".split())
_LID: dict = {}         # letter pieces -> weight, above 0 looks Nepali
_ROMAN_L: dict = {}     # romanised piece -> spellings it can have
_ROMAN_W: dict = {}     # context -> {spelling: weight}
_PIECE = re.compile("chh|ksh|[kgcjtdpbs]h|ng|gy|aa|ee|oo|ii|uu|au|ou|ai|ck|[a-z]")


def _load_model() -> None:
    _LID["*"] = 0.0
    try:
        with open(os.path.join(HERE, "english_ne_model.tsv"), encoding="utf-8") as f:
            for line in f:
                kind, _, rest = line.rstrip("\n").partition("\t")
                key, _, val = rest.partition("\t")
                if kind == "L":
                    _LID[key] = float(val)
                elif kind == "A":
                    _ROMAN_L[key] = val.split("|")
                elif kind == "R":
                    _ROMAN_W[key] = val                                      # unpacked at first use
    except FileNotFoundError:
        pass


def looks_nepali(word: str) -> float:
    """Above 0: the letters look like romanised Nepali rather than English."""
    if not _LID:
        _load_model()
    if len(_LID) < 2:
        return 1.0 if re.search("aa|chh|dh|bh|kh|gh|jh|shr|ksh|(?:pur|nagar|gaun|pani)$", word) else -1.0
    s = "^" + word + "$"
    return _LID["*"] + sum(_LID.get(s[i:i + 3], 0.0) for i in range(len(s) - 2)) + sum(_LID.get(s[i:i + 2], 0.0) for i in range(len(s) - 1))


def _pieces(word: str) -> list:
    return _PIECE.findall(word)


def _roman_features(ch: list, i: int, before: str) -> list:
    """What the choice of one spelling may look at: the piece, up to three neighbours each side, the letter just written."""
    c = ch[i]
    p1, p2 = ch[i - 1] if i else "^", ch[i - 2] if i > 1 else "^"
    n1, n2, n3 = (ch[i + 1:i + 4] + ["$", "$", "$"])[:3]
    left = sum(x[0] in "aeiou" for x in ch[:i])
    right = sum(x[0] in "aeiou" for x in ch[i + 1:])
    j = next((k for k in range(i + 1, len(ch)) if ch[k][0] in "aeiou"), len(ch))
    gap, vow = j - i - 1, ch[j] if j < len(ch) else "$"                      # consonants up to the next vowel, and that vowel
    far = next((ch[k] for k in range(i - 1, -1, -1) if ch[k][0] in "aeiou"), "^")
    return [c, c + "<" + p1, c + ">" + n1, c + "<" + p2 + p1, c + ">" + n1 + n2, c + ">" + n1 + n2 + n3, p1 + "<" + c + ">" + n1,
            p2 + p1 + "<" + c + ">" + n1, p1 + "<" + c + ">" + n1 + n2, c + "=" + before, c + "=" + before + ">" + n1,
            c + "#%d%d" % (min(left, 2), min(right, 2)), c + "#%d%d" % (min(left, 2), min(right, 2)) + ">" + n1,
            c + "~%d%s" % (gap, vow), c + "~%d%s%d" % (gap, vow, min(left, 2)), far + "~" + c + "~%d%s" % (gap, vow), far + "~" + c + ">" + n1]


NE_BASE = dict(zip("chh ksh kh gh ch jh th dh ph bh sh ng gy ck aa ee oo ii uu au ou ai a i u e o k g c j t d p b s n m y r l v w h f z q x".split(),
                   "छ क्ष ख घ च झ थ ध फ भ श ङ ज्ञ क ा ी ू ी ू ौ ौ ै - ि ु े ो क ग क ज त द प ब स न म य र ल भ व ह फ ज क क्स".split()))
_TO_FULL = dict(zip("ािीुूृेैोौ", "आइईउऊऋएऐओऔ"))


# Nepali endings typed onto the word in Latin letters: gharma, sathiharulai, facebookko
ENDINGS_NE = (("haru", "हरू"), ("lai", "लाई"), ("laai", "लाई"), ("bata", "बाट"), ("baata", "बाट"), ("sanga", "सँग"), ("sangai", "सँगै"),
              ("sita", "सित"), ("samma", "सम्म"), ("dekhi", "देखि"), ("bhanda", "भन्दा"), ("tira", "तिर"), ("ma", "मा"), ("maa", "मा"),
              ("ko", "को"), ("ka", "का"), ("kaa", "का"), ("ki", "की"), ("le", "ले"), ("nai", "नै"), ("mai", "मै"), ("kai", "कै"))
NOUN_NE = {"pani": "पानी", "bhancha": "भान्छा", "bhanchha": "भान्छा"}          # panima पानीमा; alone these are पनि, भन्छ
_FOLDS = tuple(x.split(">") for x in "chh>ch sh>s ph>f x>ch z>j v>b w>b ck>k q>k aa>a ee>i ii>i oo>u uu>u ou>au ei>ai iy>i".split())
_NEAR: dict = {}        # folded spelling -> Devanagari; "" where two different words fold together


def _folded(w: str, doubles: bool = False) -> str:
    """What is left when the usual differences between two people's spelling are ignored."""
    for a, b in _FOLDS:
        w = w.replace(a, b)
    w = re.sub("y$", "i", w)
    return w if doubles else re.sub(r"([^aeiou])\1", r"\1", w)


def _near(word: str) -> str:
    """A Nepali word or a name we know, typed a little differently: pokharaa, vikaas, bishwaas."""
    if not _NEAR:
        for keys, table in ((WORD, WORD), (NAME, NAME)):
            for k in keys:
                if table is WORD and k not in NEPALI:
                    continue
                old = _NEAR.setdefault(_folded(k), table[k])
                if old and _heard(old) != _heard(table[k]):
                    _NEAR[_folded(k)] = ""
    return _NEAR.get(_folded(word), "") if len(word) > 3 else ""


# Verb endings, in folded spelling (see _folded). NU: after any stem; the others also need the joint between stem and ending.
NU = dict(x.split(":") for x in """nu:नु ne:ने na:न nus:नुस् nuhos:नुहोस् nos:नोस् nubhayo:नुभयो nubhaeko:नुभएको nubhayeko:नुभएको nubhako:नुभएको
nubhae:नुभए nubhaye:नुभए nubhaena:नुभएन nubhayena:नुभएन nuhuncha:नुहुन्छ nuhuncau:नुहुन्छ nuhunna:नुहुन्न nuhudaina:नुहुँदैन nuhundaina:नुहुँदैन
nuhuntyo:नुहुन्थ्यो nuhunthyo:नुहुन्थ्यो nuhune:नुहुने nuhola:नुहोला nuparcha:नुपर्छ nuparyo:नुपर्‍यो nuparne:नुपर्ने nuparthyo:नुपर्थ्यो nuparla:नुपर्ला
nupardaina:नुपर्दैन nuparena:नुपरेन nalai:नलाई nama:नमा nako:नको nuko:नुको nubhanda:नुभन्दा nuaghi:नुअघि napaeko:नपाएको""".split())
CH = dict(x.split(":") for x in "chu:छु cha:छ chan:छन् chau:छौ chas:छस् chin:छिन् thyo:थ्यो thyau:थ्यौ the:थे thie:थिएँ thin:थिन् thina:थिनँ thena:थेन".split())
DAI = dict(x.split(":") for x in """dai:दै da:दा do:दो de:दे daicha:दैछ daichu:दैछु daichan:दैछन् daichau:दैछौ dainthyo:दैनथ्यो daithyo:दैथ्यो daithe:दैथे daina:दैन
dainan:दैनन् dainau:दैनौ dainas:दैनस् dina:दिनँ dinan:दिनन् daina:दैन dathyo:दाथ्यो dakheri:दाखेरि dahudai:दाहुँदै""".split())
PAST = dict(x.split(":") for x in """yo:यो e:ए ye:ए eko:एको yeko:एको eka:एका yeka:एका eki:एकी yeki:एकी era:एर yera:एर erai:एरै ekai:एकै ena:एन yena:एन enan:एनन्
echa:एछ echu:एछु echan:एछन् epachi:एपछि yepachi:एपछि epani:एपनि eko:एको in:इन् inan:इनन् ina:इनँ i:ई au:औँ aun:औँ um:औँ am:औँ yau:यौ eu:यौ yeu:यौ aula:औँला aunla:औँला umla:औँला aumla:औँला iyo:इयो irako:इरहेको iraka:इरहेका iraicha:इरहेछ ieko:इएको iyeko:इएको
iraheko:इरहेको irahe:इरहे irahecha:इरहेछ irahancha:इरहन्छ irahyo:इरह्यो irahanu:इरहनु irahanus:इरहनुस् irahanuhos:इरहनुहोस् iraheka:इरहेका irahanucha:इरहन्छ
idinu:इदिनु idinus:इदिनुस् idinuhos:इदिनुहोस् ideu:इदेऊ ideko:इदिएको idieko:इदिएको idiyo:इदियो idine:इदिने idina:इदिन idincha:इदिन्छ idinchu:इदिन्छु isakyo:इसक्यो
isake:इसके isakeko:इसकेको isakeu:इसक्यौ isakna:इसक्न incha:इन्छ indaina:इँदैन inthyo:इन्थ्यो ine:इने inu:इनु inuparcha:इनुपर्छ halnu:इहाल्नु ihalnu:इहाल्नु
ihale:इहाले ihalcha:इहाल्छ""".split())
LETS = set("gar khel bas hid hind her lekh pad padh sut nach".split())       # garau गरौँ let's do; but bajau बजाऊ play it
_FULL_SIGN = dict(zip("आइईउऊएऐओऔ", "ािीुूेैोौ"))
_VERBS: dict = {}       # folded stem -> Devanagari stem


def _verb(word: str) -> str:
    """A form of a verb whose infinitive we know: garnu गर्नु gives gardaichhu गर्दैछु, garera गरेर, garnuhos गर्नुहोस्."""
    if not _VERBS:
        known = [(k[:-2], WORD[k][:-2]) for k in WORD if k in NEPALI and k.endswith("nu") and WORD[k].endswith("नु")]
        for k, dev in sorted(known, key=lambda x: "aa" in x[0]):             # marnu मर्नु before maarnu मार्नु
            if "aa" in k:
                _VERBS.setdefault(_folded_aa(k), dev)
            _VERBS.setdefault(_folded(k, True), dev)
    return "aa" in word and _verb_form(_folded_aa(word)) or _verb_form(_folded(word, True))


def _folded_aa(word: str) -> str:
    return _folded(word.replace("aa", "0"), True).replace("0", "aa")


def _verb_form(w: str) -> str:
    if w[-2:] == "au" and w[:-2] not in LETS and _VERBS.get(w, "").endswith("उ"):
        return _VERBS[w][:-1] + "ऊ"                                          # bajau: play it
    for n in range(len(w) - 1, 0, -1):
        dev, end = _VERBS.get(w[:n]), w[n:]
        if not dev or w[:n] == "khan":                                       # khandaina: eat, not dig
            continue
        short = _VERBS.get(w[: n - 2], "") if w[n - 2:n] == "au" and end == "la" else ""
        if short.endswith(VIRAMA):                                           # garaula: we'll do it, not "will get it done"
            return short[:-1] + "ौँला"
        if end in NU:
            return dev + NU[end]
        if dev.endswith(VIRAMA):                                             # gar-: गर्छ, गर्दै, गर्‍यो, गरे
            if end in CH or end in DAI:
                return dev + (CH.get(end) or DAI[end])
            if end in ("la", "lan", "laa"):
                return dev + ("लान्" if end == "lan" else "ला")
            if end in ("a", "u"):
                return dev[:-1] + ("ूँ" if end == "u" else "")
            if end in PAST:
                full = PAST[end]
                if full[0] == "य":
                    return dev + ("\u200d" if dev.endswith("र" + VIRAMA) else "") + full
                return dev[:-1] + _FULL_SIGN[full[0]] + full[1:]
            continue
        nasal = end[0] == "n"                                                # khancha, khandai; khadai is written too
        bare = end[1:] if nasal else end
        if bare in CH:
            return dev + ("ँ" if dev.endswith("उ") else "न" + VIRAMA) + CH[bare]
        if bare in DAI:
            return dev + "ँ" + DAI[bare]
        if end in ("la", "lan"):
            return dev + ("लान्" if end == "lan" else "ला")
        past = dev[:-1] if dev.endswith("ाउ") else dev
        if end in PAST:
            return past + PAST[end]
        if end == "u":
            return past + "ऊ"
    # stems that end in -au lose the u in the past: pathaunu, pathayo
    m = re.fullmatch("(.+?a)(y?[aeio].*)", w)
    if m and m[2] in PAST and _VERBS.get(m[1] + "u"):
        return _VERBS[m[1] + "u"][:-1] + PAST[m[2]]
    return ""


# second halves of names and places: Dhanraj, Dilmaya, Sundarnagar
NAME_PARTS = dict(x.split(":") for x in """bahadur:बहादुर kumari:कुमारी kumar:कुमार prasad:प्रसाद maya:माया raj:राज nath:नाथ lal:लाल ram:राम dev:देव devi:देवी
nagar:नगर pur:पुर gaun:गाउँ gau:गाउँ bazar:बजार bazaar:बजार kot:कोट khola:खोला danda:डाँडा pokhari:पोखरी besi:बेसी ghat:घाट gadhi:गढी garh:गढ jung:जङ
ratna:रत्न narayan:नारायण shankar:शङ्कर nanda:नन्द wala:वाला wali:वाली chowk:चोक chok:चोक tol:टोल tole:टोल marga:मार्ग marg:मार्ग mandir:मन्दिर ghar:घर
phedi:फेदी bhanjyang:भञ्ज्याङ taal:ताल kunda:कुण्ड patan:पाटन palika:पालिका tar:टार lekh:लेख dhara:धारा dhunga:ढुङ्गा ganj:गन्ज gunj:गन्ज bari:बारी
kala:कला shyam:श्याम singh:सिंह man:मान pasal:पसल charan:चरण shree:श्री shri:श्री laxmi:लक्ष्मी lakshmi:लक्ष्मी pati:पति jyoti:ज्योति""".split())


def _two_part_name(word: str) -> str:
    for n in range(len(word) - 3, 2, -1):
        part, first = NAME_PARTS.get(word[n:]), word[:n]
        if part:
            known = NAME.get(first) or (WORD[first] if first in NEPALI else _near(first))
            if known or looks_nepali(word) > 0 and len(first) > 3:
                return (known or _roman(first)) + part
    return ""


def _nepali(word: str, depth: int = 0) -> str:
    """Known Nepali word or name in another spelling, or any known word with a Nepali ending; "" if neither."""
    dev = _near(word) or (_verb(word) or (_verb(word[2:]) and "न" + _verb(word[2:]) if word[:2] == "na" else "") if len(word) > 3 else "")
    if dev:
        return dev
    for end, tail in ENDINGS_NE:
        stem = word[: -len(end)]
        if word.endswith(end) and len(stem) > 1:
            dev = NOUN_NE.get(stem) or NE_SENSE.get(stem) or (WORD.get(stem) or NAME.get(stem) if len(stem) > 2 or stem in NEPALI else "") \
                or (_nepali(stem, depth + 1) if depth < 2 and len(stem) > 3 else "") or (_dictionary(stem)[0] if len(stem) > 3 else "")
            if dev and not (end == "le" and stem[-1] in "bdfgkptz" and stem in WORD and stem not in NEPALI):       # grandle is not grand + le
                return dev + tail
    return _two_part_name(word) if len(word) > 5 else ""


def _roman(word: str) -> str:
    """Romanised Nepali to Devanagari, piece by piece; the weights were learned from our own word list."""
    if not _LID:
        _load_model()
    ch, out, before = _pieces(word), "", ""
    for i, c in enumerate(ch):
        can = _ROMAN_L.get(c) or [NE_BASE.get(c, "").replace("-", "")]
        if len(can) > 1:
            score = dict.fromkeys(can, 0.0)
            for f in _roman_features(ch, i, before):
                w = _ROMAN_W.get(f, {})
                if type(w) is str:
                    w = _ROMAN_W[f] = {("" if k == "-" else k): float(x) for k, x in (p.split("=") for p in w.split(" "))}
                for k, x in w.items():
                    if k in score:
                        score[k] += x
            before = max(can, key=lambda k: score[k])
        else:
            before = can[0]
        out += _fit(out, before, c)
    return out


def _fit(out: str, new: str, piece: str) -> str:
    """The next bit in the form it needs here: a vowel sign after a bare consonant, a full vowel letter elsewhere."""
    bare = bool(out) and "क" <= out[-1] <= "ह"
    if out[-1:] in ("ृ", "ऋ") and piece in ("i", "u"):                      # kri कृ
        return ""
    if not new:
        return "" if bare or piece[0] not in "aeiou" else "अ"
    if new[0] in _TO_FULL and not bare:
        return _TO_FULL[new[0]] + new[1:]
    if new[0] in "ंँ" and not out:
        return ""
    return new


# ------------------------------------------------------------------ one word
CAPS_WORDS = set("""a i to in on is it at of or and the for you we he me my by be do go no yes not new now off up all any are but
buy can day end free get got has how its let may men one our out own pay per put red run say see she sit six sun ten top try two
use via was way who why win big hot old low set box car bus fan map key man boy ice eye tea max min bye hey joy""".split())


def _fold(s: str) -> str:
    """Plain ASCII letters: full-width forms, curly quotes and accents are taken off (café -> cafe)."""
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u2011", "-").replace("\u2010", "-")
    if s.isascii():
        return s
    s = unicodedata.normalize("NFKD", s.replace("ß", "ss").replace("ø", "o").replace("æ", "ae").replace("ł", "l"))
    return "".join(c for c in s if not unicodedata.combining(c) or "\u0900" <= c <= "\u097f")


def _lookup(t: str, caps: bool) -> str:
    """The lexicon alone. A capital letter prefers the name (Tara तारा), a small one the word (tara तर)."""
    low = t.lower()
    if t in ACRO:
        return ACRO[t]
    if caps:
        return NAME.get(low) or WORD.get(low, "")
    return WORD.get(low) or NAME.get(low) or ACRO.get(t.upper()) or ""


def _plain(t: str, shout: bool = False) -> str:
    """One run of Latin letters (an apostrophe may be inside)."""
    if not t:                                                               # rock''n
        return ""
    low = t.lower()
    letters = low.replace("'", "")
    if len(t) == 1:
        return LETTER.get(t.upper(), t)
    if t.isupper() and len(letters) > 1:                                    # ATM, STOP
        if t in ACRO:
            return ACRO[t]
        word = WORD.get(low) or NAME.get(low)
        if word and (len(low) > 3 or low in CAPS_WORDS or shout):
            return word
        if t in UNIT:
            return UNIT[t]
        if len(low) > 3 and (_dictionary(low)[0] or len(low) > 5 or _sayable(low)) and re.search("[AEIOUY]", t):
            return _word(low)
        return _acronym(t)
    m = re.fullmatch(r"([A-Z]{2,})('?s)", t)                                # PDFs, CEO's
    if m:
        return _add_s(ACRO.get(m[1]) or _acronym(m[1]))
    hit = _lookup(t, t[0].isupper())
    if hit:
        return hit
    if t in UNIT:
        return UNIT[t]
    parts = re.findall("[A-Z]{2,}(?![a-z])|[A-Z]?[a-z']+|[A-Z]", t)          # ChatGPT, DeepMind
    if len(parts) > 1 and "'" not in t:
        if parts[0] == "Mc" or parts[0] == "Mac" and len(parts) == 2:
            return "म्याक" + _plain(parts[1]) if not _dictionary(low)[0] else _dictionary(low)[0]
        return " ".join(_plain(p) for p in parts)
    return _word(low)


def _sayable(low: str) -> bool:
    return len(low) > 4 and bool(re.fullmatch("(?:[^aeiouy]{0,2}[aeiouy]){2,}[^aeiouy]{0,2}", low))


def _word(low: str) -> str:
    """A lower-case word that is not in the lexicon: endings, compounds, dictionary, then the two fallbacks."""
    if len(low) > 45:                                                       # not a word: keep it cheap
        return " ".join(_by_rule(low[i:i + 30]) for i in range(0, min(len(low), 300), 30))
    dev, wins = _dictionary(low)
    if not wins:
        dev = _build(low) or dev
    if dev:
        return dev
    if "'" in low:
        a, b = low.split("'", 1)
        if b == "s":
            return _add_s(_plain(a))
        return _plain(a) + ("" if not b else " " + _plain(b))
    if not re.search("[aeiou]", low) and (len(low) < 5 or not re.search("y", low)):
        return _acronym(low)                                                # xyz, kfc
    dev = _nepali(low)
    if dev:
        return dev
    known = any(low[:n] in WORD and low[:n] not in NEPALI for n in (5, 6, 7))        # pixelo starts like pixel
    return _roman(low) if looks_nepali(low) > (2 if known else 0) else _by_rule(low)


# ------------------------------------------------------------------ tokens with digits, signs and dots
NUMBER = r"\d+(?:\.\d+)?"
_NEP_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
SIGNS = {".": "डट", "/": "स्ल्यास", "-": "ड्यास", "_": "अन्डरस्कोर", "@": "एट", ":": "कोलन", "#": "ह्यासट्याग",
         "&": "एन्ड्", "+": "प्लस", "=": "इक्वल", "?": "क्वेस्चन मार्क्", "%": "पर्सेन्ट्", "~": "टिल्डा"}
ENDINGS_WEB = "com|org|net|edu|gov|mil|info|biz|io|ai|np|in|co|uk|us|au|ca|de|jp|cn|app|dev|me|tv|xyz|shop|online|site"
WEB = re.compile(r"(?:https?|ftp)://\S+|www\.\S+|(?<![\w.+\-])[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)+"
                 rf"|(?<![\w.\-])(?:[A-Za-z0-9][\w\-]*\.)+(?:{ENDINGS_WEB})(?![\w\-])(?:/[^\s,;]*)?", re.I)
TLD = {"com": "कम", "org": "ओआरजी", "net": "नेट", "edu": "एडु", "gov": "गभ", "mil": "मिल", "info": "इन्फो", "np": "एनपी",
       "io": "आईओ", "ai": "एआई", "in": "इन", "co": "को", "uk": "युके", "us": "युएस", "me": "मी", "tv": "टिभी", "app": "एप", "dev": "डेभ"}


def _web(t: str) -> str:
    t = re.sub(r"^(?:https?|ftp)://", "", t, flags=re.I).rstrip("/.,;:!?)")
    host = re.match(r"(?:[^/@]*@)?[^/?#]*", t)[0]
    out, pos = [], 0
    for m in re.finditer(r"[A-Za-z]+|[0-9]+|[^A-Za-z0-9\s]", t):
        s, pos = m[0], m.start()
        if s in SIGNS:
            out.append(SIGNS[s])
        elif s.isdigit():
            out.append(_en_number(s) if len(s) < 3 else " ".join(ONES[int(c)] for c in s))
        elif s.lower() == "www":
            out.append("डब्लु डब्लु डब्लु")
        elif pos and pos < len(host) and t[pos - 1] == "." and s.lower() in TLD:
            out.append(TLD[s.lower()])
        elif s.isalpha():
            out.append(_plain(s) if len(s) > 1 else LETTER[s.upper()])
    return " ".join(out)


def _with_digits(t: str, prev: str) -> str:
    """5G, A4, MP3, 10kg, 1080p, H1N1, 4x4, 1990s."""
    m = re.fullmatch(rf"({NUMBER})([A-Za-z/]+)", t)
    if m:
        num, tail = m[1], m[2]
        low = tail.lower()
        if low in ("st", "nd", "rd", "th") and "." not in num:
            n = int(num)
            r = n % 100 if n % 100 < 20 else n % 10
            if n > 99 or not r:
                return _en_number(num).rstrip(VIRAMA) + "्थ्" if n > 99 else re.sub("ी$", "िएथ्", _en_two(n)) if n else "जिरोथ्"
            last = ORDINALS.get(r) or (ONES[r].rstrip(VIRAMA) + "्थ्")
            return last if n < 20 else TENS[n // 10] + " " + last
        if low == "s" and re.fullmatch(r"(?:\d\d)?[2-9]0|\d\d00", num):       # 90s, 1990s
            return _add_s(_en_number(num))
        if low == "k" and num not in ("2", "4", "8"):
            return _ne_number(num) + " हजार"
        if low == "g" and re.fullmatch("[2-6](?:\\.5)?", num):               # the phone network, also written 5g
            return _en_number(num) + " जी"
        if low == "x":
            return _en_number(num) + " एक्स" + VIRAMA
        unit = UNIT.get(tail) or (UNIT.get(low) if len(low) > 1 else "")
        if unit and not (len(tail) == 1 and (tail in "ACFKNJk" or tail == "s" and len(num) == 1)):
            return _ne_number(num) + " " + unit
    m = re.fullmatch(rf"({NUMBER})[xX]({NUMBER})", t)
    if m:
        return _en_number(m[1]) + " बाई " + _en_number(m[2])
    out = []
    for s in re.findall(rf"{NUMBER}|[A-Za-z']+|[^\sA-Za-z0-9]", t):
        if s[0].isdigit():
            out.append(_en_number(s))
        elif s in SIGNS:
            out.append(SIGNS[s] if s in "+&@#%" else "")
        elif s.isalpha() and s.islower() and len(s) < 3 and s not in ("pc", "tv", "go", "to", "in", "up", "on"):
            out.append(_acronym(s))
        else:
            out.append(_plain(s))
    return " ".join(x for x in out if x)


def _is_number(s: str) -> bool:
    return bool(s) and bool(re.search(r"[0-9०-९](?:[.,)]?)$", s))


@lru_cache(maxsize=8192)
def _say(t: str, after_number: bool, shout: bool, before_number: bool) -> str:
    if not re.search("[A-Za-z]", t):
        return t
    if WEB.fullmatch(t):
        return _web(t)
    bare = t.rstrip(".")
    if after_number:
        unit = UNIT.get(bare) or UNIT.get(bare.lower())
        if bare.lower() == "ram":
            return ACRO.get("RAM", "")
        if unit and not (bare.lower() in ("in", "a", "k", "am") and (before_number or bare != "k")):
            return unit
    low = bare.lower()
    if low == "no" and t.endswith(".") and before_number:
        return "नम्बर"
    if t.isalpha():
        return _plain(t, shout)
    if t in ACRO:
        return ACRO[t]
    if low in WORD:                                                          # e-mail, don't, 24x7, c++, e.g.
        return WORD[low]
    if bare in UNIT or low in UNIT:                                          # km/h
        return UNIT.get(bare) or UNIT[low]
    if bare.isalpha():
        return _plain(bare, shout)
    if re.fullmatch(r"(?:[A-Za-z]\.){1,}[A-Za-z]?", t):                       # U.S.A.
        return ACRO.get(bare.replace(".", "").upper()) or _acronym(bare)
    if re.fullmatch(r"(?:[A-Za-z]{1,3}\.)+[A-Za-z]{1,3}", bare) and re.search(r"(?:^|\.)[A-Z](?:\.|$)", bare):          # Ph.D., B.Sc.
        joined = bare.replace(".", "")
        return ACRO.get(joined) or ACRO.get(joined.upper()) or _acronym(joined)
    if re.fullmatch(r"[A-Za-z]/[A-Za-z]", bare):                             # A/C
        return ACRO.get(bare.replace("/", "").upper()) or _acronym(bare)
    if re.fullmatch(r"#[A-Za-z0-9_]+", t):
        return "ह्यासट्याग " + " ".join(_say(p, False, False, False) for p in t[1:].split("_") if p)
    if re.fullmatch(r"@[A-Za-z0-9_.]+", t):
        return "एट " + _web(t[1:])
    if "'" in t and re.fullmatch(r"[A-Za-z']+", t):
        t = t.strip("'")
        if re.fullmatch(r"[A-Za-z]+'[sS]", t):
            base = _plain(t[:-2], shout)
            return _add_s(base)
        return _plain(t, shout) if t else ""
    squeezed = low.replace("-", "")
    if "-" in low and squeezed.isalpha() and (squeezed in WORD or squeezed in NAME) and squeezed not in NEPALI:
        return WORD.get(squeezed) or NAME[squeezed]                          # home-page as homepage
    m = re.fullmatch("([a-z]+)-([a-z]{3,})", low)
    if m and m[1] in dict(PREFIXES_EN):                                      # re-open, non-stop
        return _dictionary(squeezed)[0] or _build(squeezed) or _join_words(dict(PREFIXES_EN)[m[1]], _plain(m[2]))
    if re.search("[-/_&+.#]", bare):
        m = re.fullmatch(r"([A-Za-z]+)(\++)", bare)                          # A+, C++
        if m:
            return _plain(m[1]) + " प्लस" * len(m[2])
        if re.search(r"\d", bare) and not re.search(r"[A-Za-z]{2,}[-/_.]|[-/_.][A-Za-z]{2,}|-", bare):
            return _with_digits(bare, "")
        out = []
        for p in re.findall(r"[A-Za-z0-9']+(?:\.\d+)?|[&+.#_]", bare):
            if p == ".":
                out.append("डट")
            elif p == "_":
                continue
            elif p in SIGNS:
                out.append(SIGNS[p])
            else:
                out.append(_say(p, False, shout, False) if not p.isdigit() else _en_number(p))
        return " ".join(out)
    if re.search(r"\d", bare):
        return _with_digits(bare, "")
    return " ".join(_plain(p) for p in re.findall("[A-Za-z']+", bare))


_WATER = set("khanu khane khana khau piunu piune piuna piu paryo parcha pardai deu dinus lyau tato chiso safa ek gilas ko umalnu umaleko".split())
_GO = set("thalyo thalcha thaleko lagyo lageko lagechu lagyau parcha parne paryo pardaina sakchu sakcha sakinna sakincha man pau paina paincha deu dinus dina milcha mildaina paryo khojeko khojyo chahanchu"
          " tayar garo sajilo hudaina huncha hunna".split())
_COUNTED = set("yo tyo yi ti euta auta ek dui tin kati dherai sabai thulo sano chamkilo rato nilo seto naya kun najikko tadhako".split())


def _by_neighbour(t: str, a: str, b: str, prev: str) -> str:
    """Short words that two neighbours decide: a is the word before, b the word after, both lower case."""
    if t == "pani" and (not a or prev[-1:] in ".?!," or a in _WATER or b in _WATER):
        return "पानी"                                                        # pani khanu: water; ma pani: also
    if t in NOUN_NE and t != "pani" and b in _TAILS_NE:
        return NOUN_NE[t]                                                    # bhancha ko light: kitchen, not "says"
    if t == "tara" and (a in _COUNTED or b in _TAILS_NE):
        return "तारा"                                                        # tyo tara: star; tara: but
    if t == "jana" and b in _GO:
        return "जान"                                                         # jana thalyo: to go; 5 jana: people
    if t == "patti" and a[:5] == "chiya":
        return "पत्ती"
    if t == "gate" and _is_number(prev):
        return "गते"                                                         # 5 gate: the date
    if t == "chain" and a in NEPALI and not b:
        return "छैन"
    return ""


_TRIM = " \t\n\"“”‘(){}[]<>,;:!?|*`…।"


def say_english(token: str, prev: str = "", nxt: str = "") -> str:
    """One Latin token to Devanagari. prev and nxt are its neighbours in the sentence, if known: they decide
    m after a number (मिटर), RAM after a size (8 GB ram) and short words in an all-capitals line (BUY ONE)."""
    if not _loaded:
        _load()
    t = _fold(token).translate(_NEP_DIGITS).strip(_TRIM).strip("'")
    if " " in t:
        return " ".join(say_english(p) for p in t.split())
    t = re.sub(r"^[-/_.+&]+|[-/_&]+$", "", t)
    prev, nxt = _fold(prev), _fold(nxt)
    if t.islower() and (prev or nxt):
        a, b = prev.strip(_TRIM).lower(), nxt.strip(_TRIM + ".").lower()
        dev = _typed_ending(t, prev, " ")
        if dev:                                                              # ma after ghar: मा, not म
            return dev
        dev = _by_neighbour(t, a, b, prev)
        if dev:
            return dev
        if a in NEPALI or b in NEPALI:                                       # in the middle of romanised Nepali
            foreign = a in WORD and a not in NEPALI and b in _TAILS_NE       # music band ko
            dev = NE_SENSE.get(t, "") if t not in NEPALI and not foreign else ""
            dev = dev or (_nepali(t) if t not in WORD and t not in NAME else "")
            if dev:
                return dev
    shout = any(len(x) > 3 and x.isalpha() and x.isupper() and x not in ACRO for x in (prev, nxt))
    number = _is_number(prev) or (t.lower() == "ram" and prev.lower() in ("gb", "जीबी"))
    return _say(t, number, shout, bool(re.match("[0-9०-९]", nxt)))


def warm_up() -> None:
    """Load every table now (about 0.1 s) instead of during the first sentences."""
    say_english("laptop")
    _by_rule("test"), _roman("pokhara"), _near("pokharaa"), _verb("garchu")


# ------------------------------------------------------------------ whole sentences
JOIN = ("मा|को|का|की|ले|लाई|बाट|सँग|सङ्ग|संग|सँगै|सित|हरू|हरु|तिर|तर्फ|भन्दा|देखि|सम्म|द्वारा|मार्फत|भित्र|भरि|वाला|वाली|मै|कै|बाटै|लाइ|तिरै|सम्मै")
_JOINED = re.compile(rf"(?:हरू|हरु)?(?:{JOIN})(?:मा|को|का|की|ले|लाई|बाट|सँग|भन्दा|नै|पनि)?(?![{DEVA}])")
_LETTER = "A-Za-z\u00c0-\u024f\uff21-\uff3a\uff41-\uff5a"
_TOKEN = re.compile(
    rf"(?P<web>{WEB.pattern})"
    rf"|(?P<tok>(?:(?<![\w{DEVA}])[#@])?[0-9०-९]*(?:\.[0-9०-९]+)?[{_LETTER}](?:[{_LETTER}0-9०-९]|[.'’&/\-_‐‑][{_LETTER}0-9०-९])*(?:\+{{1,2}}|#(?![\w]))?(?:(?<=\.[{_LETTER}])\.)?)",
    re.I)
_TITLES = set("mr mrs ms dr prof er jr sr st vs etc no ltd pvt inc corp dept govt approx tel ext fig vol".split())


_ALONE = dict(ma="bhana gara hera suna parkha basa deu jau khau aau ra ani tara ki jaba aaja aja bholi hijo ahile aba kina kasari yadi ho hoina haina hola la ta pani k ke ma".split(),
              ko="yo tyo u ma ho ko ra ani aba ahile yaha tyaha k ke ni".split())
_TAILS_NE = {a: b for a, b in ENDINGS_NE if a not in ("ki", "nai", "mai", "kai")}


def _typed_ending(tok: str, prev: str, gap: str) -> str:
    """"ghar ma", "dai le", "sathi haru ko": a Nepali ending typed as its own word belongs to the word before it."""
    first = re.match("(?:haru)?", tok)[0]
    rest = tok[len(first):]
    if gap != " " or not re.search("[A-Za-z]$", prev) or rest and rest not in _TAILS_NE or not tok:
        return ""
    prev = prev.lower()
    if prev in _TAILS_NE and prev != "haru" and (prev, tok) not in (("sanga", "ko"), ("ma", "haru"), ("ma", "bhanda"), ("ma", "samma")) or prev in _ALONE.get(tok, ()):
        return ""
    return ("हरू" if first else "") + _TAILS_NE.get(rest, "") if first or rest in _TAILS_NE else ""


def replace_english(text: str) -> str:
    """Every Latin-letter token of a Nepali sentence said in Devanagari, case endings joined on."""
    if not _loaded:
        _load()
    out, pos = [], 0
    hits = list(_TOKEN.finditer(text))
    for n, m in enumerate(hits):
        a, b = m.span()
        if a < pos:
            continue
        tok = m[0]
        if m["web"]:
            cut = len(tok) - len(tok.rstrip(".,;:!?)"))
            b -= cut
            tok = tok[: len(tok) - cut] if cut else tok
        before = text[pos:a]
        prev = re.search(r"(\S+)\s*$", text[max(0, a - 60):a])
        nxt = re.match(r"\s*([^\s,।?!]+)", text[b:b + 60])
        if text[b:b + 1] == "." and tok.lower() in _TITLES and re.match(r"\.\s*\S", text[b:b + 9]):
            tok, b = tok + ".", b + 1                                         # Dr. Sita, not the end of a sentence
            nxt = re.match(r"\s*([^\s,।?!]+)", text[b:b + 60])
        elif text[b:b + 1] == "." and re.fullmatch(r"(?:[A-Z][a-z]?\.)+[A-Z][a-z]{1,2}", tok) and text[b + 1:].strip():
            b += 1                                                           # B.Sc. गरे
        dev = _typed_ending(tok, prev[1] if prev else "", before) if out and before and tok.islower() else ""
        if dev:
            out.append(dev)
            pos = b
            continue
        dev = say_english(tok, prev[1] if prev else "", nxt[1] if nxt else "")
        if before and re.search(rf"[{DEVA}]$", before) or not before and out and re.search(rf"[{DEVA}]$", out[-1]):
            dev = " " + dev
        out += [before, dev]
        pos = b
        glue = re.match("[ \u00a0]?[-\u200b-\u200d]?[ \u00a0]?(?=\\S)", text[b:b + 4])
        end = _JOINED.match(text, b + (len(glue[0]) if glue else 0))
        if end:
            apart = " " if re.search(r"[0-9०-९]", tok) else ""
            out.append(apart + end[0])
            pos = end.end()
        elif re.match(rf"[{DEVA}0-9०-९]", text[b:b + 1]):
            out.append(" ")
    out.append(text[pos:])
    return "".join(out)


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    for line in sys.argv[1:] or sys.stdin:
        print(replace_english(line.rstrip("\n")))
