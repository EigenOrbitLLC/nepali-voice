# How we tested the voice

## Twelve open Nepali voices, the same 147 sentences

25 December 2026. We gave our two voices and ten other open Nepali voices the same sentences, without digits or Latin letters, so this compares the voices and not their reading rules. Two speech recognisers wrote down what they heard. We counted the wrong letters. Spellings that sound the same in Nepali count as right.

| Voice | Size | [OmniASR](https://arxiv.org/abs/2511.09690): letters wrong (95% range) | Difference to our woman's voice | [Whisper large-v3](https://arxiv.org/abs/2212.04356): letters wrong (95% range) | Difference to our woman's voice |
|---|---|---|---|---|---|
| ngo-nepali-tts-v1, man | 2,500 MB | 3.6% (3.1 to 4.2) | -1.8 to -0.5 | 12.3% (11.4 to 13.4) | -4.3 to -1.9 |
| **Ours, woman** | 62 MB | 4.7% (4.0 to 5.5) |  | 15.4% (14.2 to 16.7) |  |
| ngo-nepali-tts-v1, woman | 2,500 MB | 4.7% (4.1 to 5.4) | -0.6 to +0.6 | 14.4% (13.2 to 15.6) | -2.1 to -0.1 |
| nepali_tts, rasa_Female | 159 MB | 5.0% (4.3 to 5.8) | -0.5 to +0.9 | 14.2% (13.1 to 15.3) | -2.5 to -0.1 |
| nepali_tts, ne_Male | 159 MB | 5.2% (4.6 to 6.0) | -0.2 to +1.2 | 14.8% (13.6 to 16.0) | -1.7 to +0.4 |
| nepali_tts, rasa_Male | 159 MB | 5.3% (4.6 to 6.1) | -0.2 to +1.3 | 14.9% (13.7 to 16.3) | -1.7 to +0.7 |
| **Ours, man** | 62 MB | 6.5% (5.6 to 7.5) | +0.9 to +2.7 | 14.5% (13.5 to 15.7) | -2.1 to +0.3 |
| Eka v9 | 442 MB | 7.8% (6.3 to 9.6) | +1.7 to +4.7 | 17.1% (15.6 to 18.7) | +0.2 to +3.3 |
| PAWP-TTS-1.5M | 6 MB | 8.6% (6.9 to 10.6) | +2.3 to +5.8 | 15.3% (13.9 to 17.0) | -1.8 to +1.9 |
| Piper, chitwan medium | 63 MB | 12.5% (10.9 to 14.3) | +6.3 to +9.4 | 27.2% (25.4 to 29.2) | +10.0 to +13.7 |
| sanoTTS, Nepali | 6 MB | 16.3% (14.1 to 18.9) | +9.6 to +14.0 | 29.2% (27.4 to 31.1) | +12.2 to +15.5 |
| Kala v0.2 | 78 MB | 16.5% (14.7 to 18.5) | +10.2 to +13.5 | 26.8% (25.5 to 28.3) | +9.9 to +12.9 |

A difference range that holds zero means no clear difference. Size is the files needed to speak.

**Our voice is not the most accurate open Nepali voice.**

- The man's voice of ngo-nepali-tts-v1 had fewer wrong letters with both recognisers. The difference is clear.
- The woman's voice of ngo-nepali-tts-v1 and rasa_Female of nepali_tts were level with our woman's voice for OmniASR and better for Whisper.
- The other two voices of nepali_tts were level with our woman's voice for both.
- PAWP-TTS was behind for OmniASR and level for Whisper.
- Eka, Piper chitwan, sanoTTS and Kala were behind for both.

Five of the models take less than 100 MB: ours, PAWP-TTS, sanoTTS, Piper and Kala. Among these, ours had the fewest wrong letters for OmniASR, and for Whisper it was level with PAWP-TTS. We made this grouping after we had seen the results, so it is weaker evidence.

- **Sentences:** [compare_sentences.tsv](compare_sentences.tsv). 47 from FLEURS (CC BY 4.0), chosen by the maker of nepali_tts for their own tests, and 100 drawn by chance from the Nepali part of Common Voice 17 (CC0). None is in the text we trained on.
- **What was heard:** [compare_heard.tsv](compare_heard.tsv), every sentence, every voice, both recognisers. Nothing is left out.
- **One take each**, with the settings the maker recommends and a fixed seed where chance plays a part. We ran the other voices ourselves; for Piper and sanoTTS we followed the published steps with our own code. Their makers may get better results.
- **May help ngo-nepali-tts:** it was also trained on Common Voice 22, so it may have met some of those 100 sentences before. On the FLEURS half alone, OmniASR shows no clear difference between its man's voice and our woman's, but Whisper still does.
- **The rule for a claim** was written down before the first result: "most accurate" only if our woman's voice came first with both recognisers and its lead over every other voice was clear of zero. It is not, so we don't claim it.
- **The limit of this test:** machines listened, not people. On real recordings of the two Rasa speakers OmniASR gets 3.6% of the letters wrong in ordinary sentences, so the best voices are close to what it can tell apart.

| Voice | Where | Version | Licence of the weights |
|---|---|---|---|
| ngo-nepali-tts-v1 | [Hugging Face](https://huggingface.co/nepalgetonline/ngo-nepali-tts-v1) | 1322988 | Apache 2.0 |
| nepali_tts | [Hugging Face](https://huggingface.co/paudelapil/nepali_tts) | f20d12a | CC BY 4.0 |
| Eka v9 | [Hugging Face](https://huggingface.co/ampixa/audio8-nepali) | 84a9e41 | Audio8 Community License |
| PAWP-TTS-1.5M | [Hugging Face](https://huggingface.co/Firoj112/pawp-tts-1.5m) | dfe0fd6 | CC BY 4.0 |
| sanoTTS, Nepali | [Hugging Face](https://huggingface.co/ampixa/sanoTTS) | 9e70cf1 | GPL 3.0 |
| Piper, chitwan medium | [Hugging Face](https://huggingface.co/rhasspy/piper-voices) | | see its model card |
| Kala v0.2 | [Hugging Face](https://huggingface.co/ampixa/real-nepali-v0.2-kala) | 45b7d30 | CC BY-SA 4.0 |

Count it again: `python evaluation/compare.py`

## Our own sentences, and numbers

This is our earlier test, with four voices and OmniASR alone.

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
