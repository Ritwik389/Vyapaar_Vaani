"""Secondary features: trust score and credit limit, reorder suggestions, reminders, statements.

All numbers come from plain code over the ledger. Nothing here calls a language model."""
import html
import math
from urllib.parse import quote

from . import db, report


def trust(con, customer_id):
    """Explainable 0-100 score and a suggested credit limit. Indicative only: the owner decides."""
    row = next((d for d in report.dues(con) if d["customer_id"] == customer_id), None)
    due, oldest = (row["due"], row["oldest_days"]) if row else (0, 0)
    paid_recently = con.execute(
        "SELECT COUNT(*) FROM txns WHERE voided=0 AND kind='payment' AND customer_id=? AND ts>=?",
        (customer_id, db.now(30))).fetchone()[0] > 0
    age_pen = min(40, oldest)
    open_pen = min(30, due / 50)
    bonus = 10 if paid_recently else 0
    score = max(0, min(100, round(100 - age_pen - open_pen + bonus)))
    reasons = []
    if age_pen:
        reasons.append(f"-{age_pen:g} purana baaki ({oldest} din)")
    if open_pen:
        reasons.append(f"-{open_pen:.0f} abhi ₹{due:g} baaki")
    if bonus:
        reasons.append("+10 pichle 30 din mein paisa diya")
    return {"score": score, "limit": score * 10, "due": due, "reasons": reasons or ["koi baaki nahi"]}


def credit_warning(con, customer_id, amount):
    """A one-line caution if this udhari would push the customer past the suggested limit."""
    if not customer_id:
        return None
    t = trust(con, customer_id)
    if t["due"] + amount > t["limit"]:
        return (f"Dhyan: pehle se ₹{t['due']:g} baaki hai, suggested limit ₹{t['limit']}. "
                f"Phir bhi likhna hai?")
    return None


def reorder(con, days=14, cover_days=7):
    """Items to order: recent sales speed times cover days, plus what is needed to reach the minimum."""
    since = db.now(days)
    out = []
    for i in con.execute("SELECT * FROM items ORDER BY name"):
        sold = con.execute(
            "SELECT COALESCE(SUM(qty),0) FROM txns WHERE voided=0 AND item_id=? AND kind IN ('sale','udhari') AND ts>=?",
            (i["id"], since)).fetchone()[0]
        per_day = sold / days
        on_shelf = max(i["stock"], 0)  # sold more than was recorded: the shelf is empty, not negative
        need = max(per_day * cover_days, i["min_stock"]) - on_shelf
        if need > 0:
            out.append({"item_id": i["id"], "name": i["name"], "unit": i["unit"], "stock": i["stock"],
                        "per_day": round(per_day, 2), "suggest_qty": math.ceil(need),
                        "days_left": round(on_shelf / per_day, 1) if per_day else None})
    return sorted(out, key=lambda r: (r["days_left"] is None, r["days_left"] or 0))


def reminder(con, customer_id, shop_name, upi):
    """A polite, pre-filled WhatsApp reminder. The owner sends it; nothing is sent automatically."""
    d = next((x for x in report.dues(con) if x["customer_id"] == customer_id), None)
    if not d:
        return None
    pay = (f"\nPaise dene ke liye: upi://pay?pa={upi}&pn={quote(shop_name)}&am={d['due']:g}&cu=INR"
           if upi else "")
    msg = (f"Namaste {d['name']}, {shop_name} ke khaate mein ₹{d['due']:g} baaki hai "
           f"({d['oldest_days']} din se). Suvidha ho to bhej dein. Dhanyavaad.{pay}")
    return {"message": msg, "wa_link": f"https://wa.me/{d['phone']}?text={quote(msg)}"}


# Shared look for the server-rendered pages (customer confirm page, statement): same tokens as the app.
PAGE_CSS = """
:root{--ink:#1f2a5a;--saffron:#f59e0b;--soft:#fff4d6;--green:#15803d;--bg:#fbf7ee;--line:#ece4d2;--muted:#6b7280}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:#111827;font-family:system-ui,"Noto Sans Devanagari","Segoe UI",Roboto,sans-serif}
.sheet{max-width:640px;margin:32px auto;padding:24px 20px;background:#fff;border:1px solid var(--line);
  border-radius:20px;box-shadow:0 6px 24px rgba(31,42,90,.08)}
@media (max-width:680px){.sheet{margin:16px;border-radius:16px}}
.eyebrow{margin:0 0 4px;color:var(--muted);font-size:13px;letter-spacing:.06em;text-transform:uppercase;font-weight:600}
h1{margin:0 0 12px;font-size:24px;line-height:1.25;color:var(--ink)}
.amount{font-size:44px;font-weight:800;margin:8px 0;color:var(--ink);font-variant-numeric:tabular-nums}
.muted{color:var(--muted)} .small{font-size:13px}
.yes{width:100%;min-height:56px;margin:16px 0 8px;font:inherit;font-size:20px;font-weight:700;color:#fff;
  background:var(--green);border:0;border-radius:14px;cursor:pointer}
.yes:focus-visible{outline:3px solid var(--saffron);outline-offset:3px}
.tick{width:64px;height:64px;border-radius:50%;background:var(--green);color:#fff;font-size:36px;
  display:grid;place-items:center;margin:4px 0 12px}
table{width:100%;border-collapse:collapse;font-size:15px;font-variant-numeric:tabular-nums}
th,td{text-align:left;padding:10px 6px;border-bottom:1px solid var(--line)}
th{color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.04em}
td.num,th.num{text-align:right}
.total{display:flex;justify-content:space-between;align-items:baseline;margin-top:16px;padding:14px 16px;
  background:var(--soft);border-radius:14px;font-size:18px}
.total b{font-size:26px;color:var(--ink)}
.print{margin-top:16px;padding:10px 16px;font:inherit;border:1px solid var(--line);border-radius:12px;background:#fff;cursor:pointer}
@media print{body{background:#fff}.sheet{border:0;box-shadow:none;margin:0}.print{display:none}}
"""


def statement_html(con, customer_id, shop_name):
    """A printable account statement with a running balance."""
    c = con.execute("SELECT * FROM customers WHERE id=?", (customer_id,)).fetchone()
    if not c:
        return None
    rows, bal = [], 0.0
    for t in con.execute("SELECT * FROM txns WHERE customer_id=? AND voided=0 AND kind IN ('udhari','payment')"
                         " ORDER BY ts, id", (customer_id,)):
        bal += t["amount"] if t["kind"] == "udhari" else -t["amount"]
        rows.append(f"<tr><td>{html.escape(t['ts'][:10])}</td><td>{html.escape(t['kind'])}</td>"
                    f"<td class=num>{t['amount']:g}</td><td>{'haan' if t['cust_confirmed'] else ''}</td>"
                    f"<td class=num>{bal:g}</td></tr>")
    return (f"<!doctype html><html lang=hi><head><meta charset=utf-8>"
            f"<meta name=viewport content='width=device-width,initial-scale=1'>"
            f"<title>Statement - {html.escape(c['name'])}</title><style>{PAGE_CSS}</style></head><body>"
            f"<main class=sheet><p class=eyebrow>{html.escape(shop_name)}</p>"
            f"<h1>Khata: {html.escape(c['name'])}</h1>"
            f"<table><tr><th>Date</th><th>Type</th><th class=num>Amount</th><th>Customer confirmed</th>"
            f"<th class=num>Balance</th></tr>{''.join(rows)}</table>"
            f"<div class=total><span>Baaki</span><b>₹{bal:g}</b></div>"
            f"<p class='muted small'>Cancelled entries are not shown; see the audit log.</p>"
            f"<button class=print onclick='window.print()'>Print / PDF</button></main></body></html>")
