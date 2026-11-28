"""Rule-based Hinglish parser: transcript text -> structured entry.

It needs no API key. It matches words against the shop's own customers and items,
so a small, known vocabulary does the work instead of open-ended understanding.
"""
import difflib
import re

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
STOCK_WORDS = {"aaye", "aaya", "aayi", "mangaya", "mangwaya", "received", "restock"}
PAY_WORDS = {"diye", "diya", "jama", "chuka", "chukaya", "wapas", "paid", "mile", "mila"}
UDHARI_WORDS = {"udhari", "udhar", "udhaar", "credit"}
SALE_WORDS = {"becha", "beche", "bechi", "bech", "bika", "bik", "sold", "sale"}
QUESTION_WORDS = {"kitna", "kitne", "kitni", "kaun", "kab", "kya", "kaunsa", "kisne",
                  "who", "what", "when", "which", "how"}
MARKERS = {"ka", "ki", "ke", "ko", "ne", "se"}
UPI_WORDS = {"upi", "gpay", "phonepe", "paytm"}
HONORIFICS = {"ji", "bhai", "bhaiya", "didi", "aunty", "uncle"}
IGNORE_AS_NAME = (set(NUM_WORDS) | set(MULT) | set(UNITS) | CURRENCY | STOCK_WORDS | PAY_WORDS
                  | UDHARI_WORDS | SALE_WORDS | QUESTION_WORDS | MARKERS | UPI_WORDS
                  | {"aur", "hai", "hain", "baaki", "likh", "do", "karo", "ka", "bhi"})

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
}


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


# Devanagari to Roman letters, so names spoken in Hindi ("शर्मा जी", "रमेश") still match the shop's
# customers and items. The browser's hi-IN recogniser and Wispr Flow can both return Devanagari.
_VOWELS = {"अ": "a", "आ": "aa", "इ": "i", "ई": "ii", "उ": "u", "ऊ": "uu", "ऋ": "ri", "ए": "e", "ऐ": "ai",
           "ओ": "o", "औ": "au", "ऑ": "o"}
_MATRAS = {"ा": "aa", "ि": "i", "ी": "ii", "ु": "u", "ू": "uu", "ृ": "ri", "े": "e", "ै": "ai", "ो": "o",
           "ौ": "au", "ॉ": "o"}
_CONSONANTS = {"क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "n", "च": "ch", "छ": "chh", "ज": "j", "झ": "jh",
               "ञ": "n", "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n", "त": "t", "थ": "th", "द": "d",
               "ध": "dh", "न": "n", "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m", "य": "y", "र": "r",
               "ल": "l", "ळ": "l", "व": "v", "श": "sh", "ष": "sh", "स": "s", "ह": "h"}
_NUKTA = {"ज": "z", "फ": "f", "ड": "r", "ढ": "rh", "क": "q", "ख": "kh", "ग": "g"}
_MARKS = {"ं": "n", "ँ": "n", "ः": "h"}
_DEV_WORD = re.compile(r"[\u0900-\u0963\u0970-\u097F]+")  # one Devanagari word (no danda, no digits)


def transliterate(word):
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


def phonetic(s):
    """A spelling-tolerant key: 'aaluu' and 'aloo' both become 'alu', 'geeta' and 'giitaa' become 'gita'."""
    s = norm(s)
    for a, b in (("aa", "a"), ("ee", "i"), ("ii", "i"), ("oo", "u"), ("uu", "u"), ("ph", "f"), ("w", "v")):
        s = s.replace(a, b)
    return re.sub(r"(.)\1+", r"\1", s)


def tokenize(text):
    text = text.translate(str.maketrans("०१२३४५६७८९", "0123456789")).lower()
    # Whole Devanagari words only: known words map to their Roman form, names are transliterated.
    # (Replacing substrings broke names: "दिनेश" contains "ने".)
    text = _DEV_WORD.sub(lambda m: f" {DEVANAGARI.get(m.group(), transliterate(m.group()))} ", text)
    text = text.replace("₹", " rs ").replace(",", "")
    text = re.sub(r"(\d)([a-z])", r"\1 \2", text)
    return re.findall(r"[a-z0-9][a-z0-9\-\.]*|\?", text)


def is_digit(tok):
    return re.fullmatch(r"\d+(\.\d+)?", tok) is not None


def num_value(tok):
    return float(tok) if is_digit(tok) else NUM_WORDS.get(tok)


def find_numbers(tokens):
    """Return (start, end, value, strong) for each run like '2', 'do sau', 'paanch sau pachaas'."""
    spans, i = [], 0
    while i < len(tokens):
        if num_value(tokens[i]) is None and tokens[i] not in MULT:
            i += 1
            continue
        j, total, cur, strong, prev_digit = i, 0.0, 0.0, False, False
        while j < len(tokens) and (num_value(tokens[j]) is not None or tokens[j] in MULT):
            t = tokens[j]
            if t in MULT:
                strong = True
                if MULT[t] == 100:
                    cur = (cur or 1) * 100
                else:
                    total, cur = total + (cur or 1) * 1000, 0.0
                prev_digit = False
            else:
                if prev_digit:
                    break
                cur += num_value(t)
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


def best_match(tokens, table, used, cutoff):
    """Fuzzy-match 1-2 word chunks against {id: [aliases]}.

    Returns (id, start, end, score, ambiguous_with_id_or_None)."""
    found = {}
    for n in (2, 1):
        for s in range(len(tokens) - n + 1):
            if any(k in used for k in range(s, s + n)):
                continue
            chunk = norm("".join(tokens[s:s + n]))
            if len(chunk) < 3 or tokens[s] in IGNORE_AS_NAME:
                continue
            for ident, aliases in table.items():
                score = max(max(difflib.SequenceMatcher(None, chunk, norm(a)).ratio(),
                                difflib.SequenceMatcher(None, phonetic(chunk), phonetic(a)).ratio())
                            for a in aliases)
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


def detect_kind(tokens):
    t = set(tokens)
    if "?" in t or t & QUESTION_WORDS:
        return "query"
    if t & STOCK_WORDS:
        return "stock_in"
    if "ne" in t and t & PAY_WORDS:
        return "payment"
    if t & UDHARI_WORDS:
        return "udhari"
    if t & PAY_WORDS:
        return "payment"
    if t & SALE_WORDS:
        return "sale"
    return "unknown"


def detect_query(tokens, has_customer, has_item):
    t = set(tokens)
    if t & {"mangwana", "mangwao", "mangwaana", "reorder"}:
        return "reorder"
    if t & {"khatam", "low", "kam"} or ("stock" in t and has_item is False):
        return "item_stock" if has_item else "low_stock"
    if t & {"bika", "bik", "bikta", "bechi", "sold"}:
        return "top_selling"
    if has_customer and t & {"baaki", "kitna", "dues", "dena", "udhari"}:
        return "dues_customer"
    if t & {"sabse", "zyada", "kaun"} and t & {"din", "purana", "baaki", "paisa", "udhari", "nahi"}:
        return "top_owing"
    if t & {"aaj", "hisaab", "summary", "kamaya"}:
        return "summary"
    return "unknown"


def parse(text, customers, items):
    """customers: list of dicts (id, name, aliases). items: list of dicts (id, name, unit, price, aliases)."""
    tokens = tokenize(text)
    out = {"raw": text, "kind": detect_kind(tokens), "query": None, "customer_id": None,
           "customer_name": None, "new_customer": None, "item_id": None, "item_name": None,
           "new_item": None, "qty": 0, "unit": None, "amount": 0, "mode": "cash",
           "ask": None, "price": None}
    if UPI_WORDS & set(tokens):
        out["mode"] = "upi"
    used = set()

    cm = best_match(tokens, {c["id"]: aliases_for(c) for c in customers}, used, 0.78)
    if cm:
        cid, s, e, _, rival = cm
        used.update(range(s, e))
        cust = next(c for c in customers if c["id"] == cid)
        out.update(customer_id=cid, customer_name=cust["name"])
        if rival:
            other = next(c for c in customers if c["id"] == rival)
            out["ask"] = f"{cust['name']} ya {other['name']}?"
    im = best_match(tokens, {i["id"]: aliases_for(i) for i in items}, used, 0.8)
    item_start = None
    if im:
        iid, s, e, _, _ = im
        used.update(range(s, e))
        item_start = s
        item = next(i for i in items if i["id"] == iid)
        out.update(item_id=iid, item_name=item["name"], unit=item["unit"], price=item["price"])

    if out["kind"] == "query":
        out["query"] = detect_query(tokens, bool(cm), bool(im))
        return out

    qty_set = False
    for s, e, value, strong in find_numbers(tokens):
        nxt = tokens[e] if e < len(tokens) else ""
        before_item = item_start is not None and (e == item_start or
                                                   (nxt in UNITS and e + 1 == item_start))
        if not (strong or nxt in UNITS or nxt in CURRENCY or before_item):
            continue
        if nxt in UNITS and not qty_set:
            out["qty"], out["unit"], qty_set = value, UNITS[nxt], True
        elif before_item and not qty_set and nxt not in CURRENCY:
            out["qty"], qty_set = value, True
        elif not out["amount"]:
            out["amount"] = value
    if out["item_id"] and out["kind"] in ("sale", "udhari") and not out["amount"] and out["qty"]:
        out["amount"] = round(out["qty"] * out["price"], 2)

    if out["kind"] in ("udhari", "payment") and not out["customer_id"]:
        cand = []
        for k, tok in enumerate(tokens):
            if tok in MARKERS:
                cand = [w for w in tokens[max(0, k - 2):k] if w not in IGNORE_AS_NAME]
                break
        out["new_customer"] = " ".join(w.title() for w in cand) or None
    if out["kind"] == "stock_in" and not out["item_id"]:
        words = [w for w in tokens if w not in IGNORE_AS_NAME and not is_digit(w)]
        out["new_item"] = words[0].title() if words else None
    if not out["ask"]:
        out["ask"] = missing(out)
    return out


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
