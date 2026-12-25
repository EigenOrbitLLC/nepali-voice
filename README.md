# Juneli, a small Nepali voice

**Juneli** (जुनेली, "moonlit") is a small text-to-speech model for Nepali, with a woman's and a man's voice. It takes 62 MB and runs offline on an ordinary processor. Free to use, also in products you sell.

By [EigenOrbit LLC](https://eigenorbit.ai/), an independent software company in Texas. Page with more to hear: [eigenorbit.ai/software/nepali-voice](https://eigenorbit.ai/software/nepali-voice/)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25626391.svg)](https://doi.org/10.5281/zenodo.25626391)

**Hear it:** [hello](samples/1-hello-woman.flac) · [a price](samples/2-price-man.flac) · [English words](samples/3-english-words-man.flac) · [this voice is open](samples/4-open-woman.flac)

## Use it

```
git clone https://github.com/EigenOrbitLLC/nepali-voice
cd nepali-voice
python -m pip install .
nepali-voice "नमस्ते, तपाईंलाई कस्तो छ?" -o hello.wav --voice woman
```

Or in Python:

```python
from eigenorbit_nepali_voice import NepaliVoice

voice = NepaliVoice()
voice.save("hello.wav", "भेट 7:30 PM मा छ, रु. १,२५० लिएर आउनुहोस्।", voice="man")
```

It reads numbers, dates, times, money and common English words the way people say them. `nepali-voice --show-text "..."` prints what it will say.
If your console garbles Devanagari, put the text in a file and use `--file text.txt`.

It needs Python 3.10 or newer, numpy and onnxruntime. No graphics card, no account, no internet.

## How good is it

On 25 December 2026 we gave our two voices and ten other open Nepali voices the same 147 sentences, written by neither them nor us. Two speech recognisers wrote down what they heard. The table shows how many letters came out wrong, so lower is better.

| | OmniASR | Whisper large-v3 |
|---|---|---|
| **Our woman's voice** | **4.7%** | **15.4%** |
| **Our man's voice** | **6.5%** | **14.5%** |
| Best of the ten others | 3.6% | 12.3% |
| Middle of the ten others | 6.5% | 15.1% |
| Weakest of the ten others | 16.5% | 29.2% |

It is not the most accurate open Nepali voice. One of the ten did better with both recognisers; its model takes forty times the space. Two more did better with Whisper only. Four did clearly worse with both. Every name, range and sentence is in [the test report](evaluation/README.md).

Nepali speakers from our own circle compared it with our larger voice, which isn't public. They heard no wrong word in either. They liked the larger one better in 6 of 10 sentences, this one in 2, and 2 were equal.

On two threads of a desktop processor it makes 28 seconds of speech per second, and the first sound comes after about a tenth of a second.

How we tested, with the sentences: [evaluation](evaluation/README.md). How it was made: [the paper](paper/nepali-voice.pdf).

## What it can't do yet

- It has one calm way of speaking. No emotions, no other voices.
- It is weakest on long numbers, dates, very short questions and rare English words. The man's voice is weaker there than the woman's.
- It reads Devanagari. Whole sentences in Latin letters are not what it is for.
- The recogniser is a machine, and our listeners were few. If you hear a mistake, please [tell us](https://eigenorbit.ai/contact/).

## Please

It is a computer voice. Say so where people hear it, and don't use it to pretend to be a real person.

## Credits and licence

- **Recordings:** the voices learned from [Rasa](https://huggingface.co/datasets/ai4bharat/Rasa) by AI4Bharat, IIT Madras (CC BY 4.0). We evened the loudness, cut silence and trained a new model. AI4Bharat does not endorse it.
- **Vocoder:** our own, taught with the vocoder of [Chatterbox](https://github.com/resemble-ai/chatterbox) by Resemble AI (MIT). None of their weights are inside.
- **Licence:** code and word lists [Apache 2.0](LICENSE), model files and samples [CC BY 4.0](licenses/CC-BY-4.0.txt). Keep the lines in [NOTICE.txt](NOTICE.txt).

To cite it, use [CITATION.cff](CITATION.cff): Kaphle, A., & EigenOrbit LLC (2026). *Juneli: a small Nepali voice* (version 1.0.2). https://doi.org/10.5281/zenodo.25626391

Before version 1.0.2 it was called EigenOrbit Nepali Voice. The paper was written before it had a name and describes the same model. The repository, the package and the command keep their names.
