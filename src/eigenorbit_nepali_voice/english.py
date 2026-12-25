"""English words inside Nepali text, spelled the way a Nepali speaker says them. Importing this plugs the word list into textnorm."""
import re

from . import textnorm
from .lexicon import english_ne as words

_FINAL_VIRAMA = re.compile("(\u094d[\u0915-\u0939])\u094d(?=\\s|$)")


def say(word, prev="", nxt=""):
    """The word list writes a virama after a final conjunct (test: टेस्ट्). The voice learned from ordinary spelling, which leaves it out."""
    low = word.lower()
    if low.endswith("s") and low not in words.WORD and low[:-1] in words.NEPALI:
        word = word[:-1]                                      # "bhajans": Nepali has no English plural
    return _FINAL_VIRAMA.sub(r"\1", words.say_english(word, prev, nxt))


words.warm_up()
textnorm.set_english(say)
