"""Rule-based parser: transcript text -> structured entry.

It needs no API key. It matches words against the shop's own customers and items, so a small, known
vocabulary does the work instead of open-ended understanding.

Hinglish and English words are always understood. When the owner picks another language, that language's
core words (credit, paid, sold, arrived, question words, numbers, units) are added for that request only,
so words from one language never change how another is read. Text in any Indic script is converted to
Roman letters first (indic.py), so names spoken in Hindi, Tamil or Bengali still match "Ramesh".
"""
import difflib
import re
from functools import lru_cache

from .indic import deva_to_roman, to_devanagari_script, to_roman

NUM_WORDS = {
    "ek": 1, "do": 2, "teen": 3, "char": 4, "chaar": 4, "paanch": 5, "panch": 5,
    "chhe": 6, "chhah": 6, "saat": 7, "aath": 8, "nau": 9, "das": 10, "gyarah": 11,
    "barah": 12, "pandrah": 15, "bees": 20, "tees": 30, "chalis": 40, "pachaas": 50,
    "pachas": 50, "saath": 60, "sattar": 70, "assi": 80, "nabbe": 90,
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "twenty": 20, "fifty": 50,
}
MULT = {"sau": 100, "hundred": 100, "hazaar": 1000, "hazar": 1000, "thousand": 1000}
UNITS = {"kilo": "kg", "kg": "kg", "kilogram": "kg", "packet": "packet", "pkt": "packet",
         "litre": "litre", "liter": "litre", "ltr": "litre", "dozen": "dozen",
         "piece": "piece", "pcs": "piece"}
CURRENCY = {"rupaye", "rupya", "rupee", "rupees", "rs", "inr"}
STOCK_WORDS = {"aaye", "aaya", "aayi", "mangaya", "mangwaya", "received", "restock", "arrived"}
PAY_WORDS = {"diye", "diya", "jama", "chuka", "chukaya", "wapas", "paid", "mile", "mila", "gave"}
UDHARI_WORDS = {"udhari", "udhar", "udhaar", "credit"}
SALE_WORDS = {"becha", "beche", "bechi", "bech", "bika", "bik", "sold", "sale"}
QUESTION_WORDS = {"kitna", "kitne", "kitni", "kaun", "kab", "kya", "kaunsa", "kisne",
                  "who", "what", "when", "which", "how"}
MARKERS = {"ka", "ki", "ke", "ko", "ne", "se"}
UPI_WORDS = {"upi", "gpay", "phonepe", "paytm"}
HONORIFICS = {"ji", "bhai", "bhaiya", "didi", "aunty", "uncle"}
EXTRA_IGNORE = {"aur", "hai", "hain", "baaki", "likh", "do", "karo", "ka", "bhi"}

# Query words (always on): reorder, low stock, best sellers, a customer's dues, oldest due, summary.
Q_REORDER = {"mangwana", "mangwao", "mangwaana", "reorder", "order"}
Q_LOW = {"khatam", "low", "kam", "finishing"}
Q_SELLING = {"bika", "bik", "bikta", "bechi", "sold", "selling"}
Q_DUES = {"baaki", "kitna", "dues", "dena", "udhari", "owe", "owes", "due", "balance"}
Q_OLDEST_A = {"sabse", "zyada", "kaun", "oldest"}
Q_OLDEST_B = {"din", "purana", "baaki", "paisa", "udhari", "nahi", "due"}
Q_SUMMARY = {"aaj", "hisaab", "summary", "kamaya", "today"}

# Starter list for Devanagari output. Extend it after testing what Wispr Flow returns.
DEVANAGARI = {
    "उधारी": "udhari", "उधार": "udhari", "बेचा": "becha", "बिका": "bika", "आए": "aaye",
    "आया": "aaya", "आई": "aayi", "दिए": "diye", "दिया": "diya", "जमा": "jama",
    "सौ": "sau", "हज़ार": "hazaar", "हजार": "hazaar", "रुपये": "rupaye", "रुपए": "rupaye",
    "का": "ka", "की": "ki", "को": "ko", "ने": "ne", "से": "se", "एक": "ek", "दो": "do",
    "तीन": "teen", "चार": "char", "पांच": "paanch", "पाँच": "paanch", "छह": "chhe",
    "सात": "saat", "आठ": "aath", "नौ": "nau", "दस": "das", "बीस": "bees",
    "पचास": "pachaas", "किलो": "kilo", "पैकेट": "packet", "कितना": "kitna",
    "बाकी": "baaki", "जी": "ji", "कौन": "kaun", "क्या": "kya",
    "खत्म": "khatam", "ख़त्म": "khatam", "खतम": "khatam", "कम": "kam", "मंगवाना": "mangwana",
    "मँगवाना": "mangwana", "मंगाना": "mangwana", "हिसाब": "hisaab", "आज": "aaj", "बिका": "bika",
}

# Core words of the beta languages, written in their own scripts. They are converted to Roman letters
# with the same code that converts the transcript, so the spellings always line up. (Beta: written
# without a native speaker's review; extend them after testing real speech.)
LANG_WORDS = {
    "mr": {"udhari": "उधारी उधार", "pay": "दिले दिला दिली जमा भरले", "sale": "विकले विकला विकली विक्री",
           "stock": "आले आला आली मागवले", "q": "किती काय कोण कधी", "reorder": "मागवायचे मागवा",
           "low": "संपत कमी", "dues": "बाकी देणे", "summary": "हिशोब आजचा",
           "num": "एक:1 दोन:2 तीन:3 चार:4 पाच:5 सहा:6 सात:7 आठ:8 नऊ:9 दहा:10 वीस:20 पन्नास:50",
           "mult": "शंभर:100 हजार:1000", "units": "किलो:kg पाकीट:packet पॅकेट:packet लिटर:litre डझन:dozen नग:piece",
           "cur": "रुपये रुपया"},
    "gu": {"udhari": "ઉધાર ઉધારી", "pay": "આપ્યા આપ્યું આપ્યો જમા ચૂકવ્યા", "sale": "વેચ્યું વેચ્યા વેચ્યો વેચાણ",
           "stock": "આવ્યા આવ્યું આવ્યો મંગાવ્યા", "q": "કેટલા કેટલું કેટલી શું કોણ ક્યારે", "reorder": "મંગાવવાનું મંગાવો",
           "low": "ખતમ ઓછો ઓછું", "dues": "બાકી", "summary": "હિસાબ આજનો",
           "num": "એક:1 બે:2 ત્રણ:3 ચાર:4 પાંચ:5 છ:6 સાત:7 આઠ:8 નવ:9 દસ:10 વીસ:20 પચાસ:50",
           "mult": "સો:100 હજાર:1000", "units": "કિલો:kg પેકેટ:packet લિટર:litre ડઝન:dozen નંગ:piece",
           "cur": "રૂપિયા રૂપિયો"},
    "bn": {"udhari": "বাকি ধার উধার বাকিতে", "pay": "দিয়েছে দিয়েছেন দিল দিলেন দিলো জমা শোধ",
           "sale": "বিক্রি বেচলাম বেচেছি বেচা", "stock": "এসেছে এল এলো এনেছি", "q": "কত কী কি কে কখন কোন",
           "reorder": "আনাতে আনতে", "low": "কম শেষ", "dues": "বাকি", "summary": "হিসাব আজকের",
           "num": "এক:1 দুই:2 তিন:3 চার:4 পাঁচ:5 ছয়:6 সাত:7 আট:8 নয়:9 দশ:10 কুড়ি:20 পঞ্চাশ:50",
           "mult": "একশো:100 শো:100 হাজার:1000", "units": "কেজি:kg কিলো:kg প্যাকেট:packet লিটার:litre ডজন:dozen পিস:piece",
           "cur": "টাকা"},
    "pa": {"udhari": "ਉਧਾਰ ਉਧਾਰੀ", "pay": "ਦਿੱਤੇ ਦਿੱਤਾ ਦਿੱਤੀ ਜਮ੍ਹਾ ਜਮਾ", "sale": "ਵੇਚਿਆ ਵੇਚੇ ਵਿਕਿਆ ਵਿਕਰੀ",
           "stock": "ਆਏ ਆਇਆ ਆਈ ਮੰਗਵਾਏ", "q": "ਕਿੰਨਾ ਕਿੰਨੇ ਕਿੰਨੀ ਕੀ ਕੌਣ ਕਦੋਂ", "reorder": "ਮੰਗਵਾਉਣਾ ਮੰਗਵਾਓ",
           "low": "ਖ਼ਤਮ ਖਤਮ ਘੱਟ", "dues": "ਬਾਕੀ", "summary": "ਹਿਸਾਬ ਅੱਜ",
           "num": "ਇੱਕ:1 ਦੋ:2 ਤਿੰਨ:3 ਚਾਰ:4 ਪੰਜ:5 ਛੇ:6 ਸੱਤ:7 ਅੱਠ:8 ਨੌਂ:9 ਦਸ:10 ਵੀਹ:20 ਪੰਜਾਹ:50",
           "mult": "ਸੌ:100 ਹਜ਼ਾਰ:1000 ਹਜਾਰ:1000", "units": "ਕਿੱਲੋ:kg ਕਿਲੋ:kg ਪੈਕੇਟ:packet ਲੀਟਰ:litre ਦਰਜਨ:dozen",
           "cur": "ਰੁਪਏ ਰੁਪਈਏ"},
    "ta": {"udhari": "கடன் கடனாக கடனில் கடனா", "pay": "கொடுத்தார் கொடுத்தான் கொடுத்தாள் கொடுத்தாங்க கட்டினார் கட்டினான் செலுத்தினார் தந்தார்",
           "sale": "விற்றேன் விற்பனை விற்றது வித்தேன் விற்றோம்", "stock": "வந்தது வந்தன வந்தாச்சு வாங்கினேன்",
           "q": "எவ்வளவு என்ன யார் எப்போது எத்தனை", "reorder": "வாங்க", "low": "குறைவு தீர்ந்து",
           "dues": "நிலுவை தர கடன்", "summary": "கணக்கு இன்றைய",
           "num": "ஒன்று:1 இரண்டு:2 மூன்று:3 நான்கு:4 ஐந்து:5 ஆறு:6 ஏழு:7 எட்டு:8 ஒன்பது:9 பத்து:10 இருபது:20 ஐம்பது:50",
           "mult": "நூறு:100 ஆயிரம்:1000", "units": "கிலோ:kg பாக்கெட்:packet லிட்டர்:litre டஜன்:dozen", "cur": "ரூபாய்"},
    "te": {"udhari": "అప్పు ఉద్దెర బాకీ", "pay": "ఇచ్చారు ఇచ్చాడు ఇచ్చింది కట్టారు చెల్లించారు",
           "sale": "అమ్మాను అమ్మకం అమ్మాము అమ్మింది", "stock": "వచ్చాయి వచ్చింది తెప్పించాను",
           "q": "ఎంత ఏమి ఎవరు ఎప్పుడు ఎన్ని", "reorder": "తెప్పించాలి తెప్పించాల్సినవి", "low": "తక్కువ అయిపోతుంది",
           "dues": "బాకీ ఇవ్వాలి", "summary": "లెక్క ఈరోజు",
           "num": "ఒకటి:1 రెండు:2 మూడు:3 నాలుగు:4 ఐదు:5 ఆరు:6 ఏడు:7 ఎనిమిది:8 తొమ్మిది:9 పది:10 ఇరవై:20 యాభై:50",
           "mult": "వంద:100 వెయ్యి:1000", "units": "కిలో:kg ప్యాకెట్:packet లీటర్:litre డజను:dozen", "cur": "రూపాయలు రూపాయి"},
    "kn": {"udhari": "ಸಾಲ ಸಾಲವಾಗಿ ಉದ್ರಿ ಬಾಕಿ", "pay": "ಕೊಟ್ಟರು ಕೊಟ್ಟ ಕೊಟ್ಟನು ಕೊಟ್ಟಳು ಕಟ್ಟಿದರು ಪಾವತಿಸಿದರು",
           "sale": "ಮಾರಿದೆ ಮಾರಾಟ ಮಾರಿದೆವು ಮಾರಿದ್ದೇನೆ", "stock": "ಬಂತು ಬಂದಿದೆ ಬಂದವು ತರಿಸಿದೆ",
           "q": "ಎಷ್ಟು ಏನು ಯಾರು ಯಾವಾಗ", "reorder": "ತರಿಸಬೇಕು", "low": "ಕಡಿಮೆ ಖಾಲಿ", "dues": "ಬಾಕಿ ಕೊಡಬೇಕು",
           "summary": "ಲೆಕ್ಕ ಇಂದಿನ",
           "num": "ಒಂದು:1 ಎರಡು:2 ಮೂರು:3 ನಾಲ್ಕು:4 ಐದು:5 ಆರು:6 ಏಳು:7 ಎಂಟು:8 ಒಂಬತ್ತು:9 ಹತ್ತು:10 ಇಪ್ಪತ್ತು:20 ಐವತ್ತು:50",
           "mult": "ನೂರು:100 ಸಾವಿರ:1000", "units": "ಕೆಜಿ:kg ಕಿಲೋ:kg ಪ್ಯಾಕೆಟ್:packet ಲೀಟರ್:litre ಡಜನ್:dozen", "cur": "ರೂಪಾಯಿ"},
    "ml": {"udhari": "കടം കടമായി", "pay": "തന്നു കൊടുത്തു അടച്ചു", "sale": "വിറ്റു വിൽപ്പന വിറ്റത്",
           "stock": "വന്നു എത്തി വാങ്ങി", "q": "എത്ര എന്ത് ആര് എപ്പോൾ", "reorder": "വാങ്ങേണ്ടത് വാങ്ങണം",
           "low": "കുറവ് തീരുന്ന", "dues": "കുടിശ്ശിക തരാനുണ്ട്", "summary": "കണക്ക് ഇന്നത്തെ",
           "num": "ഒന്ന്:1 രണ്ട്:2 മൂന്ന്:3 നാല്:4 അഞ്ച്:5 ആറ്:6 ഏഴ്:7 എട്ട്:8 ഒമ്പത്:9 പത്ത്:10 ഇരുപത്:20 അമ്പത്:50",
           "mult": "നൂറ്:100 ആയിരം:1000", "units": "കിലോ:kg പാക്കറ്റ്:packet ലിറ്റർ:litre ഡസൻ:dozen", "cur": "രൂപ"},
}


class Vocab:
    """The words understood for one request: Hinglish and English, plus the chosen language."""
    def __init__(self, lang=None):
        extra = LANG_WORDS.get(lang, {})
        words = lambda key: {to_roman(w) for w in extra.get(key, "").split()}  # noqa: E731
        pairs = lambda key: {to_roman(p.split(":")[0]): p.split(":")[1] for p in extra.get(key, "").split()}  # noqa: E731
        self.num = {**NUM_WORDS, **{k: float(v) for k, v in pairs("num").items()}}
        self.mult = {**MULT, **{k: int(v) for k, v in pairs("mult").items()}}
        self.units = {**UNITS, **pairs("units")}
        self.currency = CURRENCY | words("cur")
        self.stock, self.pay, self.udhari = STOCK_WORDS | words("stock"), PAY_WORDS | words("pay"), UDHARI_WORDS | words("udhari")
        self.sale, self.question = SALE_WORDS | words("sale"), QUESTION_WORDS | words("q")
        self.q_reorder, self.q_low = Q_REORDER | words("reorder"), Q_LOW | words("low")
        self.q_dues, self.q_summary = Q_DUES | words("dues"), Q_SUMMARY | words("summary")
        self.loose = lang == "ta"  # Tamil script does not mark voicing: க is both k and g
        self.ignore = (set(self.num) | set(self.mult) | set(self.units) | self.currency | self.stock | self.pay
                       | self.udhari | self.sale | self.question | MARKERS | UPI_WORDS | EXTRA_IGNORE)


@lru_cache(maxsize=None)
def vocab(lang=None):
    return Vocab(lang)


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


transliterate = deva_to_roman  # kept for callers and tests: 'शर्मा' -> 'sharmaa'
_DEV_WORD = re.compile(r"[ऀ-ॣ॰-ॿ]+")  # one Devanagari word (no danda, no digits)


def phonetic(s, loose=False):
    """A spelling-tolerant key: 'aaluu' and 'aloo' both become 'alu', 'geeta' and 'giitaa' become 'gita',
    loose=True also merges k/g, t/d, p/b, ch/j, for Tamil script,
    which writes them with the same letter."""
    s = norm(s)
    for a, b in (("aa", "a"), ("ee", "i"), ("ii", "i"), ("oo", "u"), ("uu", "u"), ("ph", "f"), ("w", "v")):
        s = s.replace(a, b)
    if loose:
        for a, b in (("kh", "k"), ("gh", "k"), ("g", "k"), ("th", "t"), ("dh", "t"), ("d", "t"), ("bh", "p"),
                     ("b", "p"), ("jh", "ch"), ("j", "ch"), ("sh", "s")):
            s = s.replace(a, b)
    return re.sub(r"(.)\1+", r"\1", s)


def tokenize(text):
    # Any Indic script becomes Devanagari first (digits included), joiners are dropped.
    text = to_devanagari_script(text.replace("‌", "").replace("‍", ""))
    text = text.translate(str.maketrans("०१२३४५६७८९", "0123456789")).lower()
    # Whole Devanagari words only: known words map to their Roman form, names are transliterated.
    # (Replacing substrings broke names: "दिनेश" contains "ने".)
    text = _DEV_WORD.sub(lambda m: f" {DEVANAGARI.get(m.group(), deva_to_roman(m.group()))} ", text)
    text = text.replace("₹", " rs ").replace(",", "")
    text = re.sub(r"(\d)([a-z])", r"\1 \2", text)
    return re.findall(r"[a-z0-9][a-z0-9\-\.]*|\?", text)


def is_digit(tok):
    return re.fullmatch(r"\d+(\.\d+)?", tok) is not None


def num_value(tok, v=None):
    return float(tok) if is_digit(tok) else (v or vocab()).num.get(tok)


def find_numbers(tokens, v=None):
    """Return (start, end, value, strong) for each run like '2', 'do sau', 'paanch sau pachaas'."""
    v = v or vocab()
    spans, i = [], 0
    while i < len(tokens):
        if num_value(tokens[i], v) is None and tokens[i] not in v.mult:
            i += 1
            continue
        j, total, cur, strong, prev_digit = i, 0.0, 0.0, False, False
        while j < len(tokens) and (num_value(tokens[j], v) is not None or tokens[j] in v.mult):
            t = tokens[j]
            if t in v.mult:
                strong = True
                if v.mult[t] == 100:
                    cur = (cur or 1) * 100
                else:
                    total, cur = total + (cur or 1) * 1000, 0.0
                prev_digit = False
            else:
                if prev_digit:
                    break
                cur += num_value(t, v)
                prev_digit = is_digit(t)
                strong = strong or prev_digit
            j += 1
        spans.append((i, j, total + cur, strong))
        i = j
    return spans


def aliases_for(row):
    names = [row["name"]] + [a for a in (row.get("aliases") or "").split(",") if a.strip()]
    stripped = " ".join(w for w in row["name"].lower().split() if w not in HONORIFICS)
    return list({n for n in names + [stripped] if n})


def _score(chunk, alias, loose=False):
    a = to_roman(alias)  # a Devanagari alias ("आलू") is compared in Roman letters too
    pc, pa = phonetic(chunk, loose), phonetic(a, loose)
    ratio = lambda x, y: difflib.SequenceMatcher(None, x, y).ratio()  # noqa: E731
    # "ai" and "e" are often the same sound ("मैगी" maigii, "મેગી" megii), so try both readings.
    score = max(ratio(chunk, norm(a)), ratio(pc, pa), ratio(pc.replace("ai", "e"), pa.replace("ai", "e")))
    if len(pa) >= 4 and pc.startswith(pa) and len(pc) - len(pa) <= 5:
        score = max(score, 0.9)  # a name with a case ending: "rameshukku", "rameshne"
    return score


def best_match(tokens, table, used, cutoff, ignore=None, loose=False):
    """Fuzzy-match 1-2 word chunks against {id: [aliases]}.

    Returns (id, start, end, score, ambiguous_with_id_or_None)."""
    ignore = vocab().ignore if ignore is None else ignore
    found = {}
    for n in (2, 1):
        for s in range(len(tokens) - n + 1):
            if any(k in used for k in range(s, s + n)):
                continue
            chunk = norm("".join(tokens[s:s + n]))
            if len(chunk) < 3 or tokens[s] in ignore:
                continue
            for ident, aliases in table.items():
                score = max(_score(chunk, a, loose) for a in aliases)
                if score >= cutoff and score > found.get(ident, (0,))[0]:
                    found[ident] = (score, s, s + n)
    if not found:
        return None
    ranked = sorted(found.items(), key=lambda kv: -kv[1][0])
    top_id, (score, s, e) = ranked[0]
    rival = None
    if len(ranked) > 1:
        r_id, (r_score, r_s, r_e) = ranked[1]
        if score - r_score < 0.05 and r_s < e and s < r_e:
            rival = r_id
    return top_id, s, e, score, rival


def detect_kind(tokens, v=None):
    v = v or vocab()
    t = set(tokens)
    if "?" in t or t & v.question:
        return "query"
    if t & v.stock:
        return "stock_in"
    if "ne" in t and t & v.pay:
        return "payment"
    if t & v.udhari:
        return "udhari"
    if t & v.pay:
        return "payment"
    if t & v.sale:
        return "sale"
    return "unknown"


def detect_query(tokens, has_customer, has_item, v=None):
    v = v or vocab()
    t = set(tokens)
    if t & v.q_reorder:
        return "reorder"
    if t & v.q_low or ("stock" in t and has_item is False):
        return "item_stock" if has_item else "low_stock"
    if t & Q_SELLING:
        return "top_selling"
    if has_customer and t & v.q_dues:
        return "dues_customer"
    if t & Q_OLDEST_A and t & Q_OLDEST_B:
        return "top_owing"
    if t & v.q_summary:
        return "summary"
    if has_customer and not has_item:
        return "dues_customer"  # a question that names a customer is about what they owe
    return "unknown"


def parse(text, customers, items, lang=None):
    """customers: list of dicts (id, name, aliases). items: list of dicts (id, name, unit, price, aliases).
    lang: the owner's language (i18n.LANGS); adds that language's words for this request."""
    v = vocab(lang)
    tokens = tokenize(text)
    out = {"raw": text, "kind": detect_kind(tokens, v), "query": None, "customer_id": None,
           "customer_name": None, "new_customer": None, "item_id": None, "item_name": None,
           "new_item": None, "qty": 0, "unit": None, "amount": 0, "mode": "cash",
           "ask": None, "price": None}
    if UPI_WORDS & set(tokens):
        out["mode"] = "upi"
    used = set()

    cm = best_match(tokens, {c["id"]: aliases_for(c) for c in customers}, used, 0.78, v.ignore, v.loose)
    if cm:
        cid, s, e, _, rival = cm
        used.update(range(s, e))
        cust = next(c for c in customers if c["id"] == cid)
        out.update(customer_id=cid, customer_name=cust["name"])
        if rival:
            other = next(c for c in customers if c["id"] == rival)
            out["ask"] = f"{cust['name']} ya {other['name']}?"
            out["ask_key"] = "q_rival"
            out["ask_names"] = [(cust["name"], cust.get("aliases") or ""), (other["name"], other.get("aliases") or "")]
    im = best_match(tokens, {i["id"]: aliases_for(i) for i in items}, used, 0.8, v.ignore, v.loose)
    item_start = None
    if im:
        iid, s, e, _, _ = im
        used.update(range(s, e))
        item_start = s
        item = next(i for i in items if i["id"] == iid)
        out.update(item_id=iid, item_name=item["name"], unit=item["unit"], price=item["price"])

    if out["kind"] == "query":
        out["query"] = detect_query(tokens, bool(cm), bool(im), v)
        return out

    qty_set = False
    for s, e, value, strong in find_numbers(tokens, v):
        nxt = tokens[e] if e < len(tokens) else ""
        before_item = item_start is not None and (e == item_start or
                                                   (nxt in v.units and e + 1 == item_start))
        if not (strong or nxt in v.units or nxt in v.currency or before_item):
            continue
        if nxt in v.units and not qty_set:
            out["qty"], out["unit"], qty_set = value, v.units[nxt], True
        elif before_item and not qty_set and nxt not in v.currency:
            out["qty"], qty_set = value, True
        elif not out["amount"]:
            out["amount"] = value
    if out["item_id"] and out["kind"] in ("sale", "udhari") and not out["amount"] and out["qty"]:
        out["amount"] = round(out["qty"] * out["price"], 2)

    if out["kind"] in ("udhari", "payment") and not out["customer_id"]:
        cand = []
        for k, tok in enumerate(tokens):
            if tok in MARKERS:
                cand = [w for w in tokens[max(0, k - 2):k] if w not in v.ignore]
                break
        out["new_customer"] = " ".join(w.title() for w in cand) or None
    if out["kind"] == "stock_in" and not out["item_id"]:
        words = [w for w in tokens if w not in v.ignore and not is_digit(w)]
        out["new_item"] = words[0].title() if words else None
    if not out["ask"]:
        out["ask"] = missing(out)
        out["ask_key"] = missing_key(out)
    return out


def missing_key(o):
    """The same check as missing(), as a reply key for i18n.py."""
    k = o["kind"]
    checks = [(k == "unknown", "q_unknown"),
              (k in ("udhari", "payment") and not (o["customer_id"] or o["new_customer"]), "q_who"),
              (k in ("udhari", "payment") and not o["amount"], "q_amount"),
              (k == "sale" and not o["item_id"], "q_sale_item"), (k == "sale" and not o["qty"], "q_sale_qty"),
              (k == "stock_in" and not (o["item_id"] or o["new_item"]), "q_stock_item"),
              (k == "stock_in" and not o["qty"], "q_stock_qty")]
    return next((key for hit, key in checks if hit), None)


def missing(o):
    k = o["kind"]
    if k == "unknown":
        return "Samajh nahi aaya. Dobara bolein, jaise 'Ramesh ko 200 udhari'."
    if k in ("udhari", "payment") and not (o["customer_id"] or o["new_customer"]):
        return "Kiska hisaab hai? Naam batayein."
    if k in ("udhari", "payment") and not o["amount"]:
        return "Kitne rupaye?"
    if k == "sale" and not o["item_id"]:
        return "Kya becha? Saaman ka naam batayein."
    if k == "sale" and not o["qty"]:
        return "Kitna becha?"
    if k == "stock_in" and not (o["item_id"] or o["new_item"]):
        return "Kaun sa saaman aaya?"
    if k == "stock_in" and not o["qty"]:
        return "Kitna aaya?"
    return None
