"""Tests for changes made on top of the spec (see CHANGES.md): no-key placeholders, safe customer
pages, duplicate new names, bounded drafts, rate limit, audio cap, PUBLIC_URL and demo reset."""
import os
import tempfile

os.environ.setdefault("DB_PATH", os.path.join(tempfile.mkdtemp(), "test.db"))
os.environ.pop("WISPR_API_KEY", None)

from fastapi.testclient import TestClient  # noqa: E402

from app import db, main  # noqa: E402
from app.main import app  # noqa: E402

client = TestClient(app)
client.__enter__()


def say(text):
    return client.post("/api/parse", json={"text": text}).json()


def make_udhari(name, amount=100, voided=0):
    con = db.connect()
    cid = con.execute("INSERT INTO customers(name) VALUES(?)", (name,)).lastrowid
    token = f"tok{cid}"
    txn = db.add_txn(con, "udhari", cid, amount=amount, token=token)
    if voided:
        db.void_txn(con, txn)
    con.commit()
    con.close()
    return token, txn


def test_env_example_placeholders_count_as_unset(monkeypatch):
    monkeypatch.setenv("WISPR_API_KEY", "your_wispr_flow_api_key_here")
    monkeypatch.setenv("SHOP_UPI_ID", "yourshop@upi")
    s = client.get("/api/status").json()
    assert s["wispr_configured"] is False and s["upi_configured"] is False
    r = client.post("/api/transcribe", json={"audio": "AAAA"})
    assert r.status_code == 503 and r.json()["error"] == "key_not_set"


def test_real_values_still_count(monkeypatch):
    monkeypatch.setenv("WISPR_API_KEY", "fl_live_123")
    monkeypatch.setenv("SHOP_UPI_ID", "sharma@okaxis")
    s = client.get("/api/status").json()
    assert s["wispr_configured"] is True and s["upi_configured"] is True


def test_customer_page_escapes_names():
    token, _ = make_udhari("<script>alert(1)</script>")
    r = client.get(f"/c/{token}")
    assert r.status_code == 200 and "<script>alert" not in r.text and "&lt;script&gt;" in r.text


def test_cancelled_entry_cannot_be_confirmed_by_customer():
    token, txn = make_udhari("Voided Vimla", voided=1)
    assert "cancel" in client.get(f"/c/{token}").text
    client.post(f"/c/{token}")
    con = db.connect()
    assert con.execute("SELECT cust_confirmed FROM txns WHERE id=?", (txn,)).fetchone()[0] == 0
    con.close()


def test_confirming_twice_logs_once():
    token, txn = make_udhari("Double Dinesh")
    client.post(f"/c/{token}")
    assert "Dhanyavaad" in client.post(f"/c/{token}").text
    con = db.connect()
    n = con.execute("SELECT COUNT(*) FROM audit WHERE action='customer_confirmed' AND ref=?", (str(txn),)).fetchone()[0]
    con.close()
    assert n == 1


def test_two_drafts_for_the_same_new_customer_do_not_crash():
    a, b = say("Mohan ka 50 udhari"), say("Mohan ka 70 udhari")
    assert a["type"] == b["type"] == "draft" and a["draft"]["new_customer"] == "Mohan"
    ra = client.post("/api/commit", json={"draft_id": a["draft_id"]})
    rb = client.post("/api/commit", json={"draft_id": b["draft_id"]})
    assert ra.status_code == rb.status_code == 200
    con = db.connect()
    assert con.execute("SELECT COUNT(*) FROM customers WHERE name='Mohan'").fetchone()[0] == 1
    con.close()


def test_drafts_are_bounded(monkeypatch):
    monkeypatch.setattr(main, "MAX_DRAFTS", 3)
    first = say("Sunita ka 11 udhari")["draft_id"]
    for _ in range(3):
        say("Sunita ka 12 udhari")
    assert len(main.DRAFTS) <= 3 and first not in main.DRAFTS
    assert client.post("/api/commit", json={"draft_id": first}).status_code == 404


def test_transcribe_rate_limit_and_audio_cap(monkeypatch):
    monkeypatch.setenv("TRANSCRIBE_PER_MIN", "2")
    main._CALLS.clear()
    codes = [client.post("/api/transcribe", json={"audio": "AAAA"}).status_code for _ in range(3)]
    assert codes == [503, 503, 429]
    main._CALLS.clear()
    big = client.post("/api/transcribe", json={"audio": "A" * (main.MAX_AUDIO_B64 + 1)})
    assert big.status_code == 413 and big.json()["error"] == "too_long"


def test_overlong_text_is_rejected():
    assert client.post("/api/parse", json={"text": "a" * 501}).status_code == 422


def test_public_url_is_used_for_customer_links(monkeypatch):
    monkeypatch.setenv("PUBLIC_URL", "https://vyapaar.example.com/")
    r = say("Geeta ka 30 udhari")
    out = client.post("/api/commit", json={"draft_id": r["draft_id"]}).json()
    assert out["confirm_url"].startswith("https://vyapaar.example.com/c/")


def test_demo_reset_only_in_demo_mode(monkeypatch):
    monkeypatch.delenv("DEMO_MODE", raising=False)
    assert client.post("/api/demo/reset").status_code == 404
    assert client.get("/api/status").json()["demo_mode"] is False
    monkeypatch.setenv("DEMO_MODE", "1")
    assert client.post("/api/demo/reset").json() == {"ok": True}
    names = {c["name"] for c in client.get("/api/state").json()["customers"]}
    assert names == {"Sharma ji", "Ramesh", "Sunita", "Geeta", "Raju"}


def test_reorder_never_reports_negative_days_or_stock_on_the_shelf():
    con = db.connect()
    con.execute("UPDATE items SET stock=-3 WHERE name='Doodh'")
    con.commit()
    con.close()
    doodh = next(r for r in client.get("/api/reorder").json() if r["name"] == "Doodh")
    assert doodh["suggest_qty"] >= 15 and (doodh["days_left"] is None or doodh["days_left"] >= 0)


def test_demo_seed_has_no_negative_stock():
    con = db.connect()
    con.executescript("DROP TABLE txns; DROP TABLE audit; DROP TABLE items; DROP TABLE customers; DROP TABLE settings;")
    con.close()
    db.init()
    assert all(i["stock"] >= 0 for i in client.get("/api/state").json()["items"])
