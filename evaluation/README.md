# How we tested the voice

## Letters a recogniser gets wrong

We gave every voice the same spoken text, with numbers already written as words, so this compares the voices and not their reading rules. A speech recogniser, [OmniASR-CTC-1B-v2](https://arxiv.org/abs/2511.09690) (Apache 2.0), wrote down what it heard. We counted wrong letters against the text. Spellings that sound the same in Nepali count as right.

| Letters wrong (95% range) | Everyday, 90 sentences | Ours without numbers, 70 | Ours with numbers, 30 |
|---|---|---|---|
| Ours, woman | 4.5% (3.6 to 5.5) | 5.4% (4.1 to 7.0) | 8.0% (5.7 to 10.3) |
| Ours, man | 5.0% (3.9 to 6.4) | 7.0% (5.5 to 8.7) | 20.1% (15.6 to 25.1) |
| Piper, voice "chitwan" (medium) | 9.7% (8.3 to 11.3) | 13.9% (11.1 to 17.7) | 20.8% (16.8 to 25.1) |
| Ampixa, voice "kala" (v0.2) | 13.2% (11.6 to 15.1) | 18.2% (15.1 to 22.2) | 21.1% (18.3 to 24.1) |

- **Everyday sentences:** things people really said, from IndicVoices-R by AI4Bharat (CC BY 4.0), 15 to 220 letters, no digits, no Latin letters. None of them is in the text we trained on, and we first used them for this test. They are not copied here.
- **Our sentences:** [set_a.tsv](set_a.tsv), with what the recogniser heard from each voice. An AI model wrote these sentences to our plan, and no Nepali speaker has checked them all. We used them while we worked on our reading rules and to follow the training, so they favour us.
- **Read the number column with care.** The recogniser likes to write numbers as digits, and we made it write letters. That breaks up number words it heard well. Even on real recordings of the two speakers it gets 13% of the letters wrong when a sentence has several numbers, and 3.6% in ordinary sentences. When we let it write digits and read them out with our rules, the man's voice still gets 18.4% wrong and the woman's 8.0%. So numbers are a real weakness of his.
- The ranges come from drawing the sentences again 4,000 times.
- We ran the other voices ourselves from their published files, each at its default settings. Their makers may get better results. There are more open Nepali voices than these two.

Count it again: `python evaluation/score.py`

## People

Nepali speakers from our own circle listened to 12 sentences in one sitting. Each came from this voice and from our larger voice, which isn't public, in hidden order. In two of them our test page had left out the English words, which was our mistake, so those two don't count.

- Of the other 10, they liked the larger voice in 6, this one in 2, and 2 were equal.
- They heard no wrong word in any of the 10.

This is a small test with people who know us. We would like to hear from more.

## Speed

50 sentences, 222 seconds of speech, the woman's voice, on a desktop processor with 24 cores that also had other work to do.

| Threads | Speech per second of work | First sound, middle value |
|---|---|---|
| 1 | 17 s | 0.19 s |
| 2 (default) | 28 s | 0.11 s |
| 4 | 41 s | 0.08 s |
