"""SQLite storage, demo seed data and the audit log for VyapaarVaani."""
import datetime as dt
import os
import secrets
import sqlite3

DB_PATH = os.getenv("DB_PATH", "data/vyapaarvaani.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers(
  id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, phone TEXT DEFAULT '',
  aliases TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS items(
  id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, unit TEXT DEFAULT 'piece',
  price REAL DEFAULT 0, stock REAL DEFAULT 0, min_stock REAL DEFAULT 0,
  expiry TEXT, aliases TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS txns(
  id INTEGER PRIMARY KEY, ts TEXT NOT NULL, kind TEXT NOT NULL,
  customer_id INTEGER, item_id INTEGER, qty REAL DEFAULT 0, amount REAL DEFAULT 0,
  mode TEXT DEFAULT 'cash', raw TEXT DEFAULT '', token TEXT,
  cust_confirmed INTEGER DEFAULT 0, voided INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS audit(
  id INTEGER PRIMARY KEY, ts TEXT NOT NULL, actor TEXT, action TEXT,
  ref TEXT, detail TEXT);
CREATE TABLE IF NOT EXISTS settings(k TEXT PRIMARY KEY, v TEXT);
"""
# Columns added after the first release. init() adds them to an existing database file.
MIGRATIONS = {"txns": [("lang", "TEXT DEFAULT 'hinglish'")], "customers": [("stmt_token", "TEXT")]}


def now(offset_days=0):
    return (dt.datetime.now() - dt.timedelta(days=offset_days)).isoformat(timespec="seconds")


def connect():
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def log(con, action, ref="", detail="", actor="owner"):
    con.execute("INSERT INTO audit(ts,actor,action,ref,detail) VALUES(?,?,?,?,?)",
                (now(), actor, action, str(ref), detail))


def add_txn(con, kind, customer_id=None, item_id=None, qty=0, amount=0, mode="cash",
            raw="", token=None, ts=None, confirmed=0, audit=True, lang="hinglish", note=""):
    """lang: the language the customer's WhatsApp message and confirm page use.
    note: extra audit detail, such as which engine understood the sentence."""
    cur = con.execute(
        "INSERT INTO txns(ts,kind,customer_id,item_id,qty,amount,mode,raw,token,cust_confirmed,lang)"
        " VALUES(?,?,?,?,?,?,?,?,?,?,?)",
        (ts or now(), kind, customer_id, item_id, qty, amount, mode, raw, token, confirmed, lang))
    if item_id and kind in ("sale", "udhari"):
        con.execute("UPDATE items SET stock = stock - ? WHERE id=?", (qty, item_id))
    elif item_id and kind == "stock_in":
        con.execute("UPDATE items SET stock = stock + ? WHERE id=?", (qty, item_id))
    if audit:
        log(con, "add_" + kind, cur.lastrowid, f"qty={qty} amount={amount} said='{raw}'{note}")
    return cur.lastrowid


def void_txn(con, txn_id, reason="owner request"):
    """Cancel an entry without deleting it, undo its stock effect and log who did it."""
    t = con.execute("SELECT * FROM txns WHERE id=? AND voided=0", (txn_id,)).fetchone()
    if not t:
        return False
    if t["item_id"] and t["kind"] in ("sale", "udhari"):
        con.execute("UPDATE items SET stock = stock + ? WHERE id=?", (t["qty"], t["item_id"]))
    elif t["item_id"] and t["kind"] == "stock_in":
        con.execute("UPDATE items SET stock = stock - ? WHERE id=?", (t["qty"], t["item_id"]))
    con.execute("UPDATE txns SET voided=1 WHERE id=?", (txn_id,))
    log(con, "void", txn_id, f"{t['kind']} amount={t['amount']} reason={reason}")
    return True


def get_setting(con, key, default=None):
    row = con.execute("SELECT v FROM settings WHERE k=?", (key,)).fetchone()
    return row["v"] if row else default


def set_setting(con, key, value):
    con.execute("INSERT OR REPLACE INTO settings(k,v) VALUES(?,?)", (key, value))


def migrate(con):
    for table, cols in MIGRATIONS.items():
        have = {r["name"] for r in con.execute(f"PRAGMA table_info({table})")}
        for name, decl in cols:
            if name not in have:
                con.execute(f"ALTER TABLE {table} ADD COLUMN {name} {decl}")


def new_token():
    """An unguessable token for links that leave the shop (customer confirm page, statement)."""
    return secrets.token_urlsafe(9)


def ensure_stmt_tokens(con):
    """Every customer gets a random statement link, so statements cannot be found by counting ids."""
    for r in con.execute("SELECT id FROM customers WHERE stmt_token IS NULL OR stmt_token=''").fetchall():
        con.execute("UPDATE customers SET stmt_token=? WHERE id=?", (new_token(), r["id"]))


def secret(con):
    """A random per-shop secret for signing the owner's login cookie, created once and kept in the DB."""
    s = get_setting(con, "session_secret")
    if not s:
        s = secrets.token_hex(32)
        set_setting(con, "session_secret", s)
        con.commit()
    return s


def init():
    """Create tables and, on first run only, load a small demo shop."""
    con = connect()
    con.executescript(SCHEMA)
    migrate(con)
    if con.execute("SELECT COUNT(*) FROM items").fetchone()[0] == 0:
        soon = (dt.date.today() + dt.timedelta(days=5)).isoformat()
        items = [
            ("Aloo", "kg", 20, 25, 10, None, "batata,potato,आलू"),
            ("Pyaaz", "kg", 30, 18, 10, None, "kanda,onion,प्याज़"),
            ("Maggi", "packet", 14, 18, 12, soon, "noodles,मैगी"),  # 10 sold below, leaving 8
            ("Parle-G", "packet", 5, 40, 20, None, "parle g,biscuit,पारले जी"),
            ("Chawal", "kg", 60, 50, 20, None, "rice,चावल"),
            ("Tel", "litre", 150, 6, 8, None, "oil,sarson tel,तेल"),
            ("Doodh", "packet", 28, 30, 15, None, "milk,दूध"),
        ]
        con.executemany("INSERT INTO items(name,unit,price,stock,min_stock,expiry,aliases)"
                        " VALUES(?,?,?,?,?,?,?)", items)
        # The Devanagari alias is how a Hindi voice should say the name (and how it is shown in Hindi).
        for name, phone, alias in [("Sharma ji", "919999900001", "शर्मा जी"), ("Ramesh", "919999900002", "रमेश"),
                                   ("Sunita", "919999900003", "सुनीता"), ("Geeta", "919999900004", "गीता"),
                                   ("Raju", "919999900005", "राजू")]:
            con.execute("INSERT INTO customers(name,phone,aliases) VALUES(?,?,?)", (name, phone, alias))
        cid = {r["name"]: r["id"] for r in con.execute("SELECT id,name FROM customers")}
        seed = [  # (days ago, kind, customer, amount, confirmed, mode)
            (40, "udhari", "Raju", 800, 0, "cash"), (35, "udhari", "Ramesh", 400, 1, "cash"),
            (20, "payment", "Ramesh", 150, 0, "upi"), (12, "udhari", "Sunita", 250, 1, "cash"),
            (5, "payment", "Sunita", 250, 0, "upi"), (3, "udhari", "Sharma ji", 500, 1, "cash"),
            (1, "udhari", "Geeta", 120, 0, "cash")]
        for days, kind, who, amount, conf, mode in seed:
            add_txn(con, kind, cid[who], amount=amount, mode=mode, confirmed=conf,
                    ts=now(days), raw="demo data", audit=False)
        aloo = con.execute("SELECT id FROM items WHERE name='Aloo'").fetchone()[0]
        maggi = con.execute("SELECT id FROM items WHERE name='Maggi'").fetchone()[0]
        for days, item, qty, amount in [(2, aloo, 6, 120), (1, maggi, 10, 140), (0, aloo, 4, 80)]:
            add_txn(con, "sale", item_id=item, qty=qty, amount=amount, ts=now(days),
                    raw="demo data", audit=False)
    ensure_stmt_tokens(con)
    con.commit()
    con.close()
