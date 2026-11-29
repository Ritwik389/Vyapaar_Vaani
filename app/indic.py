"""Script helpers for Indian languages. Plain code, no external service.

The Unicode blocks of the main Indic scripts (Devanagari, Bengali, Gurmukhi, Gujarati, Oriya, Tamil, Telugu,
Kannada, Malayalam) share one layout inherited from ISCII: the same letter sits at the same offset in each
128-character block. That makes three conversions cheap:

- any Indic script -> Devanagari (shift the block), then Devanagari -> Roman letters (`to_roman`), so the
  parser can match "ரமேஷுக்கு" or "રમેશ" against a customer named "Ramesh";
- Roman -> Devanagari (`roman_to_devanagari`), so a Hindi voice says "Sharma ji" as "शर्मा जी" instead of
  spelling out Latin letters;
- Devanagari -> another Indic script (`devanagari_to_script`), checked letter by letter, so names can be
  shown and spoken in Tamil or Bengali script. When a letter does not exist in the target script, the
  caller gets None and keeps the Roman spelling.
"""
import re
import unicodedata

DEVA = 0x0900
SCRIPT_BASE = {"hi": 0x0900, "mr": 0x0900, "bn": 0x0980, "pa": 0x0A00, "gu": 0x0A80,
               "ta": 0x0B80, "te": 0x0C00, "kn": 0x0C80, "ml": 0x0D00}

# Letters that have no slot-for-slot twin, mapped by hand to Devanagari.
_SPECIAL_TO_DEVA = {
    "ൺ": "ण्", "ൻ": "न्", "ർ": "र्", "ൽ": "ल्", "ൾ": "ळ्", "ൿ": "क्",  # Malayalam chillu
    "ੰ": "ं", "ੱ": "", "ੲ": "", "ੳ": "", "ੵ": "",  # Gurmukhi tippi, addak, bearers
    "ৎ": "त्", "ৰ": "र", "ৱ": "व",  # Bengali khanda ta, Assamese ra and wa
    "ௗ": "", "ൗ": "", "ౕ": "", "ౖ": "", "ೕ": "", "ೖ": "",  # length marks
}


def to_devanagari_script(text):
    """Shift Bengali, Gurmukhi, Gujarati, Oriya, Tamil, Telugu, Kannada and Malayalam letters to Devanagari."""
    out = []
    for ch in text:
        cp = ord(ch)
        if ch in _SPECIAL_TO_DEVA:
            out.append(_SPECIAL_TO_DEVA[ch])
        elif 0x0980 <= cp <= 0x0D7F:
            off = cp & 0x7F
            out.append(str(off - 0x66) if 0x66 <= off <= 0x6F else chr(DEVA + off))  # native digits to 0-9
        else:
            out.append(ch)
    return "".join(out)


# ---- Devanagari -> Roman (for matching, not for display) ----
_VOWELS = {"अ": "a", "आ": "aa", "इ": "i", "ई": "ii", "उ": "u", "ऊ": "uu", "ऋ": "ri", "ए": "e", "ऐ": "ai",
           "ओ": "o", "औ": "au", "ऑ": "o", "ऎ": "e", "ऒ": "o"}
_MATRAS = {"ा": "aa", "ि": "i", "ी": "ii", "ु": "u", "ू": "uu", "ृ": "ri", "े": "e", "ै": "ai", "ो": "o",
           "ौ": "au", "ॉ": "o", "ॆ": "e", "ॊ": "o"}
_CONSONANTS = {"क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "n", "च": "ch", "छ": "chh", "ज": "j", "झ": "jh",
               "ञ": "n", "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n", "त": "t", "थ": "th", "द": "d",
               "ध": "dh", "न": "n", "ऩ": "n", "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m", "य": "y",
               "र": "r", "ऱ": "r", "ल": "l", "ळ": "l", "ऴ": "l", "व": "v", "श": "sh", "ष": "sh", "स": "s", "ह": "h",
               "क़": "q", "ख़": "kh", "ग़": "g", "ज़": "z", "ड़": "r", "ढ़": "rh", "फ़": "f", "य़": "y"}
_NUKTA = {"ज": "z", "फ": "f", "ड": "r", "ढ": "rh", "क": "q", "ख": "kh", "ग": "g", "य": "y", "स": "sh", "ल": "l"}
_MARKS = {"ं": "n", "ँ": "n", "ः": "h"}


def deva_to_roman(word):
    """Rough Devanagari to Roman: 'शर्मा' -> 'sharmaa', 'रमेश' -> 'ramesh'. Good enough for fuzzy matching."""
    out, i, n = [], 0, len(word)
    while i < n:
        ch = word[i]
        if ch in _CONSONANTS:
            base = _CONSONANTS[ch]
            if i + 1 < n and word[i + 1] == "़":  # nukta: ज़ -> z, फ़ -> f, ड़ -> r
                base = _NUKTA.get(ch, base)
                i += 1
            nxt = word[i + 1] if i + 1 < n else ""
            if nxt in _MATRAS:
                out.append(base + _MATRAS[nxt])
                i += 2
                continue
            if nxt == "्":  # virama: no vowel
                out.append(base)
                i += 2
                continue
            out.append(base + ("a" if nxt else ""))  # inherent 'a', dropped at the end of a word
        elif ch in _VOWELS:
            out.append(_VOWELS[ch])
        elif ch in _MARKS:
            out.append(_MARKS[ch])
        i += 1
    return "".join(out)


INDIC_WORD = re.compile(r"[ऀ-ॣ॰-ॿ]+")  # a Devanagari word, no danda, no digits


def to_roman(text):
    """Any Indic-script text to Roman letters, word by word; other characters are kept."""
    return INDIC_WORD.sub(lambda m: deva_to_roman(m.group()), to_devanagari_script(text))


# ---- Roman -> Devanagari (for a Hindi or Marathi voice and display) ----
_R_CONS = [("chh", "छ"), ("kh", "ख"), ("gh", "घ"), ("ch", "च"), ("jh", "झ"), ("th", "थ"), ("dh", "ध"),
           ("ph", "फ"), ("bh", "भ"), ("sh", "श"), ("k", "क"), ("g", "ग"), ("j", "ज"), ("t", "त"), ("d", "द"),
           ("n", "न"), ("p", "प"), ("b", "ब"), ("m", "म"), ("y", "य"), ("r", "र"), ("l", "ल"), ("v", "व"),
           ("w", "व"), ("s", "स"), ("h", "ह"), ("f", "फ़"), ("z", "ज़"), ("q", "क"), ("x", "क्स"), ("c", "क")]
_R_VOW = [("aa", "आ", "ा"), ("ai", "ऐ", "ै"), ("au", "औ", "ौ"), ("ee", "ई", "ी"), ("ii", "ई", "ी"),
          ("oo", "ऊ", "ू"), ("uu", "ऊ", "ू"), ("a", "अ", ""), ("i", "इ", "ि"), ("u", "उ", "ु"),
          ("e", "ए", "े"), ("o", "ओ", "ो")]
_LETTERS = {"a": "ए", "b": "बी", "c": "सी", "d": "डी", "e": "ई", "f": "एफ़", "g": "जी", "h": "एच", "i": "आई",
            "j": "जे", "k": "के", "l": "एल", "m": "एम", "n": "एन", "o": "ओ", "p": "पी", "q": "क्यू", "r": "आर",
            "s": "एस", "t": "टी", "u": "यू", "v": "वी", "w": "डब्ल्यू", "x": "एक्स", "y": "वाई", "z": "ज़ेड"}
_WORDS = {"ji": "जी", "bhai": "भाई", "didi": "दीदी", "aunty": "आंटी", "uncle": "अंकल"}


def _match(word, i, table):
    for entry in table:
        if word.startswith(entry[0], i):
            return entry
    return None


def roman_word_to_devanagari(word):
    w = word.lower()
    if not w.isalpha():
        return word
    if w in _WORDS:
        return _WORDS[w]
    if len(w) == 1:
        return _LETTERS.get(w, word)
    out, i, n = [], 0, len(w)
    while i < n:
        c = _match(w, i, _R_CONS)
        if c:
            i += len(c[0])
            out.append(c[1])
            v = _match(w, i, _R_VOW)
            if v:
                i += len(v[0])
                if v[0] == "a" and i == n and len(w) > 2:
                    out.append("ा")  # a final 'a' in a name is long: Sharma, Geeta, Sunita
                else:
                    out.append(v[2])
            elif i < n and _match(w, i, _R_CONS):
                out.append("्")  # consonant cluster: श + र् + म
            continue
        v = _match(w, i, _R_VOW)
        if v:
            i += len(v[0])
            out.append(v[1])
            continue
        i += 1  # anything else is dropped
    return "".join(out)


def roman_to_devanagari(text):
    """'Sharma ji' -> 'शर्मा जी', 'Ramesh' -> 'रमेश', 'Parle-G' -> 'पर्ले-जी'."""
    return re.sub(r"[A-Za-z]+", lambda m: roman_word_to_devanagari(m.group()), text)


# ---- Devanagari -> another Indic script ----
_NO_ASPIRATES = {"ख": "क", "ग": "क", "घ": "क", "छ": "च", "झ": "ज", "ठ": "ट", "ड": "ट", "ढ": "ट", "थ": "त",
                 "द": "त", "ध": "त", "फ": "प", "ब": "प", "भ": "प"}
_FIXUPS = {
    "ta": {**_NO_ASPIRATES, "श": "ष", "ं": "न्", "ँ": "न्", "ः": "", "ृ": "्रि", "ऋ": "रि", "ॉ": "ो", "ऑ": "ओ", "़": ""},
    "te": {"ॉ": "ो", "ऑ": "ओ", "़": ""},
    "kn": {"ॉ": "ो", "ऑ": "ओ", "़": ""},
    "ml": {"ॉ": "ो", "ऑ": "ओ", "़": ""},
    "bn": {"व": "ब", "ळ": "ल", "ॉ": "ो", "ऑ": "ओ"},
    "pa": {"ष": "श", "ृ": "्रि", "ऋ": "रि", "ॉ": "ो", "ऑ": "ओ", "्": ""},  # Gurmukhi rarely shows the virama
    "gu": {},
}


def devanagari_to_script(text, lang):
    """Devanagari text in another Indic script, or None if any letter has no equivalent there."""
    base = SCRIPT_BASE.get(lang)
    if base is None:
        return None
    if base == DEVA:
        return text
    text = unicodedata.normalize("NFD", text)  # split precomposed nukta letters (ज़ -> ज + ़)
    fix = _FIXUPS.get(lang, {})
    text = "".join(fix.get(ch, ch) for ch in text)
    if lang in ("ta", "te", "kn", "ml"):
        # These scripts write a final consonant with an explicit virama ("ரமேஷ்"), or it reads "ramesha".
        text = re.sub("([\u0915-\u0939])(?![\u093C-\u094D\u0962\u0963\u0900-\u0903])(?=[^\u0900-\u097F]|$)", "\\1्", text)
    out = []
    for ch in text:
        cp = ord(ch)
        if DEVA <= cp <= 0x097F and ch not in "।॥":
            new = chr(base + (cp - DEVA))
            try:
                unicodedata.name(new)
            except ValueError:
                return None  # this script has no such letter: keep the Roman spelling
            out.append(new)
        else:
            out.append(ch)
    return unicodedata.normalize("NFC", "".join(out))
