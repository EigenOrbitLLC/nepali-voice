"""Juneli (EigenOrbit Nepali Voice): a small open text-to-speech model for Nepali that runs on an ordinary processor."""
from .textnorm import normalize
from .voice import RATE, VOICES, NepaliVoice

__version__ = "1.0.2"
__all__ = ["NepaliVoice", "normalize", "RATE", "VOICES", "__version__"]
