"""Checks for the English word list. Run:  python tests/check_english.py        (-v prints every check)

Expected values were written by hand, not copied from the output. "a|b" means both readings are fine.
Spelling differences that a Nepali ear cannot hear (ि/ी, ु/ू, श/ष/स, ब/व, र्‍य/र्य) are ignored in the fallback part only."""
import os
import re
import subprocess
import sys
import time

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "eigenorbit_nepali_voice", "lexicon")
sys.path.insert(0, HERE)
import english_ne as e  # noqa: E402
from english_ne import replace_english, say_english, spell_letters  # noqa: E402

VERBOSE = "-v" in sys.argv
passed, failed = 0, []


def check(name, got, want):
    global passed
    if got in want.split("|"):
        passed += 1
        if VERBOSE:
            print("ok  ", name, "->", got)
    else:
        failed.append((name, got, want))


def true(name, value, note=""):
    check(name, "yes" if value else "no " + str(note)[:200], "yes")


def table(text, fn=say_english):
    """Lines of  "token = expected ; token = expected"."""
    for item in re.split(r"\s;\s|\n", text.strip()):
        if item.strip():
            word, want = item.split(" = ")
            check(word.strip(), fn(word.strip()), want.strip())


# ---------------------------------------------------------------- 1. letters
table("""ABC = ए बी सी ; DEFG = डी ई एफ जी ; HIJK = एच आई जे के ; LMNO = एल एम एन ओ ; PQRS = पी क्यु आर एस ; TUV = टी यु भी
WXYZ = डब्लु एक्स् वाई जेड ; abc = ए बी सी ; a-b = ए बी ; 12 = """.replace(" ; 12 = ", ""), spell_letters)
check("no letters", spell_letters("12"), "")

# ---------------------------------------------------------------- 2. everyday words
table("""app = एप ; laptop = ल्यापटप ; mobile = मोबाइल ; phone = फोन ; computer = कम्प्युटर ; charger = चार्जर ; battery = ब्याट्री ; camera = क्यामेरा
screen = स्क्रिन ; speaker = स्पिकर ; password = पासवर्ड् ; message = म्यासेज|मेसेज ; internet = इन्टरनेट ; website = वेबसाइट ; video = भिडियो ; photo = फोटो
file = फाइल ; folder = फोल्डर ; download = डाउनलोड ; upload = अपलोड ; update = अपडेट ; delete = डिलिट ; save = सेभ ; print = प्रिन्ट्
timer = टाइमर ; alarm = अलार्म् ; reminder = रिमाइन्डर ; playlist = प्लेलिस्ट् ; volume = भोल्युम ; weather = वेदर ; light = लाइट ; fan = फ्यान
switch = स्विच ; sensor = सेन्सर ; kitchen = किचन ; bedroom = बेडरुम ; music = म्युजिक ; song = सङ ; news = न्युज ; temperature = टेम्परेचर
school = स्कुल ; teacher = टिचर ; student = स्टुडेन्ट् ; homework = होमवर्क् ; exam = एक्जाम ; class = क्लास ; office = अफिस ; meeting = मिटिङ
manager = म्यानेजर ; interview = इन्टर्भ्यु ; project = प्रोजेक्ट् ; report = रिपोर्ट् ; bank = बैङ्क् ; ticket = टिकट ; bus = बस ; taxi = ट्याक्सी
station = स्टेसन ; airport = एयरपोर्ट् ; hotel = होटल ; bag = ब्याग ; shop = सप ; market = मार्केट ; discount = डिस्काउन्ट् ; bill = बिल
coffee = कफी ; pizza = पिज्जा ; burger = बर्गर ; chicken = चिकन|चिकेन ; chocolate = चकलेट ; ice cream = आइस क्रिम|आइस्क्रिम|आइसक्रिम ; cake = केक ; bread = ब्रेड
football = फुटबल ; cricket = क्रिकेट ; team = टिम ; match = म्याच ; goal = गोल ; doctor = डाक्टर ; hospital = हस्पिटल ; medicine = मेडिसिन
test = टेस्ट् ; point = पोइन्ट् ; list = लिस्ट् ; text = टेक्स्ट् ; level = लेभल ; score = स्कोर ; player = प्लेयर ; mission = मिसन
game = गेम ; space = स्पेस ; planet = प्लानेट ; galaxy = ग्यालेक्सी ; telescope = टेलिस्कोप ; gravity = ग्राभिटी ; rocket = रकेट ; satellite = स्याटेलाइट
astronaut = एस्ट्रोनट ; Jupiter = जुपिटर ; Saturn = स्याटर्न् ; Venus = भेनस|भिनस ; Mars = मार्स् ; Mercury = मर्करी ; Neptune = नेप्च्युन ; Pluto = प्लुटो
January = जनवरी ; February = फेब्रुअरी ; March = मार्च् ; April = अप्रिल ; August = अगस्ट् ; December = डिसेम्बर ; Sunday = सन्डे ; Wednesday = वेन्स्डे
Saturday = स्याटर्डे ; birthday = बर्थ्डे ; happy = ह्याप्पी|ह्यापी ; please = प्लिज ; sorry = सरी ; thank = थ्याङ्क् ; hello = हेलो ; welcome = वेलकम""")

# ---------------------------------------------------------------- 3. acronyms
table("""ATM = एटीएम ; atm = एटीएम ; SMS = एसएमएस ; sms = एसएमएस ; USB = युएसबी ; usb = युएसबी ; GPS = जीपीएस ; PDF = पीडीएफ ; pdf = पीडीएफ ; HDMI = एचडीएमआई
AI = एआई ; ai = एआई ; TV = टिभी ; tv = टिभी ; PC = पीसी ; URL = युआरएल ; QR = क्युआर ; OTP = ओटीपी ; CEO = सीईओ ; FM = एफएम ; VIP = भीआईपी ; DVD = डीभीडी
UN = युएन ; UK = युके ; USA = युएसए ; WHO = डब्लुएचओ ; NGO = एनजीओ ; NASA = नासा ; UNESCO = युनेस्को ; UNICEF = युनिसेफ ; PIN = पिन ; SIM = सिम ; RAM = र्‍याम
LED = एलईडी ; led = एलईडी ; ISO = आईएसओ|आइसो ; OK = ओके ; ok = ओके ; Ok = ओके ; Wi-Fi = वाइफाइ ; WiFi = वाइफाइ ; wifi = वाइफाइ ; WIFI = वाइफाइ ; XYZ = एक्स्वाईजेड|एक्सवाईजेड ; CDMA = सीडीएमए
PDFs = पीडीएफ्स् ; ATMs = एटीएम्स् ; TVs = टिभिज|टिभीज ; CEOs = सीईओज ; DVDs = डीभीडिज|डीभीडीज ; CEO's = सीईओज ; U.S.A. = युएसए ; Ph.D. = पीएचडी ; A/C = एसी ; STOP = स्टप ; SALE = सेल""")

# ---------------------------------------------------------------- 4. letters with digits
table("""5G = फाइभ जी ; 4G = फोर जी ; 5g = फाइभ जी ; 4K = फोर के ; 8K = एट के ; 3D = थ्री डी ; 2D = टु डी ; A4 = ए फोर ; B12 = बी ट्वेल्भ् ; MP3 = एमपी थ्री ; mp4 = एमपी फोर
USB-C = युएसबी सी ; 24x7 = ट्वेन्टी फोर सेभेन ; COVID-19 = कोभिड नाइन्टिन ; Covid-19 = कोभिड नाइन्टिन ; H1N1 = एच वान एन वान ; T20 = टी ट्वेन्टी ; 1080p = टेन एटी पी ; 720p = सेभेन ट्वेन्टी पी
1st = फर्स्ट् ; 2nd = सेकेन्ड् ; 3rd = थर्ड् ; 21st = ट्वेन्टी फर्स्ट् ; 10th = टेन्थ् ; 1990s = नाइन्टिन नाइन्टिज ; 10kg = दश किलो ; 5km = पाँच किलोमिटर ; 16GB = सोह्र जीबी ; 2.5GB = दुई दशमलव पाँच जीबी
C++ = सी प्लस प्लस ; C# = सी सार्प् ; A+ = ए प्लस ; F1 = एफ वान ; G20 = जी ट्वेन्टी ; Windows11 = विन्डोज इलेभेन ; 4x4 = फोर बाई फोर ; WD40 = डब्लुडी फोर्टी ; 10k = दश हजार""")

# ---------------------------------------------------------------- 5. endings and made-up combinations of known words
table("""games = गेम्स् ; files = फाइल्स् ; photos = फोटोज ; messages = म्यासेजेज|मेसेजेज ; buses = बसेज ; classes = क्लासेज ; batteries = ब्याट्रिज ; matches = म्याचेज ; apps = एप्स्
playing = प्लेइङ ; loading = लोडिङ ; charging = चार्जिङ ; running = रनिङ ; singing = सिङ्गिङ ; downloading = डाउनलोडिङ ; buying = बाइङ ; swimming = स्विमिङ
updated = अपडेटेड ; started = स्टार्टेड ; played = प्लेड ; saved = सेभ्ड् ; clicked = क्लिक्ड् ; cancelled = क्यान्सल्ड्|क्यान्सेल्ड् ; tried = ट्राइड
player's = प्लेयर्स् ; mom's = मम्स् ; boss's = बोसेज|बसेज ; teacher's = टिचर्स् ; bigger = बिगर ; faster = फास्टर ; biggest = बिगेस्ट् ; easily = इजिली ; finally = फाइनल्ली|फाइनली ; happiness = ह्याप्पिनेस|ह्यापिनेस
homepage = होमपेज ; screenshot = स्क्रिनसट ; notebook = नोटबुक ; playground = प्लेग्राउन्ड् ; bookshop = बुकसप ; gameplay = गेम्प्ले ; smartwatch = स्मार्टवाच|स्मार्ट्वाच ; unlock = अनलक ; restart = रिस्टार्ट् ; unhappy = अन्ह्याप्पी|अन्ह्यापी
don't = डोन्ट् ; can't = क्यान्ट्|कान्ट् ; it's = इट्स् ; I'm = आइम ; you're = योर|युआर ; let's = लेट्स् ; o'clock = ओ क्लक|अ क्लक""")

# ---------------------------------------------------------------- 6. hyphens, slashes, capitals inside
table("""e-mail = इमेल ; E-mail = इमेल ; T-shirt = टिसर्ट् ; t-shirt = टिसर्ट् ; X-ray = एक्स्रे|एक्सरे ; x-ray = एक्स्रे|एक्सरे ; check-in = चेक इन ; log-in = लग इन ; well-known = वेल नोन ; up-to-date = अप टु डेट
re-open = रिओपन|रि ओपन ; non-stop = नन्स्टप|नन स्टप ; step-by-step = स्टेप बाई स्टेप ; home-page = होमपेज ; on/off = अन अफ ; and/or = एन्ड् अर|एन्ड् ओर ; km/h = किलोमिटर प्रतिघण्टा
ChatGPT = च्याट जीपीटी ; YouTube = युट्युब ; WhatsApp = ह्वाट्सएप ; iPhone = आइफोन ; PowerPoint = पावरपोइन्ट् ; McDonald = म्याक्डोनाल्ड्|मक्डनल्ड् ; R&D = आर एन्ड् डी ; Q&A = क्यु एन्ड् ए""")

# ---------------------------------------------------------------- 7. web words and addresses
table("""example.com = एक्जाम्पल डट कम ; www.example.com = डब्लु डब्लु डब्लु डट एक्जाम्पल डट कम ; https://example.com = एक्जाम्पल डट कम ; https://www.example.com/ = डब्लु डब्लु डब्लु डट एक्जाम्पल डट कम
info@example.com = इन्फो एट एक्जाम्पल डट कम ; example.com/help = एक्जाम्पल डट कम स्ल्यास हेल्प् ; my-shop.com = माई ड्यास सप डट कम ; example.org = एक्जाम्पल डट ओआरजी ; school.edu.np = स्कुल डट एडु डट एनपी
nepal.gov.np = नेपाल डट गभ डट एनपी ; file.pdf = फाइल डट पीडीएफ ; #Nepal = ह्यासट्याग नेपाल ; www = डब्लु डब्लु डब्लु""")

# ---------------------------------------------------------------- 8. names and romanised Nepali
table("""Sita = सीता ; Ram = राम ; Kathmandu = काठमाडौँ ; Pokhara = पोखरा ; Shrestha = श्रेष्ठ ; Nepal = नेपाल ; Lumbini = लुम्बिनी ; Chitwan = चितवन ; Bhaktapur = भक्तपुर ; Janakpur = जनकपुर
Biratnagar = विराटनगर ; Dharan = धरान ; Mustang = मुस्ताङ ; Everest = एभरेस्ट् ; Sagarmatha = सगरमाथा ; Annapurna = अन्नपूर्ण ; Koirala = कोइराला ; Gurung = गुरुङ ; Tamang = तामाङ ; Adhikari = अधिकारी
Krishna = कृष्ण ; Laxmi = लक्ष्मी ; Bishnu = विष्णु ; Saraswati = सरस्वती ; Bikash = विकास ; Sunita = सुनिता|सुनीता ; John = जोन ; Mary = मेरी ; David = डेभिड ; Emma = एमा|एम्मा
India = इन्डिया ; China = चाइना ; Japan = जापान ; America = अमेरिका ; London = लन्डन ; Delhi = दिल्ली ; Tokyo = टोकियो ; Paris = पेरिस ; Australia = अस्ट्रेलिया ; Qatar = कतार
namaste = नमस्ते ; dhanyabad = धन्यवाद ; dhanyawaad = धन्यवाद ; dai = दाइ ; didi = दिदी ; bhai = भाइ ; bahini = बहिनी ; aama = आमा ; buwa = बुवा ; hajur = हजुर ; tapai = तपाईं
ramro = राम्रो ; dherai = धेरै ; khana = खाना ; pani = पनि ; ghar = घर ; mero = मेरो ; timro = तिम्रो ; huncha = हुन्छ ; hunxa = हुन्छ ; garchhu = गर्छु ; malai = मलाई ; bholi = भोलि ; aaja = आज
gardaichhu = गर्दैछु ; garnuhos = गर्नुहोस् ; padhera = पढेर ; khanchha = खान्छ ; pathaunus = पठाउनुस् ; gharma = घरमा ; sathiharulai = साथीहरूलाई ; facebookko = फेसबुकको ; dashain = दसैँ|दशैँ|दशैं ; tihar = तिहार""")
check("a name: Tara", say_english("Tara"), "तारा")
check("a word: tara", say_english("tara"), "तर")

# ---------------------------------------------------------------- 9. whole sentences
for text, want in (line.split(" => ") for line in """मेरो app हरू update गर्नुहोस्। => मेरो एपहरू अपडेट गर्नुहोस्।
laptop को charger कहाँ छ? => ल्यापटपको चार्जर कहाँ छ?
Facebook मा photo हाल्यो। => फेसबुकमा फोटो हाल्यो।
Google ले भन्यो => गुगलले भन्यो
Google  ले भन्यो => गुगल  ले भन्यो|गुगलले भन्यो
WiFi नै चलेन, computer पनि बिग्रियो => वाइफाइ नै चलेन, कम्प्युटर पनि बिग्रियो
5G ले छिटो चल्छ => फाइभ जी ले छिटो चल्छ
USB-C cable दिनुहोस् => युएसबी सी केबल दिनुहोस्
teacher हरूले homework दिनुभयो => टिचरहरूले होमवर्क् दिनुभयो
app-हरू र file-हरू => एपहरू र फाइलहरू
iPhone 15 किन्यो => आइफोन 15 किन्यो
Dr. Sharma आउनुभयो => डाक्टर शर्मा आउनुभयो
मलाई info@example.com मा email पठाउनुहोस्। => मलाई इन्फो एट एक्जाम्पल डट कममा इमेल पठाउनुहोस्।
example.com, अनि www.example.org हेर्नुहोस्। => एक्जाम्पल डट कम, अनि डब्लु डब्लु डब्लु डट एक्जाम्पल डट ओआरजी हेर्नुहोस्।
"smart" light बालिदेऊ => "स्मार्ट्" लाइट बालिदेऊ
(online) class छ => (अनलाइन) क्लास छ
timer 5 minute को लागि set गर => टाइमर 5 मिनेटको लागि सेट गर
8 GB RAM भएको phone => 8 जीबी र्‍याम भएको फोन
यो game को mission सजिलो छ। => यो गेमको मिसन सजिलो छ।
Kathmandu बाट Pokhara सम्म bus मा => काठमाडौँबाट पोखरासम्म बसमा
Sita र Ram सँग video call => सीता र रामसँग भिडियो कल
office तिर, hotel भन्दा पर => अफिसतिर, होटलभन्दा पर
Mars र Jupiter बीचमा asteroid belt छ => मार्स् र जुपिटर बीचमा एस्टेरोइड बेल्ट् छ
test मा pass भयो => टेस्ट्मा पास भयो
bank लाई OTP नदिनुहोस् => बैङ्क्लाई ओटीपी नदिनुहोस्
नमस्ते, सबै ठीक छ। => नमस्ते, सबै ठीक छ।
मूल्य रु. 1,200 छ => मूल्य रु. 1,200 छ
mero naam Sita ho => मेरो नाम सीता हो
ma ghar ma chu => म घरमा छु
dai le naya laptop kinyo => दाइले नयाँ ल्यापटप किन्यो
mero man parne khana momo ho => मेरो मन पर्ने खाना मोमो हो
pani khanu cha => पानी खानु छ
ma pani aauchu => म पनि आउँछु
timi kaha chau? => तिमी कहाँ छौ?
tapai lai kasto cha => तपाईंलाई कस्तो छ
school bata aayera khaja khau => स्कुलबाट आएर खाजा खाऊ
Chocolate cake र coffee => चकलेट केक र कफी
café मा WiFi छ => क्याफेमा वाइफाइ छ
Wi-Fi को password "nepal123" हो => वाइफाइको पासवर्ड् "नेपाल वान ट्वेन्टी थ्री" हो
BUY ONE GET ONE => बाई वान गेट वान""".split("\n")):
    check(text, replace_english(text), want)
check("empty", replace_english(""), "")
check("empty token", say_english(""), "")
check("after a number", say_english("m", "5"), "मिटर")
check("RAM after a size", say_english("ram", "GB"), "र्‍याम")
check("in a line of capitals", say_english("ONE", "BUY", "GET"), "वान")
check("an ending typed as a word", say_english("ma", "ghar", "pani"), "मा")
check("the same letters after 'mero'", say_english("man", "mero", "parne"), "मन")
check("water", say_english("pani", "chiso", "khanu"), "पानी")
check("also", say_english("pani", "ma", "aauchu"), "पनि")

# ---------------------------------------------------------------- 10. words that are in neither lexicon (the fallbacks)
_SAME = str.maketrans({"ी": "ि", "ू": "ु", "श": "स", "ष": "स", "ई": "इ", "ऊ": "उ", "व": "ब", "\u200d": None, "ण": "न", "ँ": None})


def sound(dev):
    return re.sub("([क-ह])\\1", r"\1", e._heard(dev).translate(_SAME))


def fallback(text, where):
    for item in re.split(r"\s;\s|\n", text.strip()):
        word, want = (x.strip() for x in item.split(" = "))
        true("not in our lexicon: " + word, word.lower() not in e.WORD and word.lower() not in e.NAME, word)
        got = say_english(word)
        check("%s: %s" % (where, word), sound(got), "|".join(sound(w) for w in want.split("|")))


e.warm_up()
fallback("""; blacksmith = ब्ल्याक्स्मिथ|ब्ल्याकस्मिथ ; igloo = इग्लु ; tadpole = ट्याड्पोल|ट्याडपोल ; ; prairie = प्रेरी ; sapphire = स्याफायर ; maroon = मरुन|मारुन
crimson = क्रिम्जन|क्रिम्सन ; bonnet = बनेट|बोनेट ; pebble = पेबल ; meadow = मेडो ; ; otter = अटर|ओटर ; badger = ब्याजर ; flamingo = फ्लामिङ्गो|फ्ल्यामिङ्गो
unicycle = युनिसाइकल ; snorkel = स्नर्कल|स्नोर्कल ; periscope = पेरिस्कोप ; boomerang = बुमेर्‍याङ|बुमर्‍याङ|बुमराङ ; astrolabe = एस्ट्रोलेब ; spectrogram = स्पेक्ट्रोग्राम ; photometer = फोटोमिटर ; stubborn = स्टबर्न्
; barnacle = बार्नाकल|बार्नेकल ; pelican = पेलिकन|पेलिक्यान ; trellis = ट्रेलिस ; hovercraft = हभर्क्राफ्ट्|होभर्क्राफ्ट् ; chromosphere = क्रोमोस्फियर|क्रोमस्फियर""", "words in no list")
fallback("""zorbix = जर्बिक्स्|जोर्बिक्स् ; flumert = फ्लुमर्ट्|फ्लमर्ट् ; plimsy = प्लिम्सी|प्लिमसी ; snazzle = स्न्याजल ; dronify = ड्रोनिफाई ; clickster = क्लिक्स्टर|क्लिकस्टर ; pingly = पिङली ; zentra = जेन्ट्रा
quibber = क्विबर ; brightify = ब्राइटिफाई ; bloopify = ब्लुपिफाई ; webora = वेबोरा ; fluxor = फ्लक्सर|फ्लक्सोर ; pixelo = पिक्सेलो ; trackora = ट्र्याकोरा|ट्रेकोरा""", "letter rules")
fallback("""Tekbahadur = टेकबहादुर ; Dhanraj = धनराज ; Dilmaya = दिलमाया ; Rajendrapur = राजेन्द्रपुर ; Kamalpokhari = कमलपोखरी ; Homnath = होमनाथ ; khandaina = खाँदैन ; lekhnuhuncha = लेख्नुहुन्छ
pakaudai = पकाउँदै ; thulagharma = ठूलाघरमा|ठुलाघरमा ; dudhwala = दूधवाला|दुधवाला ; bidyalayama = विद्यालयमा ; pokharaa = पोखरा ; vikaas = विकास|विकाश ; bujhdaina = बुझ्दैन""", "romanised Nepali")

# ---------------------------------------------------------------- 11. without the two optional files
_dict, e._DICT = e._DICT, b""
_lid, _say_cache = dict(e._LID), e._say.cache_clear()
e._LID.clear()
e._LID["*"] = 0.0
fallback("""tadpole = ट्याड्पोल|ट्याडपोल ; igloo = इग्लु ; pebble = पेबल ; crimson = क्रिम्जन|क्रिम्सन ; sapphire = स्याफायर ; periscope = पेरिस्कोप ; tundra = टन्ड्रा ; zentra = जेन्ट्रा ; quibber = क्विबर ; badger = ब्याजर""",
         "no dictionary, no model")
e._DICT = _dict
e._LID.update(_lid)
e._say.cache_clear()

# ---------------------------------------------------------------- 12. the lexicon file as a whole
rows = [line.rstrip("\n").split("\t") for line in open(os.path.join(HERE, "english_ne.tsv"), encoding="utf-8")]
true("header", rows[0] == ["word", "devanagari", "kind"], rows[0])
rows = rows[1:]
kinds = {k: sum(r[2] == k for r in rows) for k in ("word", "acronym", "name", "roman_nepali", "unit")}
true("at least 4,000 entries, all of a known kind", len(rows) >= 4000 and sum(kinds.values()) == len(rows), kinds)
bad = [r for r in rows if not re.fullmatch("[\u0901-\u0903\u0905-\u0939\u093e-\u094d\u200d ]+", r[1])]
true("only plain Devanagari letters (no nukta, no Hindi ऑ, no digits)", not bad, bad[:5])
bad = [r for r in rows if r[2] == "word" and re.search("[ीूशष][\u0915-\u0939]", r[1]) and not r[1].endswith("ी")]
true("no Hindi-style long vowels or श/ष inside English words", not bad, bad[:5])
CL = "[\u0915-\u0939]"
ends = [r for r in rows if r[2] in ("word", "acronym", "unit") and re.search(CL + "\u094d\u200d?" + CL + "$", r[1])]
true("a final cluster ends in a virama (exceptions: draw, straw... whose vowel is real)", len(ends) < 25 and all(re.search("aw|[aeou]r?$|law|w$", r[0]) for r in ends), [r[:2] for r in ends])
true("no double virama, no stray joiner", not [r for r in rows if "\u094d\u094d" in r[1] or re.search("\u200d(?!\u092f)", r[1])], "")
true("one entry per spelling and kind", len({(r[0], r[2]) for r in rows}) == len(rows), len(rows))
left = [r[0] for r in rows if re.search("[A-Za-z]", say_english(r[0]))]
true("no Latin letter is ever left over", not left, left[:5])

# ---------------------------------------------------------------- 13. rough input, speed
junk = "a" * 5000 + " " + "a.b" * 900 + " @@@ -- ' // . http:// www. x@ #! " + "1a" * 800 + " Ünïcödé ß 你好 \u200d\u200c"
start = time.perf_counter()
out = replace_english(junk)
true("junk does not crash, and is quick", time.perf_counter() - start < 2 and not re.search("[A-Za-z]", out), out[:80])
words = [r[0] for r in rows if r[0].isalpha()][::15][:1000]
e._say.cache_clear()
start = time.perf_counter()
for w in words:
    say_english(w)
spent = time.perf_counter() - start
true("1,000 lexicon tokens under 0.1 s", spent < 0.1, spent)
fresh = [w + "z" for w in words]
start = time.perf_counter()
for w in fresh:
    say_english(w)
spent2 = time.perf_counter() - start
true("1,000 unknown tokens under 0.5 s", spent2 < 0.5, spent2)
code = "import time,sys; sys.path.insert(0, %r); t=time.perf_counter(); import english_ne; print(time.perf_counter()-t)" % HERE
took = min(float(subprocess.run([sys.executable, "-c", code], capture_output=True, text=True).stdout) for _ in range(3))
true("import under 0.3 s", took < 0.3, took)

print("%d checks passed, %d failed | import %.3f s | 1,000 lexicon tokens %.3f s | 1,000 unknown tokens %.3f s | entries %d %s"
      % (passed, len(failed), took, spent, spent2, len(rows), kinds))
sys.stdout.reconfigure(encoding="utf-8")
for name, got, want in failed:
    print("FAIL  %s\n      got   %s\n      want  %s" % (name, got, want))
sys.exit(1 if failed else 0)
