"""Understanding what the owner said: cloud AI, then edge AI, then the rule-based parser.

1. Cloud AI (best quality, needs internet): any OpenAI-compatible chat API. The default is the Hugging Face
   router with a free token (HF_TOKEN). Groq, Gemini or OpenRouter work by changing three env vars.
2. Edge AI (no internet): the same API served on the shop's own machine, for example Ollama
   (LOCAL_LLM_URL=http://localhost:11434/v1).
3. Rules (always there): app/parser.py. With no AI configured the app behaves exactly as before.

The model only reads the sentence. Code checks every value it returns, matches names to the shop's own
customers and items, and does all the arithmetic. Nothing is saved until the owner says "haan".

Privacy: the cloud tier never gets the customer list, phone numbers, balances or history. Names of the
shop's customers in the sentence are replaced with placeholders ("Customer A") before it is sent and
mapped back here. The edge tier runs on the shop's machine, so it may see the customer list.
"""
import hashlib
import json
import os
import re
import time
from collections import OrderedDict

import httpx

from . import parser

KINDS = {"udhari", "payment", "sale", "stock_in", "query"}
QUERIES = {"dues_customer", "top_owing", "top_selling", "item_stock", "low_stock", "reorder", "summary"}
UNITS = {"kg", "packet", "litre", "dozen", "piece"}
COMMANDS = {"nav", "customer", "read_report", "ask", "dictate", "help", "back", "sleep"}
PAGES = {"stock": "Stock", "report": "Report", "audit": "Audit", "khata": "Khata"}
MAX_VALUE = 10_000_000
BREAK_SECONDS = 60     # a tier that failed to connect is skipped for this long
CACHE_SIZE = 256

transport = None       # tests put an httpx.MockTransport here
_down = {}             # tier name -> time.monotonic() until which it is skipped
_cache = OrderedDict()


class Tier:
    def __init__(self, name, url, key, model, private, timeout):
        self.name, self.url, self.key, self.model = name, url.rstrip("/"), key, model
        self.private, self.timeout = private, timeout


def _env(name, default=""):
    v = os.getenv(name, "").strip()
    return default if not v or v.lower().startswith("your") else v


def cloud_tier():
    key = _env("LLM_API_KEY") or _env("HF_TOKEN")
    if not key:
        return None
    return Tier("cloud", _env("LLM_BASE_URL", "https://router.huggingface.co/v1"), key,
                _env("LLM_MODEL", "meta-llama/Llama-3.3-70B-Instruct"), False, float(_env("LLM_TIMEOUT", "6")))


def edge_tier():
    url = _env("LOCAL_LLM_URL")
    if not url:
        return None
    return Tier("edge", url, _env("LOCAL_LLM_KEY", "local"), _env("LOCAL_LLM_MODEL", "qwen2.5:3b"), True,
                float(_env("LOCAL_LLM_TIMEOUT", "15")))


def status():
    return {"cloud": cloud_tier() is not None, "edge": edge_tier() is not None}


# ---------------------------------------------------------------- talking to a model

def _loads(content):
    """The JSON object in a reply, also when the model wrapped it in ``` fences or added words."""
    m = re.search(r"\{.*\}", content or "", re.S)
    if not m:
        raise ValueError("no JSON in reply")
    out = json.loads(m.group())
    if not isinstance(out, dict):
        raise ValueError("reply is not an object")
    return out


def chat_json(tier, system, user):
    body = {"model": tier.model, "temperature": 0, "max_tokens": 300,
            "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    headers = {"Authorization": f"Bearer {tier.key}"}
    with httpx.Client(timeout=tier.timeout, transport=transport) as client:
        r = client.post(f"{tier.url}/chat/completions", json=body, headers=headers)
        if r.status_code == 400:  # some providers do not support JSON mode: ask again without it
            body.pop("response_format")
            r = client.post(f"{tier.url}/chat/completions", json=body, headers=headers)
    r.raise_for_status()
    return _loads(r.json()["choices"][0]["message"]["content"])


def _ask(tier, system, user):
    """One model call with the circuit breaker and cache. None when the tier is down or the reply is bad."""
    if _down.get(tier.name, 0) > time.monotonic():
        return None
    key = hashlib.sha256(json.dumps([tier.name, tier.model, system, user]).encode()).hexdigest()
    if key in _cache:
        _cache.move_to_end(key)
        return _cache[key]
    try:
        out = chat_json(tier, system, user)
    except (httpx.TransportError, httpx.HTTPStatusError):
        _down[tier.name] = time.monotonic() + BREAK_SECONDS  # offline, bad key or overloaded: skip for a while
        return None
    except (ValueError, KeyError, IndexError, TypeError):
        return None
    _cache[key] = out
    while len(_cache) > CACHE_SIZE:
        _cache.popitem(last=False)
    return out


# ---------------------------------------------------------------- privacy

_PHONE = re.compile(r"\+?\d[\d \-]{8,}\d")


def mask_phones(text):
    """Runs of 10 or more digits (phone numbers) never leave the server."""
    return _PHONE.sub(lambda m: "[number]" if sum(ch.isdigit() for ch in m.group()) >= 10 else m.group(), text)


def mask_customers(text, customers, lang=None):
    """Replace words that name one of the shop's customers with "Customer A", "Customer B"...

    Works word by word on the original text, so the rest of the sentence stays in its own script.
    Returns (masked text, {placeholder: customer id})."""
    v = parser.vocab(lang)
    table = {c["id"]: parser.aliases_for(c) for c in customers}
    words = text.split()
    labels, out, i = {}, [], 0
    while i < len(words):
        hit = None
        for n in (2, 1):
            if i + n > len(words):
                continue
            toks = [t for w in words[i:i + n] for t in parser.tokenize(w)]
            if not toks or toks[0] in v.ignore or toks[0] in parser.HONORIFICS:
                continue
            m = parser.best_match(toks, table, set(), 0.78, v.ignore, v.loose)
            if m and m[1] == 0 and m[2] == len(toks):
                hit = (m[0], n)
                break
        if hit:
            cid, n = hit
            label = next((k for k, x in labels.items() if x == cid), None)
            if not label:
                label = f"Customer {chr(ord('A') + len(labels))}"
                labels[label] = cid
            out.append(label)
            i += n
            if i < len(words) and set(parser.tokenize(words[i])) & parser.HONORIFICS:
                i += 1  # "Sharma ji" / "शर्मा जी": the honorific goes with the name
        else:
            out.append(words[i])
            i += 1
    return " ".join(out), labels


# ---------------------------------------------------------------- matching names back

def _match(name, rows, cutoff, lang=None):
    """The id of the row whose name or alias best matches `name`, or None."""
    if not name or not rows:
        return None
    exact = next((r["id"] for r in rows if r["name"].lower() == str(name).strip().lower()), None)
    if exact:
        return exact
    toks = parser.tokenize(str(name))
    if not toks:
        return None
    v = parser.vocab(lang)
    m = parser.best_match(toks, {r["id"]: parser.aliases_for(r) for r in rows}, set(), cutoff, set(), v.loose)
    return m[0] if m else None


def _clean_name(s):
    s = re.sub(r"\s+", " ", str(s or "")).strip(" .,'\"")
    if not s or len(s) > 40 or re.search(r"\d", s) or s.lower().startswith("customer "):
        return None
    return s.title() if s.isascii() else s


def _num(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return 0
    return x if 0 < x <= MAX_VALUE else 0


def _spoken_numbers(text, lang):
    """Every number the rules can read in the sentence ("2", "do sau", "500"), and whether any digit is there."""
    v = parser.vocab(lang)
    toks = parser.tokenize(text)
    values = {round(val, 2) for _, _, val, _ in parser.find_numbers(toks, v)}
    return values, any(parser.is_digit(t) for t in toks)


# ---------------------------------------------------------------- entries and questions

ENTRY_PROMPT = """You read one sentence that a shopkeeper in India said to their ledger app. It can be in any Indian \
language, Hinglish or English, in Roman or native script. Reply with one JSON object only:
{"kind": "udhari|payment|sale|stock_in|query|unknown", "query": "dues_customer|top_owing|top_selling|item_stock|\
low_stock|reorder|summary|null", "customer": "label or null", "new_customer": "name or null", "item": "catalogue name \
or null", "new_item": "name or null", "qty": number or null, "unit": "kg|packet|litre|dozen|piece|null", \
"amount": number or null, "mode": "cash|upi"}
- udhari: a customer took goods or money on credit. payment: a customer paid money back. sale: an item was sold for \
cash. stock_in: goods arrived at the shop. query: a question.
- query types: dues_customer = how much one customer owes; top_owing = who has the oldest due; top_selling = what \
sells most; item_stock = stock of one item; low_stock = what is running out or expiring; reorder = what to order; \
summary = today's account.
- customer: copy one label from KNOWN CUSTOMERS exactly if the sentence is about them. new_customer: a person's \
name that is not in the list (udhari or payment only).
- item: one name from CATALOGUE if mentioned. new_item: only for stock_in of something not in the catalogue.
- amount is in rupees; qty is how much of the item. Number words: dhai/adhai = 2.5, dedh/derh = 1.5, sava = 1.25, \
paune = 0.75 (so "dhai sau" = 250, "dedh hazaar" = 1500). Never invent a number: use null if none was said.
- mode is upi if paid by UPI, GPay, PhonePe or Paytm, else cash.
Examples:
"Customer A ko dhai sau udhari" -> {"kind":"udhari","customer":"Customer A","amount":250,"mode":"cash"}
"Customer B ne derh sau GPay kiye" -> {"kind":"payment","customer":"Customer B","amount":150,"mode":"upi"}
"do kilo aloo beche" -> {"kind":"sale","item":"Aloo","qty":2,"unit":"kg"}
"Customer A எவ்வளவு தர வேண்டும்?" -> {"kind":"query","query":"dues_customer","customer":"Customer A"}"""

COMMAND_PROMPT = """You map one voice command for a shop ledger app to JSON. It can be in any Indian language, \
Hinglish or English. Reply with one JSON object only:
{"type": "nav|customer|read_report|ask|dictate|help|back|sleep|unknown", "page": "stock|report|audit|khata|null", \
"customer": "label or null"}
nav = open a screen (stock = goods and inventory, report = business report, audit = history of changes, \
khata = credit book / home). customer = open one customer's account page (copy their label from KNOWN CUSTOMERS). \
read_report = read today's summary aloud. ask = a question about dues, stock or sales. dictate = the owner wants to \
dictate a new entry. help = what can you do. back = go back. sleep = stop listening. Otherwise unknown."""


def _context(tier, text, customers, items, lang):
    """(sentence for the model, customer lines, {label: id}). The cloud tier gets placeholders only."""
    if tier.private:
        return text, [c["name"] for c in customers], {}
    masked, labels = mask_customers(mask_phones(text), customers, lang)
    return masked, list(labels), labels


def _customer(value, labels, customers, lang):
    if not value:
        return None
    if value in labels:
        return labels[value]
    return _match(value, customers, 0.78, lang)


def extract_entry(tier, text, customers, items, lang=None):
    """A draft in parser.parse()'s shape from one model, or None to try the next tier."""
    sent, names, labels = _context(tier, text, customers, items, lang)
    catalogue = "; ".join(f"{i['name']} ({i['unit']}{', ' + i['aliases'] if i.get('aliases') else ''})" for i in items)
    user = f"KNOWN CUSTOMERS: {', '.join(names) or 'none'}\nCATALOGUE: {catalogue or 'none'}\nSENTENCE: {sent}"
    r = _ask(tier, ENTRY_PROMPT, user)
    if not r or r.get("kind") not in KINDS:
        return None
    out = {"raw": text, "kind": r["kind"], "query": None, "customer_id": None, "customer_name": None,
           "new_customer": None, "item_id": None, "item_name": None, "new_item": None, "qty": 0, "unit": None,
           "amount": 0, "mode": "upi" if str(r.get("mode", "")).lower() == "upi" else "cash", "ask": None,
           "price": None, "ask_key": None}
    if parser.UPI_WORDS & set(parser.tokenize(text)):
        out["mode"] = "upi"

    cid = _customer(r.get("customer"), labels, customers, lang)
    if not cid and r.get("new_customer"):
        cid = _customer(r["new_customer"], labels, customers, lang)  # a "new" name the shop already has
        if not cid and out["kind"] in ("udhari", "payment"):
            out["new_customer"] = _clean_name(r["new_customer"])
    if cid:
        cust = next(c for c in customers if c["id"] == cid)
        out.update(customer_id=cid, customer_name=cust["name"])
    iid = _match(r.get("item"), items, 0.8, lang) or _match(r.get("new_item"), items, 0.8, lang)
    if iid:
        it = next(i for i in items if i["id"] == iid)
        out.update(item_id=iid, item_name=it["name"], unit=it["unit"], price=it["price"])
    elif out["kind"] == "stock_in":
        out["new_item"] = _clean_name(r.get("new_item"))

    if out["kind"] == "query":
        out["query"] = r.get("query") if r.get("query") in QUERIES else "unknown"
        return out

    out["qty"], out["amount"] = _num(r.get("qty")), _num(r.get("amount"))
    unit = str(r.get("unit") or "").lower()
    if not out["unit"] and unit in UNITS:
        out["unit"] = unit
    if out["item_id"] and out["kind"] in ("sale", "udhari") and not out["amount"] and out["qty"]:
        out["amount"] = round(out["qty"] * out["price"], 2)
    # Guard against invented numbers: when the owner said digits, the model's numbers must be ones the
    # sentence contains (or quantity times price). Word numbers like "dhai sau" are left to the model.
    said, has_digits = _spoken_numbers(mask_phones(text), lang)  # a phone number is not an amount
    if has_digits:
        priced = round(out["qty"] * (out["price"] or 0), 2)
        if out["amount"] and round(out["amount"], 2) not in said and out["amount"] != priced:
            return None
        if out["qty"] and round(out["qty"], 2) not in said:
            return None
    out["ask"], out["ask_key"] = parser.missing(out), parser.missing_key(out)
    return out


def understand(text, customers, items, lang=None, allow_cloud=True):
    """(draft, engine): the first tier that gives a usable answer. engine is cloud, edge or rules."""
    for tier, ok in ((cloud_tier(), allow_cloud), (edge_tier(), True)):
        if tier and ok:
            d = extract_entry(tier, text, customers, items, lang)
            if d:
                return d, tier.name
    return parser.parse(text, customers, items, lang), "rules"


def command(text, customers, lang=None, allow_cloud=True):
    """A Mitthu command the word rules missed, as {type, ...} like intents.js, plus engine.

    It can only navigate, read or hand a question on. It never confirms or cancels an entry."""
    for tier, ok in ((cloud_tier(), allow_cloud), (edge_tier(), True)):
        if not (tier and ok):
            continue
        sent, names, labels = _context(tier, text, customers, [], lang)
        r = _ask(tier, COMMAND_PROMPT, f"KNOWN CUSTOMERS: {', '.join(names) or 'none'}\nCOMMAND: {sent}")
        if not r or r.get("type") not in COMMANDS:
            continue
        t = r["type"]
        if t == "nav":
            if r.get("page") in PAGES:
                return {"type": "nav", "name": r["page"], "label": PAGES[r["page"]], "engine": tier.name}
            continue
        if t == "customer":
            cid = _customer(r.get("customer"), labels, customers, lang)
            if cid:
                c = next(c for c in customers if c["id"] == cid)
                return {"type": "customer", "id": cid, "label": c["name"], "engine": tier.name}
            continue
        if t == "ask":
            return {"type": "ask", "text": text, "engine": tier.name}
        return {"type": t, "engine": tier.name}
    return {"type": "unknown", "engine": "rules"}
