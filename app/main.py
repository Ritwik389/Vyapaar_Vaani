"""VyapaarVaani API: voice -> transcript -> draft -> owner says 'haan' -> saved + audited."""
import datetime as dt
import hashlib
import hmac
import html
import logging
import os
import time
import uuid
from collections import OrderedDict, defaultdict, deque
from contextlib import asynccontextmanager
from urllib.parse import quote

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import db, extras, i18n, nlu, report, wispr

log = logging.getLogger("vyapaarvaani")


@asynccontextmanager
async def lifespan(_):
    db.init()
    if not owner_pin():
        log.warning("OWNER_PIN is not set: anyone who can open this URL can read and change the ledger. "
                    "Set OWNER_PIN before putting real customers on a public deployment.")
    yield


app = FastAPI(title="VyapaarVaani", lifespan=lifespan)
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")  # Vite build output lives here
DRAFTS = OrderedDict()  # draft_id -> parsed entry waiting for the owner's "haan"
MAX_DRAFTS = 200        # oldest unconfirmed drafts are forgotten, so memory stays bounded on a public URL
MAX_AUDIO_B64 = 4_000_000  # about 3 MB of WAV, roughly 90 seconds of speech
_CALLS = defaultdict(deque)  # (bucket, client ip) -> recent call times (rate limits)
COOKIE = "vv_owner"


def fmt(n):
    return f"{n:g}"


def env_value(name, default=""):
    """An env var, treating the .env.example placeholders ('your_...', 'yourshop@upi') as unset."""
    v = os.getenv(name, "").strip()
    return default if not v or v.lower().startswith("your") else v


def shop():
    return {"name": env_value("SHOP_NAME", "Demo Kirana"), "upi": env_value("SHOP_UPI_ID")}


def demo_mode():
    return os.getenv("DEMO_MODE", "").strip().lower() in ("1", "true", "yes")


def public_base(request):
    """Base for links sent to customers: PUBLIC_URL when set (deployments), else the request's own URL."""
    return (os.getenv("PUBLIC_URL", "").strip() or str(request.base_url)).rstrip("/")


def rate_limited(ip, bucket="transcribe", limit=None):
    """True when this IP made `limit` calls in this bucket during the last minute."""
    if limit is None:
        limit = int(os.getenv("TRANSCRIBE_PER_MIN", "30") or 30)
    calls, now = _CALLS[(bucket, ip)], time.monotonic()
    while calls and now - calls[0] > 60:
        calls.popleft()
    if len(calls) >= limit:
        return True
    calls.append(now)
    return False


def client_ip(request):
    return request.client.host if request.client else "?"


def cloud_allowed(request):
    """The cloud AI tier is rate limited per visitor; over the limit the edge AI or the rules answer."""
    if not nlu.cloud_tier():
        return False
    return not rate_limited(client_ip(request), "llm", int(os.getenv("LLM_PER_MIN", "30") or 30))


def owner_pin():
    return env_value("OWNER_PIN")


def owner_cookie_value():
    con = db.connect()
    key = db.secret(con)
    con.close()
    return hmac.new(key.encode(), f"owner:{owner_pin()}".encode(), hashlib.sha256).hexdigest()


def is_owner(request):
    return not owner_pin() or hmac.compare_digest(request.cookies.get(COOKIE, ""), owner_cookie_value())


def err(status, key, lang=i18n.DEFAULT, code=None):
    """An error reply whose message is in the owner's language."""
    body = {"message": i18n.render(lang, key), "detail": i18n.render(lang, key)}
    if code:
        body["error"] = code
    return JSONResponse(body, status_code=status)


def assistant_name():
    return os.getenv("ASSISTANT_NAME", "Mitthu").strip() or "Mitthu"


def spoken_time(value):
    """When an entry saved offline was actually spoken, in the server's clock. None if missing,
    unreadable or in the future, in which case the confirm time is used as before."""
    if not value:
        return None
    try:
        t = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if t.tzinfo:
        t = t.astimezone().replace(tzinfo=None)
    if t > dt.datetime.now() + dt.timedelta(minutes=5):
        return None
    return t.isoformat(timespec="seconds")


def _names(con):
    """id -> aliases for customers and items, so names can be written in the owner's script."""
    return ({r["id"]: r["aliases"] for r in con.execute("SELECT id, aliases FROM customers")},
            {r["id"]: r["aliases"] for r in con.execute("SELECT id, aliases FROM items")})


def readback(d, lang=i18n.DEFAULT, aliases=({}, {})):
    """(text to show, text to speak) for a draft, e.g. 'Sharma ji, ₹500 udhari. Sahi hai?'."""
    cust_aliases, item_aliases = aliases
    who = i18n.Name(d["customer_name"] or d["new_customer"] or "", cust_aliases.get(d["customer_id"], ""))
    item = i18n.Qty(d["qty"], d["unit"], i18n.Name(d["item_name"] or d["new_item"] or "", item_aliases.get(d["item_id"], "")))
    amt = i18n.Money(d["amount"])
    if d["kind"] == "udhari":
        if d["item_id"]:
            return i18n.both(lang, "rb_udhari_item", who=who, amt=amt, item=item)
        return i18n.both(lang, "rb_udhari", who=who, amt=amt)
    if d["kind"] == "payment":
        return i18n.both(lang, "rb_payment", who=who, amt=amt, mode=i18n.Mode(d["mode"]))
    if d["kind"] == "sale":
        return i18n.both(lang, "rb_sale", item=item, amt=amt)
    return i18n.both(lang, "rb_stock", item=item)


def answer(con, d, lang=i18n.DEFAULT):
    """(text to show, text to speak) for a spoken question. Every figure comes from the database."""
    say = lambda key, **p: i18n.both(lang, key, **p)  # noqa: E731
    cust_aliases, item_aliases = _names(con)
    who = lambda cid, name: i18n.Name(name, cust_aliases.get(cid, ""))  # noqa: E731
    item = lambda row: i18n.Name(row["name"], row["aliases"] if "aliases" in row.keys() else item_aliases.get(row["id"], ""))  # noqa: E731
    q = d["query"]
    if q == "dues_customer" and d["customer_id"]:
        due = next((x["due"] for x in report.dues(con) if x["customer_id"] == d["customer_id"]), 0)
        person = who(d["customer_id"], d["customer_name"])
        return say("a_due", who=person, amt=i18n.Money(due)) if due else say("a_nodue", who=person)
    if q == "top_owing":
        owed = report.dues(con)
        if not owed:
            return say("a_none_owing")
        o = owed[0]
        return say("a_top_owing", who=who(o["customer_id"], o["name"]), days=o["oldest_days"], amt=i18n.Money(o["due"]))
    if q == "top_selling":
        top = report.top_selling(con)
        if not top:
            return say("a_no_sales")
        ids = {r["name"]: r["id"] for r in con.execute("SELECT id, name FROM items")}
        return say("a_top_selling", list=i18n.Many(
            i18n.Sold(i18n.Name(t["name"], item_aliases.get(ids.get(t["name"]), "")), t["qty"], t["unit"]) for t in top[:3]))
    if q == "item_stock" and d["item_id"]:
        i = con.execute("SELECT * FROM items WHERE id=?", (d["item_id"],)).fetchone()
        return say("a_item_stock", item=item(i), qty=i["stock"], unit=i18n.Unit(i["unit"]), min=i["min_stock"])
    if q == "low_stock":
        _, low, _, expiring = report.stock_flags(con)
        text, spoken = say("a_low", list=i18n.Many(i18n.Name(i["name"], i["aliases"]) for i in low)) if low else say("a_all_ok")
        if expiring:
            et, es = say("a_expiring", list=i18n.Many(i18n.Name(i["name"], i["aliases"]) for i in expiring))
            text, spoken = text + et, spoken + es
        return text, spoken
    if q == "reorder":
        r = extras.reorder(con)
        if not r:
            return say("a_no_reorder")
        return say("a_reorder", list=i18n.Many(
            i18n.Need(i18n.Name(x["name"], item_aliases.get(x["item_id"], "")), x["suggest_qty"], x["unit"]) for x in r[:4]))
    if q == "summary":
        b = report.build(con, lang)
        return b["speak"], b["say"]
    return say("a_unknown")


class Text(BaseModel):
    text: str = Field(max_length=500)
    spoken_at: str | None = None  # set only for entries recorded offline and replayed later
    lang: str = i18n.DEFAULT     # the owner's language for replies (see i18n.LANGS)


class Audio(BaseModel):
    audio: str
    languages: list[str] = Field(default=["hi", "en"], max_length=5)
    lang: str = i18n.DEFAULT


class Draft(BaseModel):
    draft_id: str
    lang: str = i18n.DEFAULT


class Command(BaseModel):
    text: str = Field(max_length=300)
    lang: str = i18n.DEFAULT


class Login(BaseModel):
    pin: str = Field(max_length=64)
    lang: str = i18n.DEFAULT


# Pages and APIs that stay open with OWNER_PIN set: the app shell, its status, logging in, and the
# customer's own confirm page (reached by an unguessable link from WhatsApp).
OPEN_PATHS = ("/api/status", "/api/login")


@app.middleware("http")
async def owner_only(request: Request, call_next):
    path = request.url.path
    guarded = (path.startswith("/api/") and path not in OPEN_PATHS) or path.startswith("/s/")
    if guarded and not is_owner(request):
        return err(401, "e_login", i18n.norm_lang(request.query_params.get("lang", "")), "login")
    return await call_next(request)


NO_CACHE = {"Cache-Control": "no-cache"}


@app.get("/")
def index():
    if not os.path.exists("static/index.html"):  # front end not built yet (local dev without npm run build)
        return HTMLResponse("<h2>VyapaarVaani</h2><p>Front end not built. Run <code>npm install &amp;&amp; "
                            "npm run build</code> in frontend/, or use docker compose up --build.</p>")
    return FileResponse("static/index.html", headers=NO_CACHE)


# The service worker must be served from the root so it can control "/" and open the app offline.
@app.get("/sw.js")
def service_worker():
    if not os.path.exists("static/sw.js"):
        raise HTTPException(404, "Front end not built")
    return FileResponse("static/sw.js", media_type="text/javascript", headers=NO_CACHE)


@app.get("/api/status")
def status(request: Request):
    return {"wispr_configured": bool(wispr.api_key()),
            "upi_configured": bool(shop()["upi"]), "shop": shop()["name"],
            "assistant_name": assistant_name(), "demo_mode": demo_mode(),
            "nlu": nlu.status(), "pin_required": bool(owner_pin()), "logged_in": is_owner(request)}


@app.post("/api/login")
def login(body: Login, request: Request):
    lang = i18n.norm_lang(body.lang)
    if not owner_pin():
        return {"ok": True}
    if rate_limited(client_ip(request), "login", 5):
        return err(429, "e_rate", lang, "rate_limited")
    if not hmac.compare_digest(body.pin.strip(), owner_pin()):
        return err(401, "e_pin", lang, "bad_pin")
    out = JSONResponse({"ok": True})
    out.set_cookie(COOKIE, owner_cookie_value(), max_age=30 * 86400, httponly=True, samesite="lax",
                   secure=request.url.scheme == "https" or request.headers.get("x-forwarded-proto") == "https")
    return out


@app.post("/api/transcribe")
async def transcribe(body: Audio, request: Request):
    lang = i18n.norm_lang(body.lang)
    if len(body.audio) > MAX_AUDIO_B64:
        return err(413, "e_too_long", lang, "too_long")
    if rate_limited(client_ip(request)):
        return err(429, "e_rate", lang, "rate_limited")
    con = db.connect()
    names = [r["name"] for r in con.execute("SELECT name FROM customers UNION SELECT name FROM items")]
    names.append(assistant_name())  # so the assistant's name is spelled the same way every time
    con.close()
    try:
        data = await wispr.transcribe(body.audio, body.languages, names)
    except wispr.KeyNotSet:
        return err(503, "e_no_key", lang, "key_not_set")
    except wispr.Unreachable:  # no internet: the browser keeps the recording and sends it again later
        return err(503, "e_offline", lang, "offline")
    except httpx.HTTPError as e:
        log.warning("Wispr Flow error: %s", e)  # details stay in the server log, not in the reply
        return err(502, "e_voice_failed", lang, "wispr_failed")
    return {"text": data.get("text", ""), "language": data.get("detected_language")}


@app.post("/api/parse")
def parse_text(body: Text, request: Request):
    con = db.connect()
    customers = [dict(r) for r in con.execute("SELECT id, name, aliases FROM customers")]
    items = [dict(r) for r in con.execute("SELECT * FROM items")]
    lang = i18n.norm_lang(body.lang)
    d, engine = nlu.understand(body.text, customers, items, lang, allow_cloud=cloud_allowed(request))
    d["engine"] = engine
    if d["kind"] == "query":
        text, say = answer(con, d, lang)
        con.close()
        return {"type": "answer", "text": text, "say": say, "engine": engine}
    warning = warning_say = None
    if d["kind"] == "udhari":
        warning = extras.credit_warning(con, d["customer_id"], d["amount"], lang)
        warning_say = extras.credit_warning(con, d["customer_id"], d["amount"], i18n.say_lang(lang), spoken=True)
    aliases = _names(con)
    con.close()
    if d["ask"]:
        names = [i18n.Name(n, a) for n, a in d.get("ask_names", [])]
        args = {"a": names[0], "b": names[1]} if d.get("ask_key") == "q_rival" else {}
        text, say = i18n.both(lang, d.get("ask_key") or "q_unknown", **args)
        return {"type": "clarify", "text": text, "say": say, "draft": d, "engine": engine}
    d["spoken_at"] = spoken_time(body.spoken_at)
    d["lang"] = lang  # the WhatsApp message to the customer uses the same language
    draft_id = uuid.uuid4().hex[:8]
    DRAFTS[draft_id] = d
    while len(DRAFTS) > MAX_DRAFTS:
        DRAFTS.popitem(last=False)
    text, say = readback(d, lang, aliases)
    return {"type": "draft", "draft_id": draft_id, "draft": d, "readback": text, "warning": warning,
            "speak": f"{text} {warning}" if warning else text,
            "say": f"{say} {warning_say}" if warning_say else say, "engine": engine}


@app.post("/api/command")
def mitthu_command(body: Command, request: Request):
    """A Mitthu command its word rules did not catch. Only navigation, reading and questions: never saving."""
    con = db.connect()
    customers = [dict(r) for r in con.execute("SELECT id, name, aliases FROM customers")]
    con.close()
    return nlu.command(body.text, customers, i18n.norm_lang(body.lang), allow_cloud=cloud_allowed(request))


@app.post("/api/commit")
def commit(body: Draft, request: Request):
    d = DRAFTS.pop(body.draft_id, None)
    if not d:
        return err(404, "e_draft_expired", i18n.norm_lang(body.lang))
    con = db.connect()
    cid, iid = d["customer_id"], d["item_id"]
    if not cid and d["new_customer"]:
        # Two drafts can name the same new customer; the second one reuses the row the first created.
        row = con.execute("SELECT id FROM customers WHERE name=? COLLATE NOCASE", (d["new_customer"],)).fetchone()
        if row:
            cid = row["id"]
        else:
            cid = con.execute("INSERT INTO customers(name, stmt_token) VALUES(?,?)",
                              (d["new_customer"], db.new_token())).lastrowid
            db.log(con, "add_customer", cid, d["new_customer"])
    if not iid and d["new_item"]:
        row = con.execute("SELECT id FROM items WHERE name=? COLLATE NOCASE", (d["new_item"],)).fetchone()
        if row:
            iid = row["id"]
        else:
            iid = con.execute("INSERT INTO items(name,unit) VALUES(?,?)",
                              (d["new_item"], d["unit"] or "piece")).lastrowid
            db.log(con, "add_item", iid, d["new_item"])
    token = db.new_token() if d["kind"] == "udhari" else None
    spoken = d.get("spoken_at")  # offline entries keep the time they were spoken, so dues ageing stays right
    txn_id = db.add_txn(con, d["kind"], cid, iid, d["qty"], d["amount"], d["mode"], d["raw"], token, ts=spoken,
                        lang=d.get("lang", i18n.DEFAULT), note=f" engine={d.get('engine', 'rules')}")
    if spoken:
        db.log(con, "offline_entry", txn_id, f"spoken {spoken}, confirmed {db.now()}")
    con.commit()
    out = {"ok": True, "txn_id": txn_id}
    if token:
        cust = con.execute("SELECT * FROM customers WHERE id=?", (cid,)).fetchone()
        link = f"{public_base(request)}/c/{token}"
        upi = shop()["upi"]
        lang = d.get("lang", i18n.DEFAULT)
        pay = (f"upi://pay?pa={upi}&pn={quote(shop()['name'])}&am={fmt(d['amount'])}&cu=INR"
               if upi else i18n.render(lang, "upi_not_set"))
        msg = i18n.render(lang, "wa_udhari", who=i18n.Name(cust["name"], cust["aliases"]), shop=shop()["name"],
                          amt=i18n.Money(d["amount"]), link=link, pay=pay)
        out.update(confirm_url=link, message=msg,
                   wa_link=f"https://wa.me/{cust['phone']}?text={quote(msg)}")
    con.close()
    return out


@app.post("/api/cancel")
def cancel(body: Draft):
    DRAFTS.pop(body.draft_id, None)
    return {"ok": True}


@app.post("/api/void/{txn_id}")
def void(txn_id: int, reason: str = "owner request", lang: str = i18n.DEFAULT):
    con = db.connect()
    ok = db.void_txn(con, txn_id, reason)
    con.commit()
    con.close()
    if not ok:
        return err(404, "e_entry_gone", i18n.norm_lang(lang))
    return {"ok": True}


@app.get("/api/state")
def state():
    con = db.connect()
    items, low, _, expiring = report.stock_flags(con)
    recent = [dict(r) for r in con.execute(
        "SELECT t.*, c.name AS customer, i.name AS item, i.unit AS unit FROM txns t"
        " LEFT JOIN customers c ON c.id=t.customer_id LEFT JOIN items i ON i.id=t.item_id"
        " ORDER BY t.id DESC LIMIT 25")]
    db.ensure_stmt_tokens(con)
    con.commit()
    customers = [{"id": r["id"], "name": r["name"], "aliases": r["aliases"], "statement": f"/s/{r['stmt_token']}"}
                 for r in con.execute("SELECT id,name,aliases,stmt_token FROM customers ORDER BY name")]
    # Phone numbers stay on the server: the WhatsApp links that need them are built here.
    dues = [{k: v for k, v in d.items() if k != "phone"} for d in report.dues(con)]
    out = {"customers": customers, "dues": dues, "items": items, "recent": recent,
           "low": [i["name"] for i in low], "expiring": [i["name"] for i in expiring]}
    con.close()
    return out


@app.get("/api/audit")
def audit():
    con = db.connect()
    rows = [dict(r) for r in con.execute("SELECT * FROM audit ORDER BY id DESC LIMIT 50")]
    con.close()
    return rows


@app.get("/api/report")
def get_report(lang: str = i18n.DEFAULT):
    con = db.connect()
    out = report.build(con, i18n.norm_lang(lang))
    con.close()
    if out.get("oldest"):
        out["oldest"] = {k: v for k, v in out["oldest"].items() if k != "phone"}
    return out


@app.get("/api/trust/{customer_id}")
def get_trust(customer_id: int, lang: str = i18n.DEFAULT):
    con = db.connect()
    out = extras.trust(con, customer_id, i18n.norm_lang(lang))
    con.close()
    return out


@app.get("/api/reorder")
def get_reorder():
    con = db.connect()
    out = extras.reorder(con)
    con.close()
    return out


@app.get("/api/reminder/{customer_id}")
def get_reminder(customer_id: int, lang: str = i18n.DEFAULT):
    con = db.connect()
    out = extras.reminder(con, customer_id, shop()["name"], shop()["upi"], i18n.norm_lang(lang))
    con.close()
    if not out:
        return err(404, "e_no_due", i18n.norm_lang(lang))
    return out


@app.get("/s/{token}")
def statement(token: str, lang: str = i18n.DEFAULT):
    """A customer's statement, by an unguessable link (ids could be counted). Owner only when OWNER_PIN is set."""
    lang = i18n.norm_lang(lang)
    con = db.connect()
    row = con.execute("SELECT id FROM customers WHERE stmt_token=?", (token,)).fetchone()
    page = extras.statement_html(con, row["id"], shop()["name"], lang) if row else None
    con.close()
    if page is None:
        return HTMLResponse(f"<p>{html.escape(i18n.render(lang, 'e_not_found'))}</p>", status_code=404)
    return HTMLResponse(page)


def confirm_page(body, title="VyapaarVaani", lang=i18n.DEFAULT):
    """The customer's own page, opened from WhatsApp. Same look as the app; every value is escaped."""
    return HTMLResponse(
        f"<!doctype html><html lang={i18n.html_lang(lang)}><head><meta charset=utf-8>"
        "<meta name=viewport content='width=device-width,initial-scale=1'><meta name=robots content=noindex>"
        f"<title>{html.escape(title)}</title><style>{extras.PAGE_CSS}</style></head>"
        f"<body><main class=sheet>{body}</main></body></html>")


@app.get("/c/{token}")
def customer_page(token: str, lang: str = ""):
    """In the language the WhatsApp message used; ?lang=xx shows another one."""
    con = db.connect()
    t = con.execute("SELECT t.*, c.name, c.aliases FROM txns t JOIN customers c ON c.id=t.customer_id"
                    " WHERE t.token=?", (token,)).fetchone()
    con.close()
    lang = i18n.norm_lang(lang or (t["lang"] if t and t["lang"] else i18n.DEFAULT))
    say = lambda key, **p: html.escape(i18n.render(lang, key, **p))  # noqa: E731
    page = lambda body: confirm_page(body, lang=lang)  # noqa: E731
    shop_name = html.escape(shop()["name"])
    if not t:
        return page(f"<h1>{say('cp_not_found_h')}</h1><p class=muted>{say('cp_not_found_p')}</p>")
    who, amt = i18n.Name(t["name"], t["aliases"]), i18n.Money(t["amount"])
    head = f"<p class=eyebrow>{shop_name}</p>"
    if t["voided"]:
        return page(f"{head}<h1>{say('cp_cancel_h')}</h1><p>{say('cp_cancel_p', who=who, amt=amt)}</p>")
    if t["cust_confirmed"]:
        return page(f"{head}<div class=tick><svg width=34 height=34 viewBox='0 0 24 24' fill=none stroke=currentColor stroke-width=2.5 stroke-linecap=round stroke-linejoin=round aria-hidden=true><path d='M5 12.5l4.5 4.5L19 7.5'/></svg></div><h1>{say('cp_thanks_h', who=who)}</h1>"
                    f"<p>{say('cp_thanks_p', amt=amt)}</p>")
    return page(
        f"{head}<h1>{say('cp_ask_h', who=who)}</h1><p class=amount>₹{html.escape(fmt(t['amount']))}</p>"
        f"<p class=muted>{say('cp_written', date=t['ts'][:10])}</p>"
        f"<form method=post><button class=yes>{say('cp_yes')}</button></form>"
        f"<p class=muted small>{say('cp_wrong')}</p>")


@app.post("/c/{token}")
def customer_confirm(token: str, lang: str = ""):
    con = db.connect()
    t = con.execute("SELECT id FROM txns WHERE token=? AND voided=0 AND cust_confirmed=0", (token,)).fetchone()
    if t:  # confirming twice, or a cancelled entry, changes nothing and logs nothing
        con.execute("UPDATE txns SET cust_confirmed=1 WHERE id=?", (t["id"],))
        db.log(con, "customer_confirmed", t["id"], "via link", actor="customer")
        con.commit()
    con.close()
    return customer_page(token, lang)


@app.post("/api/demo/reset")
def demo_reset():
    """Only with DEMO_MODE=1 (public demo deployments): wipe the shop and load the demo data again."""
    if not demo_mode():
        raise HTTPException(404, "Not found")
    con = db.connect()
    con.executescript("DROP TABLE IF EXISTS txns; DROP TABLE IF EXISTS audit; DROP TABLE IF EXISTS items;"
                      " DROP TABLE IF EXISTS customers; DROP TABLE IF EXISTS settings;")
    con.close()
    DRAFTS.clear()
    db.init()
    return {"ok": True}
