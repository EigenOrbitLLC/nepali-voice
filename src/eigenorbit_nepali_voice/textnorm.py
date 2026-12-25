"""Written Nepali -> spoken Nepali: numbers, dates, clock times, money, units, abbreviations, English words, symbols.

    from eigenorbit_nepali_voice.textnorm import normalize, sentences
    normalize("भेट 7:30 PM मा छ, रु. १,२५० लिएर आउनुहोस्।")
    -> 'भेट बेलुकी साढे सात बजे छ, एक हजार दुई सय पचास रुपैयाँ लिएर आउनुहोस्।'

Standard library only. No network. Never raises on any string. Our own code (EigenOrbit LLC), Apache-2.0.
The rules are made for running text as people type it
(digits glued to units, AM/PM, ISO dates, ranges, prices, markdown from a chat model)."""
from __future__ import annotations
import re, unicodedata
from functools import lru_cache

NP = ("शून्य एक दुई तीन चार पाँच छ सात आठ नौ दश एघार बाह्र तेह्र चौध पन्ध्र सोह्र सत्र अठार उन्नाइस बीस एक्काइस बाइस तेइस चौबीस "
      "पच्चीस छब्बीस सत्ताइस अट्ठाइस उनन्तीस तीस एकतीस बत्तीस तेत्तीस चौँतीस पैँतीस छत्तीस सैँतीस अठतीस उनन्चालीस चालीस एकचालीस "
      "बयालीस त्रिचालीस चवालीस पैँतालीस छयालीस सतचालीस अठचालीस उनन्चास पचास एकाउन्न बाउन्न त्रिपन्न चवन्न पचपन्न छपन्न सन्ताउन्न "
      "अन्ठाउन्न उनन्साठी साठी एकसट्ठी बयसट्ठी त्रिसट्ठी चौँसट्ठी पैँसट्ठी छयसट्ठी सतसट्ठी अठसट्ठी उनन्सत्तरी सत्तरी एकहत्तर बहत्तर त्रिहत्तर "
      "चौहत्तर पचहत्तर छयहत्तर सतहत्तर अठहत्तर उनासी असी एकासी बयासी त्रियासी चौरासी पचासी छयासी सतासी अठासी उनान्नब्बे नब्बे "
      "एकान्नब्बे बयान्नब्बे त्रियान्नब्बे चौरान्नब्बे पन्चान्नब्बे छयान्नब्बे सन्तान्नब्बे अन्ठान्नब्बे उनान्सय").split()
assert len(NP) == 100
SCALES = ((10**17, "शङ्ख"), (10**15, "पद्म"), (10**13, "नील"), (10**11, "खर्ब"), (10**9, "अर्ब"), (10**7, "करोड"), (10**5, "लाख"), (1000, "हजार"), (100, "सय"))
EN = ("जिरो वान टु थ्री फोर फाइभ सिक्स सेभेन एट नाइन टेन इलेभेन ट्वेल्भ थर्टिन फोर्टिन फिफ्टिन सिक्स्टिन सेभेन्टिन एटिन नाइन्टिन").split()
EN_TENS = {2: "ट्वेन्टी", 3: "थर्टी", 4: "फोर्टी", 5: "फिफ्टी", 6: "सिक्स्टी", 7: "सेभेन्टी", 8: "एटी", 9: "नाइन्टी"}
BS = "वैशाख जेठ असार साउन भदौ असोज कात्तिक मङ्सिर पुस माघ फागुन चैत".split()
AD = "जनवरी फेब्रुअरी मार्च अप्रिल मे जुन जुलाई अगस्ट सेप्टेम्बर अक्टोबर नोभेम्बर डिसेम्बर".split()
BS_FORMS = "वैशाख|बैशाख|बैसाख|जेठ|जेष्ठ|ज्येष्ठ|असार|आषाढ|साउन|श्रावण|भदौ|भाद्र|असोज|आश्विन|कात्तिक|कार्तिक|मङ्सिर|मंसिर|मंगसिर|पुस|पौष|माघ|फागुन|फाल्गुण|फाल्गुन|चैत्र|चैत"
AD_FORMS = "जनवरी|फेब्रुअरी|फेब्रुवरी|मार्च|अप्रिल|मे|जुन|जुलाई|अगस्ट|अगस्त|सेप्टेम्बर|सेप्टेम्वर|अक्टोबर|नोभेम्बर|डिसेम्बर"
MON = {m: i for i, ms in enumerate("jan january|feb february|mar march|apr april|may|jun june|jul july|aug august|sep sept september|oct october|nov november|dec december".split("|")) for m in ms.split()}
MONRX = r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"

def _month(w): return AD[MON[w[:3].lower()]]      # the first three letters decide: "Sepember" is September too

MK = "\ue000"                      # end of something we rewrote: a spaced case ending after it is attached
LET = r"\u0900-\u0963\u0970-\u097F"
NL, NR = r"(?<![\d.,:/\-\u0900-\u0963\u0970-\u097FA-Za-z])", r"(?!\d|[.,:/]\d)"
NUM = r"(?:\d{1,3}(?:,\d{2,3})+|\d+)"
ENDINGS = ("हरूलाई|हरूको|हरूका|हरूले|हरूमा|हरू|हरुलाई|हरुको|हरुले|हरुमा|हरु|सँगै|सँग|संग|सम्मको|सम्मका|सम्ममा|सम्मै|सम्म|देखिको|देखिका|देखि|बाटै|बाट|लाई|"
           "द्वारा|भन्दा|भित्र|तिरको|तिरै|तिर|पछिको|पछिका|पछि|अघिको|अघि|मै|मा|कै|को|का|की|ले|नै|मात्रै")
SCALE_W = "सय|हजार|लाख|करोड|अर्ब|अरब|खर्ब"
EN_SCALE = {"k": "हजार", "thousand": "हजार", "lakh": "लाख", "lakhs": "लाख", "lac": "लाख", "crore": "करोड", "crores": "करोड", "million": "मिलियन", "mn": "मिलियन", "billion": "बिलियन", "bn": "बिलियन", "trillion": "ट्रिलियन", "arab": "अर्ब", "kharab": "खर्ब"}

ABBR = {  # longest first at run time; a full stop that also ends the sentence is put back by the caller
 "प्रा.डा.": "प्राध्यापक डाक्टर", "उ.म.न.पा.": "उपमहानगरपालिका", "म.न.पा.": "महानगरपालिका", "का.म.न.पा.": "काठमाडौँ महानगरपालिका", "गा.पा.": "गाउँपालिका", "न.पा.": "नगरपालिका", "गा.वि.स.": "गाविस",
 "प्रा.लि.": "प्राइभेट लिमिटेड", "प्रा. लि.": "प्राइभेट लिमिटेड", "वि.सं.": "विक्रम संवत्", "वि. सं.": "विक्रम संवत्", "वि.स.": "विक्रम संवत्", "बि.सं.": "विक्रम संवत्", "ई.सं.": "इस्वी संवत्", "ई. सं.": "इस्वी संवत्", "इ.सं.": "इस्वी संवत्", "ई.पू.": "इसा पूर्व", "ने.सं.": "नेपाल संवत्",
 "व.कि.मि.": "वर्ग किलोमिटर", "कि.मि.": "किलोमिटर", "कि.मी.": "किलोमिटर", "से.मि.": "सेन्टिमिटर", "से.मी.": "सेन्टिमिटर", "मि.मि.": "मिलिमिटर", "मि.लि.": "मिलिलिटर", "के.जी.": "किलो", "कि.ग्रा.": "किलोग्राम", "मि.ग्रा.": "मिलिग्राम", "ग्रा.": "ग्राम",
 "डा.": "डाक्टर", "डॉ.": "डाक्टर", "प्रा.": "प्राध्यापक", "इ.": "इन्जिनियर", "ई.": "इन्जिनियर", "अधि.": "अधिवक्ता", "श्री.": "श्री", "सुश्री.": "सुश्री", "स्व.": "स्वर्गीय", "नं.": "नम्बर", "न.": "नम्बर", "पृ.": "पृष्ठ", "फो.नं.": "फोन नम्बर", "फोन नं.": "फोन नम्बर",
 "आ.व.": "आर्थिक वर्ष", "आ. व.": "आर्थिक वर्ष", "लि.": "लिमिटेड", "क्र.सं.": "क्रम सङ्ख्या", "मो.": "मोबाइल", "रा.प.": "राजपत्र", "सा.": "साझा",
 "ए.एम.": "AM", "पी.एम.": "PM", "पि.एम.": "PM"}
LATIN_ABBR = {"dr.": "डाक्टर", "mr.": "मिस्टर", "mrs.": "मिसेस", "ms.": "मिस", "prof.": "प्रोफेसर", "er.": "इन्जिनियर", "no.": "नम्बर", "etc.": "इत्यादि", "a/c": "एसी", "vs.": "भर्सेस", "vs": "भर्सेस", "e.g.": "जस्तै", "i.e.": "अर्थात्"}

U = {  # units after a number; keys are matched case-sensitively first, then in lower case
 "km/h": "किलोमिटर प्रतिघण्टा", "kmph": "किलोमिटर प्रतिघण्टा", "kph": "किलोमिटर प्रतिघण्टा", "km/s": "किलोमिटर प्रतिसेकेन्ड", "m/s": "मिटर प्रतिसेकेन्ड", "mph": "माइल प्रतिघण्टा",
 "km²": "वर्ग किलोमिटर", "km2": "वर्ग किलोमिटर", "sq km": "वर्ग किलोमिटर", "m²": "वर्ग मिटर", "sq ft": "वर्ग फिट", "sqft": "वर्ग फिट", "m³": "घन मिटर",
 "km": "किलोमिटर", "kms": "किलोमिटर", "m": "मिटर", "mtr": "मिटर", "meter": "मिटर", "meters": "मिटर", "metre": "मिटर", "metres": "मिटर", "cm": "सेन्टिमिटर", "mm": "मिलिमिटर", "ft": "फिट", "feet": "फिट", "inch": "इन्च", "inches": "इन्च", "mile": "माइल", "miles": "माइल",
 "kg": "किलो", "kgs": "किलो", "kilo": "किलो", "g": "ग्राम", "gm": "ग्राम", "gms": "ग्राम", "gram": "ग्राम", "grams": "ग्राम", "mg": "मिलिग्राम", "l": "लिटर", "L": "लिटर", "ltr": "लिटर", "litre": "लिटर", "liter": "लिटर", "litres": "लिटर", "liters": "लिटर", "ml": "मिलिलिटर", "mL": "मिलिलिटर",
 "°C": "डिग्री सेल्सियस", "° C": "डिग्री सेल्सियस", "℃": "डिग्री सेल्सियस", "°c": "डिग्री सेल्सियस", "°F": "डिग्री फरेनहाइट", "℉": "डिग्री फरेनहाइट", "°": "डिग्री", "%": "प्रतिशत", "℅": "प्रतिशत", "٪": "प्रतिशत", "percent": "प्रतिशत",
 "KB": "केबी", "MB": "एमबी", "GB": "जीबी", "TB": "टीबी", "kb": "केबी", "mb": "एमबी", "gb": "जीबी", "tb": "टीबी", "Mbps": "एमबीपीएस", "mbps": "एमबीपीएस", "Gbps": "जीबीपीएस", "Hz": "हर्ज", "kHz": "किलोहर्ज", "MHz": "मेगाहर्ज", "GHz": "गिगाहर्ज",
 "W": "वाट", "kW": "किलोवाट", "MW": "मेगावाट", "kWh": "युनिट", "V": "भोल्ट", "mAh": "एमएएच", "fps": "एफपीएस", "x": "गुणा", "X": "गुणा",
 "sec": "सेकेन्ड", "secs": "सेकेन्ड", "second": "सेकेन्ड", "seconds": "सेकेन्ड", "s": "सेकेन्ड", "min": "मिनेट", "mins": "मिनेट", "minute": "मिनेट", "minutes": "मिनेट", "hr": "घण्टा", "hrs": "घण्टा", "hour": "घण्टा", "hours": "घण्टा", "h": "घण्टा", "day": "दिन", "days": "दिन", "rupee": "रुपैयाँ", "rupees": "रुपैयाँ", "dollar": "डलर", "dollars": "डलर", "paisa": "पैसा", "cent": "सेन्ट", "cents": "सेन्ट", "euro": "युरो", "euros": "युरो", "pound": "पाउन्ड", "pounds": "पाउन्ड", "times": "पटक", "people": "जना", "week": "हप्ता", "weeks": "हप्ता", "month": "महिना", "months": "महिना", "year": "वर्ष", "years": "वर्ष"}
URX = "(?:" + "|".join(re.escape(k) for k in sorted(U, key=len, reverse=True)) + ")"
HALF_OK = "किलो|किलोग्राम|केजी|लिटर|घण्टा|घन्टा|कप|दिन|हप्ता|महिना|वर्ष|साल|लाख|करोड|अर्ब|हजार|सय|मिटर|किलोमिटर|फिट|इन्च|गुणा|चम्चा|गिलास|रोपनी|आना|तोला|माना|पाथी|मिनेट"

def card(n: int) -> str:
    """23 -> तेइस; 29164578 -> दुई करोड एकान्नब्बे लाख चौँसट्ठी हजार पाँच सय अठहत्तर"""
    if n < 0: return "माइनस " + card(-n)
    if n < 100: return NP[n]
    if n >= 10**19: return digits(str(n))
    out = []
    for v, w in SCALES:
        q, n = divmod(n, v)
        if q: out.append((NP[q] if q < 100 else card(q)) + " " + w)
    if n: out.append(NP[n])
    return " ".join(out)

def digits(s: str, group=True) -> str:
    """Digit by digit; long codes get a short pause so that a listener can write them down."""
    d = [NP[int(c)] for c in s if c.isdigit()]; n = len(d)
    if not group or n < 6: return " ".join(d)
    cut = {6: (3,), 7: (3,), 8: (4,), 9: (3, 6), 10: (4, 7)}.get(n) or tuple(range(4, n - 1, 4)); out = []; a = 0
    for b in (*cut, n): out.append(" ".join(d[a:b])); a = b
    return ", ".join(out)

def ordinal(n: int) -> str:
    x = {1: "पहिलो", 2: "दोस्रो", 3: "तेस्रो", 4: "चौथो", 6: "छैटौँ", 9: "नवौँ"}.get(n)
    if x: return x
    w = card(n) if n != 100 else "सय"
    return w + ("औँ" if w[-1] in "ािीुूेैोौ" else "ौँ")

def year(y: int) -> str:
    if 1100 <= y <= 1999: return NP[y // 100] + " सय" + ("" if y % 100 == 0 else " " + NP[y % 100])
    return card(y)

def en_num(s: str) -> str:
    """Digits glued to Latin letters are said in English: 5G, A4, MP3, COVID-19, 4K, F-16."""
    n = int(s)
    if s[0] == "0" and len(s) > 1 or len(s) > 4: return " ".join(EN[int(c)] for c in s)
    if n < 20: return EN[n]
    if n < 100: return EN_TENS[n // 10] + ("" if n % 10 == 0 else " " + EN[n % 10])
    if n % 100 == 0 and n < 1000: return EN[n // 100] + " हन्ड्रेड"
    if n < 1000: return EN[n // 100] + " " + (("ओ " + EN[n % 100]) if n % 100 < 10 else en_num(str(n % 100)))
    return en_num(s[:2]) + " " + (en_num(s[2:]) if s[2:] != "00" else "हन्ड्रेड")

def _int(s): return int(s.replace(",", ""))
def _ok_group(s): return "," not in s or re.fullmatch(r"\d{1,2}(?:,\d{2})*,\d{3}|\d{1,3}(?:,\d{3})+", s) is not None

def number(s: str, half: bool = False) -> str:
    """'1,250' '3.2' '-5' '007' -> words. half=True lets 2.5 be अढाई, 3.5 साढे तीन."""
    neg = ""
    if s[:1] in "-−–": neg, s = "माइनस ", s[1:]
    a, _, b = s.partition(".")
    if not _ok_group(a): return neg + ", ".join(number(x) for x in a.split(",") if x) + ((" दशमलव " + digits(b, False)) if b else "")
    raw = a.replace(",", "") or "0"
    if b and not b.strip("0") and len(b) > 0: b = "" if half or len(b) > 1 else b
    if b:
        if half and b == "5": return neg + {"0": "आधा", "1": "डेढ", "2": "अढाई"}.get(str(int(raw)), "साढे " + card(int(raw)))
        return neg + card(int(raw)) + " दशमलव " + digits(b, False)
    if len(raw) > 1 and raw[0] == "0" and "," not in a: return neg + digits(raw)
    if len(raw) >= 11 and "," not in a: return neg + digits(raw)
    return neg + card(int(raw))

FR = {(1, 2): "आधा", (1, 4): "एक चौथाइ", (3, 4): "तीन चौथाइ", (1, 3): "एक तिहाइ", (2, 3): "दुई तिहाइ"}
def fraction(a, b, whole=0):
    if whole:
        if (a, b) == (1, 2): return {1: "डेढ", 2: "अढाई"}.get(whole, "साढे " + card(whole))
        if (a, b) == (1, 4): return "सवा " + card(whole)
        if (a, b) == (3, 4): return "पौने " + card(whole + 1)
        return card(whole) + " " + fraction(a, b)
    return FR.get((a, b)) or f"{card(a)} बटा {card(b)}"

DAYPART = "बिहान|बिहानै|बिहानको|दिउँसो|दिउँसोको|साँझ|साँझको|बेलुका|बेलुकी|बेलुकाको|राति|रातको|राती|मध्यान्ह|मध्यरात|सबेरै|भोलिपल्ट बिहान"
def _part(h24):
    return "राति" if h24 < 4 or h24 >= 20 else "बिहान" if h24 < 12 else "दिउँसो" if h24 < 16 else "बेलुकी"

def clock(h, m, ap="", end="", said_part=False, bare=False):
    """7:30 PM -> बेलुकी साढे सात बजे. `end` is a case ending or a following बजे word."""
    ap = ap.lower().replace(".", "").replace(" ", ""); pre = ""
    if ap == "pm" and h < 12: h += 12
    if ap == "am" and h == 12: h = 0
    if (ap or h > 12 or h == 0) and not said_part: pre = _part(h % 24) + " "
    h = h % 24; h12 = h % 12 or 12
    if m == 0: s = NP[h12] + " बजे"
    elif m == 15: s = f"सवा {NP[h12]} बजे"
    elif m == 30: s = {1: "डेढ", 2: "अढाई"}.get(h12, "साढे " + NP[h12]) + " बजे"
    elif m == 45: s = f"पौने {NP[h12 % 12 + 1]} बजे"
    else: s = f"{NP[h12]} बजेर {NP[m]} मिनेट"; return pre + s + ("मा" if end in ("", "मा") and not bare else end)
    return pre + s + ("" if end == "मा" else end)

# ---------------------------------------------------------------- cleaning
_EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u20E3\U000E0000-\U000E007F]")
def clean(t: str) -> str:
    t = unicodedata.normalize("NFC", t).translate({0x0966 + i: str(i) for i in range(10)})
    t = t.translate({0xA0: " ", 0x202F: " ", 0x2009: " ", 0x200B: "", 0xFEFF: "", 0x130: "I", 0x131: "i", 0x17F: "s", 0xAD: "", 0x2060: "", 0x2212: "-", 0x2010: "-", 0x2011: "-", 0x2012: "-", 0x2044: "/", 0x0964: "।", 0x0965: "।"})
    t = "".join(c for c in t if c in "\n\t" or unicodedata.category(c) not in ("Cc", "Co", "Cs", "Cn"))
    t = re.sub(r"\d[\d,]{599,}", lambda m: digits(m[0]), t)                                    # longer than Python turns into a number
    t = re.sub(r"```.*?```", " ", t, flags=re.S); t = re.sub(r"!?\[([^\]\n]*)\]\([^)\n]*\)", r"\1", t)          # code blocks, links
    t = re.sub(r"^\s{0,3}#{1,6}\s+", "", t, flags=re.M); t = re.sub(r"(\*\*|__|~~|`)", "", t); t = re.sub(r"(?<![\w*])\*(\S[^*\n]*\S|\S)\*(?![\w*])", r"\1", t)
    t = re.sub(r"^\s*(?:[-*•▪◦‣·]|–)\s+", "", t, flags=re.M); t = re.sub(r"^\s*(\d{1,2})[.)]\s+", lambda m: card(int(m[1])) + ", ", t, flags=re.M)   # bullets, numbered lists
    t = _EMOJI.sub(" ", t); t = t.replace("ॐ", "ओम्")
    for a, b in (("½", "1/2"), ("¼", "1/4"), ("¾", "3/4"), ("⅓", "1/3"), ("⅔", "2/3")): t = re.sub(rf"(\d)\s*{a}", rf"\1 {b}", t).replace(a, b)
    t = re.sub(rf"([{LET}])[|]", r"\1।", t); t = re.sub(r"\s[|]\s*", "। ", t)
    t = re.sub(rf"(?<![{LET}])(दु|नि|पुन|अन्त|प्रात|अध|अत|मन|तप|यश|बहि|चतु|छन्द|शिर|वय|रज|तेज):(?=[\u0915-\u0939])", r"\1ः", t)                 # दु:ख typed with a colon
    t = re.sub(r"(पुन|अत|क्रमश|स्वत|प्राय|विशेषत|मुख्यत|सामान्यत|अन्तत|मूलत|वस्तुत|सम्भवत):(?=\s)", r"\1ः", t)
    t = re.sub(rf"([^\s।?!,;:.\-–—])[ \t]*\n+", r"\1। ", t); return re.sub(r"\s+", " ", t).strip()

# ---------------------------------------------------------------- rules on digits
def _tail(end): return (end or "") + ("" if end else MK)
def _r(rx, flags=re.I): return re.compile(rx, flags)
AP = r"(a\.?\s?m\.?|p\.?\s?m\.?)(?![A-Za-z])"
CODEW = r"(?:OTP|PIN|CVV|code|password|passcode|ID|ओटीपी|ओ\.टी\.पी\.|पिन|कोड|पासवर्ड|आईडी|आइडी|खाता नम्बर|खाता नं\.?|account number|account no\.?|a/c|फोन नम्बर|फोन नं\.?|मोबाइल नम्बर|कोठा नम्बर|कोठा नं\.?|room number|room no\.?|ट्र्याकिङ नम्बर|नागरिकता नम्बर|नागरिकता नं\.?|दर्ता नम्बर)"
CUR = {"रु": "रुपैयाँ", "रू": "रुपैयाँ", "rs": "रुपैयाँ", "npr": "रुपैयाँ", "nrs": "रुपैयाँ", "रुपैयाँ": "रुपैयाँ", "रुपियाँ": "रुपैयाँ", "₹": "भारतीय रुपैयाँ", "inr": "भारतीय रुपैयाँ", "irs": "भारतीय रुपैयाँ", "भारु": "भारतीय रुपैयाँ", "$": "डलर", "us$": "डलर", "usd": "डलर", "€": "युरो", "eur": "युरो", "£": "पाउन्ड", "gbp": "पाउन्ड", "¥": "येन", "jpy": "येन", "aud": "अस्ट्रेलियन डलर", "₨": "रुपैयाँ"}
CURRX = r"(रुपैयाँ|रुपियाँ|भारु|रु|रू|nrs|irs|rs|npr|inr|us\$|usd|eur|gbp|jpy|aud|\$|₹|€|£|¥|₨)"
SUB = {"रुपैयाँ": "पैसा", "भारतीय रुपैयाँ": "पैसा", "डलर": "सेन्ट", "अस्ट्रेलियन डलर": "सेन्ट", "युरो": "सेन्ट", "पाउन्ड": "पेन्स"}

def _scale(w): return EN_SCALE.get(w.lower(), w.replace("अरब", "अर्ब")) if w else ""
def amount(n, scale, cur):
    a, _, b = n.partition("."); c = CUR[cur.lower().rstrip(".")]
    if scale: return f"{number(n, True)} {_scale(scale)} {c}"
    if b and len(b) <= 2 and c in SUB:
        p = int((b + "0")[:2]); r = _int(a) if a else 0
        if not p: return f"{number(a)} {c}"
        return (f"{card(r)} {c} " if r else "") + f"{NP[p]} {SUB[c]}"
    return f"{number(n)} {c}"

def _range(a, b, half=False):
    """8-12 -> आठदेखि बाह्र; 2-3 -> दुई तीन, the way small guesses are said."""
    x, y = number(a, half), number(b, half); fa, fb = float(a.replace(",", "")), float(b.replace(",", ""))
    if "." not in a + b and "," not in a + b and _int(b) == _int(a) + 1 and _int(b) <= 10: return f"{x} {y}"
    return f"{x}देखि {y}" if fb > fa else f"{x} {y}"

def _date(y, m, d, era=""):
    """Numeric date. Years 2040-2199 are Bikram Sambat, earlier ones AD, unless an era is written."""
    bs = era == "bs" or (era != "ad" and y >= 2040)
    if not (1 <= m <= 12 and 1 <= d <= (32 if bs else 31)): return None
    return f"{year(y)} साल {BS[m-1]} {NP[d]} गते" if bs else f"{year(y)} {AD[m-1]} {NP[d]} तारिख"
def _date_sub(era, y, m, d, end, raw):
    e = "bs" if era and re.search(r"वि|बि|B", era) else "ad" if era else ""; s = _date(int(y), int(m), int(d), e)
    if not s: return raw
    pre = {"bs": "विक्रम संवत् ", "ad": "सन् "}.get(e, ""); end = end or ""
    return pre + s + ("" if end == "मा" and s.endswith("गते") else end) + MK

END = rf"(?:\s*-?({ENDINGS})(?![{LET}]))?"
ERA = r"((?:वि\.?\s?सं?\.?|बि\.?\s?सं\.?|ई\.?\s?सं\.?|इ\.?\s?सं\.?|B\.?S\.?|A\.?D\.?|सन्|विक्रम संवत्|इस्वी संवत्)\s*)?"
BAJE = r"(?:\s*(बजे|बज्यो|बजेर|बज्न|बज्दा)(?:\s*(" + ENDINGS + rf")(?![{LET}]))?)?"

def _time(m):
    pre, h, mi, sec, ap, baje, e1, e2 = m["pre"] or "", int(m["h"]), int(m["m"]), m["s"], m["ap"] or "", m["b"] or "", m["e1"] or "", m["e2"] or ""
    if h > 24: return m[0]
    if sec and not ap and not baje: return pre + " ".join(x for x in ((card(h) + " घण्टा") if h else "", (NP[mi] + " मिनेट") if mi else "", (NP[int(sec)] + " सेकेन्ड") if int(sec) else "") if x) + (e2 or "") + MK
    end = e1 or e2; bare = False
    if baje in ("बज्यो", "बज्न", "बज्दा", "बजेर"):
        s = clock(h, mi, ap, "", bool(pre), True); s = s[:-3] + baje if s.endswith("बजे") else s + (" भयो" if baje == "बज्यो" else "")
        return pre + s + MK
    return pre + clock(h, mi, ap, end, bool(pre), bare) + MK

def _rules():
    R = []
    add = lambda rx, fn, fl=re.I: R.append((re.compile(rx, fl), fn))
    P = rf"(?P<pre>(?:{DAYPART})\s*)?"; T = r"(?P<h>\d{1,2}):(?P<m>[0-5]\d)(?::(?P<s>[0-5]\d))?"
    # phone numbers
    add(r"\+(\d{1,3})[\s\-]?((?:\d[\s\-]?){7,11}\d)(?!\d)", lambda m: "प्लस " + digits(m[1]) + ", " + digits(re.sub(r"\D", "", m[2])) + MK)
    add(r"(?<![\d.,/:\-])(0\d{1,2})-(\d{5,8})(?![\d\-])", lambda m: digits(m[1]) + ", " + digits(m[2]) + MK)
    add(r"(?<![\d.,/:])(9[678]\d{8}|9[678]\d?[\s\-]\d{3,4}[\s\-]?\d{3,4}|9[678]\d[\s\-]\d{7})(?![\d\-]|[.,]\d)", lambda m: digits(re.sub(r"\D", "", m[1])) + MK if len(re.sub(r"\D", "", m[1])) == 10 else m[0])
    add(rf"({CODEW})(\s*(?:is|छ|हो|:|-|–|नम्बर|नं\.?|no\.?|number)?\s*)(\d[\d\s\-]{{1,18}}\d|\d)(?![\d.,:/%°]|\s*(?:{URX}|वटा|जना|पटक)(?![A-Za-z{LET}]))",
        lambda m: m[1] + (m[2].replace(":", " ").replace("-", " ").replace("–", " ") or " ") + digits(re.sub(r"\D", "", m[3])) + MK)
    # dates
    add(rf"{ERA}(?<![\d/\-.])(\d{{4}})[-/.](\d{{1,2}})[-/.](\d{{1,2}})(?![\d/\-]|\.\d)(?:\s*(?:गते|तारिख))?{END}", lambda m: _date_sub(m[1], m[2], m[3], m[4], m[5], m[0]))
    add(rf"(?<![\d/\-.])(\d{{1,2}})[-/.](\d{{1,2}})[-/.](\d{{4}})(?![\d/\-]|\.\d)(?:\s*(?:गते|तारिख))?{END}",
        lambda m: _date_sub("", m[3], *((m[2], m[1]) if int(m[2]) <= 12 else (m[1], m[2])), m[4], m[0]))
    add(r"(?<![\d/\-.])((?:19|20)\d\d)/(\d\d)(?![\d/])", lambda m: year(int(m[1])) + " " + NP[int(m[2])] + MK if (int(m[1]) + 1) % 100 == int(m[2]) else m[0])
    add(rf"(?<![A-Za-z]){MONRX}\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?(?:,?\s+(\d{{4}}))?(?![\d:]|[.,]\d)(?:\s*तारिख)?{END}",
        lambda m: ((year(int(m[3])) + " ") if m[3] else "") + f"{_month(m[1])} {NP[int(m[2])]} तारिख" + (m[4] or "") + MK if 1 <= int(m[2]) <= 31 else m[0])
    add(rf"(?<![\d.,:/])(\d{{1,2}})(?:st|nd|rd|th)?\s+(?:of\s+)?{MONRX}(?![A-Za-z])\.?(?:,?\s+(\d{{4}}))?(?![\d:]|[.,]\d)(?:\s*तारिख)?{END}",
        lambda m: ((year(int(m[3])) + " ") if m[3] else "") + f"{_month(m[2])} {NP[int(m[1])]} तारिख" + (m[4] or "") + MK if 1 <= int(m[1]) <= 31 else m[0])
    add(rf"(?<![A-Za-z]){MONRX}\.?\s+(\d{{4}})(?!\d)", lambda m: f"{year(int(m[2]))} {_month(m[1])}" + MK)
    add(rf"(?<![{LET}])({BS_FORMS})\s+(\d{{1,2}})(?![\d:]|[.,/-]\d|\s*(?:गते|देखि \d|वटा|जना|दिन|घण्टा|बजे)){END}", lambda m: f"{m[1]} {NP[int(m[2])]} गते" + ("" if m[3] == "मा" else m[3] or "") + MK if 1 <= int(m[2]) <= 32 else m[0])
    add(rf"(?<![{LET}])({AD_FORMS})\s+(\d{{1,2}})(?![\d:]|[.,/-]\d|\s*(?:तारिख|गते|वटा|जना|दिन|घण्टा|बजे)){END}", lambda m: f"{m[1]} {NP[int(m[2])]} तारिख" + (m[3] or "") + MK if 1 <= int(m[2]) <= 31 else m[0])
    add(r"[+](\d{1,2}):(\d\d)(?!\d)", lambda m: f" प्लस {card(int(m[1]))} {card(int(m[2]))}" + MK)
    # clock ranges, then single times
    H = r"(\d{1,2})(?::([0-5]\d))?"
    def trange(m):
        g = m.groups(); p1, h1, m1, a1, b1, p2, h2, m2, a2, bj, end = g[0] or "", int(g[1]), g[2], g[3] or "", g[4], g[5] or "", int(g[6]), g[7], g[8] or "", g[9], g[10] or ""
        if h1 > 24 or h2 > 24 or not (m1 or m2 or a1 or a2 or bj): return m[0]
        if not (m1 or m2 or a1 or a2): return f"{p1}{NP[h1]}{' बजे' if b1 else ''}देखि {p2}{NP[h2]} बजे{end or ''}" + MK
        a1 = a1 or (a2 if a2 and (h1 % 12) <= (h2 % 12) else "am" if a2.lower().startswith("p") else a2)
        c1 = clock(h1, int(m1 or 0), a1, "देखि", bool(p1), True); c2 = clock(h2, int(m2 or 0), a2, "सम्म" if end in ("", "मा", "सम्म") else "सम्म" + end, bool(p2), True)
        if c1.split(" ")[0] == c2.split(" ")[0] and c1.split(" ")[0] in DAYPART.split("|"): c2 = c2.split(" ", 1)[1]
        return p1 + c1 + " " + p2 + c2 + MK
    add(rf"((?:{DAYPART})\s+)?(?<![\d.,:/]){H}(?:\s*{AP})?\s*(?:(बजे)\s*)?(?:-|–|—|to(?![A-Za-z])|देखि)\s*((?:{DAYPART})\s+)?{H}(?![\d:]|[.,/]\d)(?:\s*{AP})?(?:\s*(बजे))?(?:\s*({ENDINGS})(?![{LET}]))?", trange)
    add(rf"{P}(?<![\d.,:/]){T}(?![\d:]|\.\d)(?:\s*(?P<ap>{AP}))?(?:\s*(?P<b>बजे|बज्यो|बजेर|बज्न|बज्दा)(?:\s*(?P<e1>{ENDINGS})(?![{LET}]))?)?(?:\s*-?(?P<e2>{ENDINGS})(?![{LET}]))?", _time)
    add(rf"((?:{DAYPART})\s*)?(?<![\d.,:/])(\d{{1,2}})\s*{AP}(?:\s*बजे)?{END}", lambda m: (m[1] or "") + clock(int(m[2]), 0, m[3], m[4] or "", bool(m[1])) + MK if int(m[2]) <= 12 else m[0])
    add(r"(?<![\d.,:/])(\d{1,3}):(\d{1,3})(?![\d:]|\.\d)", lambda m: f"{card(int(m[1]))} अनुपात {card(int(m[2]))}" + MK)
    add(r"(?<![\d.,:/])((?:1[1-9]|20|21)\d\d)\s?[-–]\s?((?:1[1-9]|20|21)\d\d)(?![\d,]|[.:/]\d)", lambda m: f"{year(int(m[1]))}देखि {year(int(m[2]))}" + MK)
    add(r"(?<![\d.,:/])50[/-]50(?!\d)", lambda m: "फिफ्टी फिफ्टी" + MK)
    add(r"(?<![\d.,:/])24\s?[/xX×]\s?7(?![\dA-Za-z])", lambda m: "चौबीसै घण्टा" + MK)
    add(rf"(?<![\d.,:/])(\d{{1,3}})\s?सै(?![{LET}])", lambda m: re.sub("[ािी]$", "", card(int(m[1]))) + "ै")
    add(r"(?<![\d.,:/A-Za-z])(\d{1,3})\s?h(?:rs?)?\s?(\d{1,2})\s?m(?:ins?)?(?![A-Za-z\d])", lambda m: f"{card(int(m[1]))} घण्टा {card(int(m[2]))} मिनेट" + MK)
    LEN = "उचाइ|लामो|लम्बाइ|चौडा|अग्लो|गहिरो|गहिराइ|दौड|टाढा|दूरी|मुनि|माथि"
    add(rf"(?<![\d.,:/])({NUM}(?:\.\d+)?)\s*मि\.(?=\s|$|[,।)])", lambda m: number(m[1], True) + (" मिटर" if _int(m[1].split(".")[0]) > 60 or re.search(LEN, re.split(r"[,।]", m.string[:m.start()])[-1][-25:] + re.split(r"[,।]", m.string[m.end():])[0][:25]) else " मिनेट") + MK)
    add(rf"(?<![\d.,:/])({NUM}(?:\.\d+)?)\s*से\.(?=\s|$|[,।)])", lambda m: number(m[1], True) + " सेकेन्ड" + MK)
    # money
    SC = rf"(?:\s*({SCALE_W}|thousand|lakhs?|lac|crores?|million|mn|billion|bn|trillion|arab|kharab|k)(?=(?:{ENDINGS})?(?![A-Za-z{LET}])))?"
    DUP = r"(?:\s*/-)?(?:\s*(?:रुपैयाँ|रुपियाँ|डलर|मात्र रुपैयाँ|rupees|dollars)(?![\u0900-\u0963A-Za-z]))?"
    add(rf"(?<![A-Za-z{LET}]){CURRX}\.?\s*({NUM}(?:\.\d+)?)\s*[-–]\s*(?:{CURRX}\.?\s*)?({NUM}(?:\.\d+)?)(?![\d,.]*\d){SC}{DUP}", lambda m: _range(m[2], m[4]) + (" " + _scale(m[5]) if m[5] else "") + " " + CUR[m[1].lower()] + MK)
    add(rf"(?<![A-Za-z{LET}]){CURRX}\.?\s*(-?)({NUM}(?:\.\d+)?)(?![\d]|,\d){SC}{DUP}", lambda m: ("माइनस " if m[2] else "") + amount(m[3], m[4], m[1]) + MK)
    PER = r"(?:\s*/\s*(?=(?:कि|के|लि|ग्रा|kg|g|l|ltr|litre|km|दिन|महिना|घण्टा|जना|वटा|व्यक्ति|day|month|hour|person)(?![a-z])))"
    R[-1] = (re.compile(R[-1][0].pattern + f"({PER})?", re.I), lambda m: ("माइनस " if m[2] else "") + amount(m[3], m[4], m[1]) + (" प्रति " if m[5] else MK))
    add(rf"{NL}({NUM}(?:\.\d+)?){SC}\s*(?:{CURRX}\.?(?![A-Za-z{LET}])|/-)", lambda m: amount(m[1], m[2], m[3] or "रु") + MK)
    # arithmetic
    OP = {"+": "जोड", "-": "घटाउ", "–": "घटाउ", "×": "गुणा", "x": "गुणा", "X": "गुणा", "*": "गुणा", "÷": "भाग", "/": "भाग", "=": "बराबर"}
    def arith(m):
        out = [];
        for tk in re.findall(rf"{NUM}(?:\.\d+)?|[+\-–×xX*÷/=?]", m[0]): out.append("कति" if tk == "?" else OP[tk] if tk in OP else number(tk))
        return " ".join(out) + ("?" if m[0].rstrip().endswith("?") else "") + MK
    add(rf"{NL}{NUM}(?:\.\d+)?(?:\s*[+\-–×xX*÷/]\s*{NUM}(?:\.\d+)?)+\s*=\s*(?:-?{NUM}(?:\.\d+)?|\?)?", arith)
    add(rf"{NL}{NUM}(?:\.\d+)?(?:\s*[+×÷*]\s*{NUM}(?:\.\d+)?)+", arith)
    # blood pressure (120/80), and "2/3 दिन" meaning two or three days
    add(r"((?<![A-Za-z])(?:B\.?P\.?|blood\s+pressure)|रक्तचाप|ब्लड\s?प्रेसर|प्रेसर)(\s*(?::|is|अहिले|हाल)?\s*)(\d{2,3})\s?/\s?(\d{2,3})(?![\d/]|[.,]\d)", lambda m: m[1] + (m[2].replace(":", " ") or " ") + card(int(m[3])) + " बाइ " + card(int(m[4])) + MK)
    add(r"(?<![\d.,:/\-])([2-8])/([3-9])(?=\s*(?:दिन|जना|घण्टा|घन्टा|मिनेट|हप्ता|महिना|वर्ष|बर्ष|पटक|चोटि|वटा|ओटा|जोडी|days?|hours?|minutes?|weeks?|months?|years?|people|times)(?![A-Za-z]))", lambda m: card(int(m[1])) + " " + card(int(m[2])) + MK if int(m[2]) == int(m[1]) + 1 else m[0])
    # fractions
    add(r"(?<![\d.,:/\-])(?:(\d{1,3})\s+)?(\d{1,2})/(\d{1,3})(?![\d/]|[.,]\d)", lambda m: fraction(int(m[2]), int(m[3]), int(m[1] or 0)) + MK if int(m[3]) else m[0])
    add(r"(?<![\d.,:/\-])(\d+\.\d+)/(\d{1,3})(?![\d/]|[.,]\d)", lambda m: number(m[1]) + " बटा " + number(m[2]) + MK)
    # versions, addresses with dots
    add(r"(?<![A-Za-z\d.])v\.?\s?(\d+(?:\.\d+)+)", lambda m: "भर्सन " + " दशमलव ".join(card(int(x)) for x in m[1].split(".")[:2]) + MK)
    add(r"(?<![\d.])(\d+(?:\.\d+){2,})(?!\d)", lambda m: " डट ".join(card(int(x)) for x in m[1].split(".")) + MK)
    # ordinals
    add(rf"(?<![\d.,])(\d+)\s?(?:लो|ला|ली|रो|रा|री|थो|था|थी|ठौँ|ठौं|औँ|औं|ौँ|ौं)(?=$|[^{LET}]|{ENDINGS})", _ordn)
    add(r"(?<![\d.,A-Za-z])(\d+)(?:st|nd|rd|th)(?![A-Za-z])", lambda m: ordinal(int(m[1])) + MK)
    # numbers with units
    N1 = rf"(?<![\d.,:/A-Za-z])((?:(?<![\w{LET}])[-−])?{NUM}(?:\.\d+)?)"
    add(rf"(?<![\d.,:/A-Za-z])({NUM}(?:\.\d+)?)\s*[-–]\s*({NUM}(?:\.\d+)?)\s*({URX})(?![A-Za-z{LET}])", lambda m: _range(m[1], m[2], re.fullmatch(HALF_OK, _unit(m[3])) is not None) + " " + _unit(m[3]) + MK)
    add(rf"{N1}(\s*)({URX})(?![A-Za-z\d])", lambda m: _with_unit(m[1], m[3], m[2], m[0]))
    add(r"(?<![\d.,A-Za-z])([248])K(?![A-Za-z\d])", lambda m: f"{en_num(m[1])} K" + MK, 0)
    add(rf"{N1}\s*(k|thousand|lakhs?|lac|crores?|million|mn|billion|bn|trillion|arab|kharab)(?![A-Za-z])", lambda m: number(m[1], True) + " " + _scale(m[2]) + MK)
    add(rf"(?<![\d.,:/A-Za-z])({NUM}(?:\.\d+)?)\s?[-–]\s?({NUM}(?:\.\d+)?)(?![\d,.]*\d)(?=(\s*(?:{HALF_OK}))?)", lambda m: _range(m[1], m[2], bool(m[3])) + MK)
    # glued letters and digits
    add(r"(?<![A-Za-z\d])([A-Za-z]{1,8})-?(\d{1,4})(?![\d.,]\d|\d)([A-Za-z]{0,3})(?![A-Za-z])", lambda m: f"{m[1]} {en_num(m[2])}" + (f" {m[3]}" if m[3] else "") + MK)
    add(r"(?<![\d.,A-Za-z])(\d{1,4})([A-Za-z]{1,4})(?![A-Za-z\d])", lambda m: f"{en_num(m[1])} {m[2]}" + MK)
    # years, then every number that is left
    add(rf"(सन्|संवत्|साल)\s*(\d{{4}})(?![\d,]|\.\d)", lambda m: m[1] + " " + year(int(m[2])) + MK)
    add(rf"{NL}(1[1-9]\d\d)(?!\d|[.,:/]\d)(?=\s*(?:साल|को दशक|का दशक|{ENDINGS})(?![{LET}])|\s*साल)", lambda m: year(int(m[1])) + MK)
    add(rf"(?<![\d.,:/A-Za-z])({NUM}(?:\.\d+)?)(?=\s*(?:{HALF_OK}))", lambda m: number(m[1], True) + MK)
    add(rf"#\s?(\d+)", lambda m: "नम्बर " + card(int(m[1])) + MK)
    add(rf"(?:(?<=\s)|^|(?<=[(]))[-−](\d[\d,]*(?:\.\d+)?)", lambda m: number("-" + m[1].rstrip(",")) + ("," if m[1].endswith(",") else "") + MK)
    add(rf"({NUM}\.\d+)", lambda m: number(m[1]) + MK)
    add(r"(?<![A-Za-z\d/])(km/h|km/hr|kmph|m/s|mph)(?![A-Za-z/])", lambda m: _unit(m[1]) + MK)      # a unit with no number before it
    add(rf"({NUM})", lambda m: number(m[1]) + MK)
    return R

def _ordn(m):
    n = int(m[1]); s = ordinal(n); t = m[0][-1]
    if n <= 4 and re.search(r"[लरथ]ी$", m[0]): s = s[:-1] + "ी"
    if n <= 4 and re.search(r"[लरथ]ा$", m[0]): s = s[:-1] + "ा"
    return s + MK
def _unit(u): return U.get(u) or U.get(u.lower()) or u
def _with_unit(n, u, sp, raw):
    if u in ("G", "D") or (u == "X" and sp): return raw
    w = _unit(u); half = re.fullmatch(HALF_OK, w) is not None
    return number(n, half) + (" " if w else "") + w + MK

RULES = None
_AB = None
def _abbr(t):
    global _AB
    if _AB is None: _AB = re.compile(rf"(?<![{LET}.\u200c\u200d])(" + "|".join(re.escape(k) for k in sorted(ABBR, key=len, reverse=True)) + r")(?=(\s*)(.?))")
    def f(m):
        w = ABBR[m[1]]; nxt = m[3]; end = m.end() == len(t)
        single = m[1].count(".") == 1
        if m[1] in ("लि.",) and re.search(r"\d\s*$", t[:m.start()]): w = "लिटर"
        if m[1] in ("इ.", "ई.", "न.", "सा.", "मो.", "अधि.") and (not nxt or not (nxt.isdigit() or "\u0900" <= nxt <= "\u097F") or not m[2]): return m[0]
        if m[2] and re.match(rf"\s+(?:{ENDINGS})(?![{LET}])", t[m.end():]): return w + MK
        return w + ("।" if end and single is False else "" if nxt in (")", ",", "।", "?", "!", "-", "/") else "" if m[2] else " " if nxt and not re.match(rf"(?:{ENDINGS})(?![{LET}])", t[m.end():]) else "")
    t = _AB.sub(f, t)
    t = re.sub(rf"(?<![{LET}.])((?:[{LET}]{{1,4}}\.){{2,}}[{LET}]{{0,4}})", lambda m: m[1].replace(".", ""), t)             # एस.एल.सी. -> एसएलसी
    t = re.sub(r"(?<![A-Za-z.])((?:[A-Za-z]\.){2,})(?![A-Za-z])", lambda m: m[1].replace(".", "") if m[1].lower() not in ("a.m.", "p.m.", "e.g.", "i.e.", "b.s.", "a.d.") else m[1], t)
    return re.sub(r"(?<![A-Za-z])(" + "|".join(re.escape(k) for k in LATIN_ABBR) + r")(?=\s|$|\d)", lambda m: LATIN_ABBR[m[1].lower()], t, flags=re.I)

# ---------------------------------------------------------------- English
_say = None
def set_english(fn):
    """fn(word) -> Devanagari. Filled in by the english module."""
    global _say; _say = fn; normalize.cache_clear()
def _english(t):
    def url(m):
        s = re.sub(r"^https?://", "", m[0], flags=re.I).rstrip("/"); s = s.split("?")[0].split("#")[0]
        return " ".join({".": "डट", "@": "एट", "/": "स्ल्यास", "-": "ड्यास", "_": "अन्डरस्कोर", ":": "कोलन"}.get(x, x) for x in re.findall(r"[A-Za-z]+|\d+|[.@/\-_:]", s)) + MK
    t = re.sub(r"(?<![A-Za-z\d@])(?:https?://[^\s,।]+|www\.[^\s,।]+|[\w.\-]+@[\w\-]+(?:\.[A-Za-z]+)+|[A-Za-z][\w\-]*(?:\.[A-Za-z][\w\-]*)*\.(?:com|org|net|edu|gov|io|ai|np|in|co|app|dev)(?:\.np)?(?:/[^\s,।]*)?)(?![A-Za-z])", url, t, flags=re.I)
    return t
_LATIN = re.compile(r"[A-Za-z][A-Za-z'’]*(?:-[A-Za-z][A-Za-z'’]*)*")
def _latin(t):
    """Every word left in Latin letters, with the words beside it: they decide romanised Nepali ("ghar ma", "malai pani deu")."""
    if _say is None: return t
    def one(m):
        a = re.search(r"([^\s,;:।?!()]+)[ ]+$", t[max(0, m.start() - 40):m.start()].replace(MK, "")); b = re.match(r"[ ]+([^\s,;:।?!()]+)", t[m.end():m.end() + 40].replace(MK, ""))
        return _say(m[0], a[1] if a else "", b[1] if b else "") + MK
    return _LATIN.sub(one, t)

_JOIN = re.compile(rf"{MK}(?!(?<=मा{MK})[ ]+को{MK}?[ ])[\s\-]*(?=(?:{ENDINGS})(?![{LET}]))")   # "घरमा को छ" stays two words
def _join(t):
    prev = None
    t = re.sub(MK + "+", MK, t); t = _JOIN.sub("", t)
    t = re.sub(rf"(?<=बजे|गते|साल|दिन)[ ]+(?=(?:{ENDINGS})(?![{LET}]))", "", t)
    t = re.sub(rf"(?<=[{LET}])[ ]+(?=(?:मा|लाई|बाट|देखि|सम्म|हरू|हरु|हरूको|हरूलाई|हरूले|हरूमा)(?![{LET}]))", "", t)
    return t.replace(MK, "")

def _tidy(t):
    t = re.sub(rf"(?<![{LET}])(?:रु|रू)\.?(?![{LET}])", "रुपैयाँ", t)
    t = t.replace("&", " र ").replace("@", " एट ").replace("+", " प्लस ").replace("=", " बराबर ").replace("%", " प्रतिशत ").replace("°", " डिग्री ").replace("~", " करिब ")
    t = re.sub(r"[\"“”„«»‘’'`´^<>\\_#*$€£¥₹\[\]{}|]", " ", t); t = re.sub(r"\s*[()]\s*", ", ", t); t = re.sub(r"\.{2,}|…", ", ", t)
    t = re.sub(rf"(?<=[{LET}])\s*/\s*(?=[{LET}])", " वा ", t); t = re.sub(rf"(?<=[{LET}])–(?=[{LET}])", " ", t); t = re.sub(r"\s+[-–—]+\s+|[–—]+|\s-(?=\S)|(?<=\S)-\s", ", ", t); t = re.sub(r"-", " ", t); t = re.sub(r"/", " ", t)
    t = re.sub(r"\s*[;:]\s*", ", ", t); t = re.sub(rf"(?<=[{LET}])\.(?=\s|$)", "।", t).replace(".", " ")
    t = "".join(c if c in " ,।?!" or c in "\u200c\u200d" or "\u0900" <= c <= "\u097F" or c.isalnum() else " " for c in t)
    t = re.sub(r"\s+", " ", t); t = re.sub(r"\s*,(?:\s*,)*\s*", ", ", t); t = re.sub(r"\s+([।?!,])", r"\1", t); t = re.sub(r",\s*([।?!])", r"\1", t); t = re.sub(r"([।?!])\s*,\s*", r"\1 ", t)
    t = re.sub(r"([।?!])(?:\s*।)+", r"\1", t); t = re.sub(r"([?!])[?!।]+", r"\1", t); t = re.sub(r"([।?!])(?=[^\s।?!])", r"\1 ", t)
    return re.sub(r"^[\s,।]+", "", t).strip(" ,")

@lru_cache(maxsize=4096)
def normalize(text: str) -> str:
    global RULES
    if RULES is None: RULES = _rules()
    t = clean(text)
    if not t: return ""
    t = _english(t); t = _abbr(t)
    for rx, fn in RULES: t = rx.sub(fn, t)
    return _tidy(_join(_latin(t)))

def sentences(text: str, limit: int = 220):
    """Split spoken text into pieces the voice can say in one breath: at । ? ! first, then at commas, then before linking words."""
    out = []
    for s in re.findall(r"[^।?!]+[।?!]*", text):
        s = s.strip()
        if not s: continue
        while len(s) > limit:
            cut = max((m.end() for m in re.finditer(r", ", s[:limit]) if m.end() > 60), default=0) or max((m.start() + 1 for m in re.finditer(r" (?:र|तर|अनि|त्यसैले|त्यसपछि|किनभने|भने|वा) ", s[:limit]) if m.start() > 60), default=0) or s.rfind(" ", 60, limit) + 1
            if cut <= 0: break
            out.append(s[:cut].strip()); s = s[cut:].strip()
        if s: out.append(s)
    return out

if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8"); print(normalize(" ".join(sys.argv[1:]) or sys.stdin.read()))
