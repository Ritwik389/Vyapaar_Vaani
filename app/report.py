"""Dues, stock and audit numbers. All arithmetic is plain code, never a language model."""
import datetime as dt
import json

from . import db
from .i18n import DEFAULT, Many, Money, Name, both


def ledger(con):
    """FIFO: payments clear the oldest udhari first.

    Returns ({customer_id: [open entries]}, [days taken to fully collect each cleared entry])."""
    rows = con.execute("SELECT * FROM txns WHERE voided=0 AND kind IN ('udhari','payment')"
                       " ORDER BY ts, id").fetchall()
    open_by, collected = {}, []
    for t in rows:
        queue = open_by.setdefault(t["customer_id"], [])
        if t["kind"] == "udhari":
            queue.append({"ts": t["ts"], "left": t["amount"]})
            continue
        pay = t["amount"]
        while pay > 0 and queue:
            used = min(pay, queue[0]["left"])
            queue[0]["left"] -= used
            pay -= used
            if queue[0]["left"] <= 0:
                days = (dt.datetime.fromisoformat(t["ts"]) -
                        dt.datetime.fromisoformat(queue[0]["ts"])).days
                collected.append(max(days, 0))
                queue.pop(0)
    return open_by, collected


def age_days(ts):
    return (dt.datetime.now() - dt.datetime.fromisoformat(ts)).days


def dues(con):
    open_by, _ = ledger(con)
    names = {r["id"]: dict(r) for r in con.execute("SELECT * FROM customers")}
    out = []
    for cid, entries in open_by.items():
        due = sum(e["left"] for e in entries)
        if due > 0 and cid in names:
            out.append({"customer_id": cid, "name": names[cid]["name"], "phone": names[cid]["phone"],
                        "due": due, "oldest_days": max(age_days(e["ts"]) for e in entries)})
    return sorted(out, key=lambda d: -d["oldest_days"])


def top_selling(con, days=7):
    since = db.now(days)
    return [dict(r) for r in con.execute(
        "SELECT i.name, i.unit, SUM(t.qty) AS qty FROM txns t JOIN items i ON i.id=t.item_id"
        " WHERE t.voided=0 AND t.kind IN ('sale','udhari') AND t.ts>=?"
        " GROUP BY i.id ORDER BY qty DESC LIMIT 5", (since,))]


def stock_flags(con):
    soon = (dt.date.today() + dt.timedelta(days=7)).isoformat()
    items = [dict(r) for r in con.execute("SELECT * FROM items ORDER BY name")]
    low = [i for i in items if i["stock"] <= i["min_stock"]]
    out = [i for i in items if i["stock"] <= 0]
    expiring = [i for i in items if i["expiry"] and i["expiry"] <= soon]
    return items, low, out, expiring


def build(con, lang=DEFAULT):
    owed = dues(con)
    open_by, collected = ledger(con)
    outstanding = sum(d["due"] for d in owed)
    aged30 = sum(e["left"] for q in open_by.values() for e in q
                 if e["left"] > 0 and age_days(e["ts"]) > 30)
    ud = con.execute("SELECT COUNT(*), SUM(cust_confirmed) FROM txns"
                     " WHERE voided=0 AND kind='udhari'").fetchone()
    pay = con.execute("SELECT COUNT(*), SUM(mode='upi') FROM txns"
                      " WHERE voided=0 AND kind='payment'").fetchone()
    _, low, out, expiring = stock_flags(con)
    voids = con.execute("SELECT COUNT(*) FROM audit WHERE action='void' AND ts>=?",
                        (db.now(30),)).fetchone()[0]
    now_vals = {"outstanding": outstanding, "aged_30_plus": aged30, "low_stock_items": len(low)}
    if db.get_setting(con, "baseline") is None:  # first report becomes the shop's own baseline
        db.set_setting(con, "baseline", json.dumps(now_vals))
        con.commit()
    baseline = json.loads(db.get_setting(con, "baseline"))
    report = {
        "outstanding": outstanding, "aged_30_plus": aged30, "customers_owing": len(owed),
        "oldest": owed[0] if owed else None,
        "avg_days_to_collect": round(sum(collected) / len(collected), 1) if collected else None,
        "udhari_confirmed_pct": round(100 * (ud[1] or 0) / ud[0]) if ud[0] else None,
        "upi_payment_pct": round(100 * (pay[1] or 0) / pay[0]) if pay[0] else None,
        "low_stock": [i["name"] for i in low], "out_of_stock": [i["name"] for i in out],
        "expiring": [i["name"] for i in expiring], "voided_30d": voids,
        "top_selling": top_selling(con), "baseline": baseline,
        "change": {k: now_vals[k] - baseline[k] for k in now_vals},
    }
    aliases = {r["id"]: r["aliases"] for r in con.execute("SELECT id, aliases FROM customers")}
    parts = [both(lang, "s_intro", total=Money(report["outstanding"]), total_n=report["outstanding"], n=len(owed))]
    if owed:
        parts.append(both(lang, "s_oldest", who=Name(owed[0]["name"], aliases.get(owed[0]["customer_id"])),
                          days=owed[0]["oldest_days"]))
    if low:
        parts.append(both(lang, "s_low", list=Many(Name(i["name"], i["aliases"]) for i in low)))
    if expiring:
        parts.append(both(lang, "s_expiring", list=Many(Name(i["name"], i["aliases"]) for i in expiring)))
    report["speak"] = " ".join(p[0] for p in parts)
    report["say"] = " ".join(p[1] for p in parts)
    return report
