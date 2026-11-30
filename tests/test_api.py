"""API flow tests on a throw-away database. Run from the project root."""
import os
import tempfile

os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "test.db")
os.environ.pop("WISPR_API_KEY", None)

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

client = TestClient(app)
client.__enter__()  # runs the startup hook that creates the demo shop


def say(text):
    return client.post("/api/parse", json={"text": text}).json()


def save(text):
    r = say(text)
    assert r["type"] == "draft", r
    return client.post("/api/commit", json={"draft_id": r["draft_id"]}).json()


def item(name):
    return next(i for i in client.get("/api/state").json()["items"] if i["name"] == name)


def due(name):
    return next((d["due"] for d in client.get("/api/state").json()["dues"] if d["name"] == name), 0)


def test_main_screen_opens_without_keys():
    r = client.get("/")
    assert r.status_code == 200 and "VyapaarVaani" in r.text
    assert client.get("/api/status").json()["wispr_configured"] is False


def test_transcribe_without_key_is_a_clear_message():
    r = client.post("/api/transcribe", json={"audio": "AAAA", "languages": ["hi"]})
    assert r.status_code == 503 and r.json()["error"] == "key_not_set"


def test_udhari_readback_then_commit_and_whatsapp_link():
    r = say("Sharma ji ka 500 udhari")
    assert r["type"] == "draft" and "500" in r["readback"]
    before = due("Sharma ji")
    out = client.post("/api/commit", json={"draft_id": r["draft_id"]}).json()
    assert out["ok"] and out["wa_link"].startswith("https://wa.me/") and "/c/" in out["confirm_url"]
    assert due("Sharma ji") == before + 500


def test_draft_cannot_be_committed_twice():
    r = say("Geeta ka 10 udhari")
    assert client.post("/api/commit", json={"draft_id": r["draft_id"]}).status_code == 200
    assert client.post("/api/commit", json={"draft_id": r["draft_id"]}).status_code == 404


def test_customer_confirm_page_sets_tick_and_audit():
    out = save("Sunita ka 60 udhari")
    token = out["confirm_url"].rsplit("/", 1)[1]
    assert "Haan, sahi hai" in client.get(f"/c/{token}").text
    assert "Dhanyavaad" in client.post(f"/c/{token}").text
    audit = client.get("/api/audit").json()
    assert any(a["action"] == "customer_confirmed" and a["actor"] == "customer" for a in audit)


def test_stock_in_and_sale_change_stock():
    start = item("Parle-G")["stock"]
    save("50 Parle-G aaye")
    assert item("Parle-G")["stock"] == start + 50
    m = item("Maggi")["stock"]
    save("do Maggi becha")
    assert item("Maggi")["stock"] == m - 2


def test_payment_reduces_dues():
    before = due("Ramesh")
    save("Ramesh ne 100 rupaye diye")
    assert due("Ramesh") == before - 100


def test_void_restores_stock_and_is_audited_not_deleted():
    start = item("Chawal")["stock"]
    out = save("10 Chawal aaye")
    assert item("Chawal")["stock"] == start + 10
    assert client.post(f"/api/void/{out['txn_id']}").status_code == 200
    assert item("Chawal")["stock"] == start
    assert client.post(f"/api/void/{out['txn_id']}").status_code == 404  # already cancelled
    assert any(a["action"].startswith("void") for a in client.get("/api/audit").json())


def test_questions_are_answered_from_the_data():
    r = say("Ramesh ka kitna baaki hai")
    assert r["type"] == "answer" and "Ramesh" in r["text"]
    assert say("kya khatam ho raha hai")["type"] == "answer"


def test_unclear_entry_asks_instead_of_guessing():
    assert say("Sharma ji ka udhari")["type"] == "clarify"


def test_report_has_the_headline_numbers():
    r = client.get("/api/report").json()
    for key in ("outstanding", "aged_30_plus", "low_stock", "expiring", "speak", "change"):
        assert key in r


# ---- Mitthu assistant name and secondary features ----

def test_status_reports_assistant_name():
    assert client.get("/api/status").json()["assistant_name"] == "Mitthu"


def test_trust_score_is_explainable_and_limits_credit():
    cid = next(d["customer_id"] for d in client.get("/api/state").json()["dues"] if d["name"] == "Raju")
    t = client.get(f"/api/trust/{cid}").json()
    assert 0 <= t["score"] <= 100 and t["limit"] == t["score"] * 10 and t["reasons"]
    r = say("Raju ka 5000 udhari")
    assert r["type"] == "draft" and r["warning"] and "limit" in r["warning"]
    assert r["warning"] in r["speak"]


def test_no_warning_for_small_udhari_to_clean_customer():
    r = say("Sunita ka 10 udhari")
    assert r["type"] == "draft" and r["warning"] is None


def test_reorder_suggests_low_items_and_can_be_asked_by_voice():
    names = [x["name"] for x in client.get("/api/reorder").json()]
    assert "Maggi" in names  # demo stock is below its minimum
    a = say("kya mangwana hai?")
    assert a["type"] == "answer" and "Maggi" in a["text"]


def test_reminder_is_a_prefilled_whatsapp_link_and_404_when_nothing_due():
    cid = next(d["customer_id"] for d in client.get("/api/state").json()["dues"] if d["name"] == "Raju")
    r = client.get(f"/api/reminder/{cid}").json()
    assert r["wa_link"].startswith("https://wa.me/") and "baaki" in r["message"]
    assert client.get("/api/reminder/99999").status_code == 404


def test_statement_page_shows_running_balance_and_escapes_names():
    state = client.get("/api/state").json()
    cid = next(d["customer_id"] for d in state["dues"] if d["name"] == "Raju")
    link = next(c["statement"] for c in state["customers"] if c["id"] == cid)
    r = client.get(link)
    assert r.status_code == 200 and "Raju" in r.text and "Balance" in r.text
    assert client.get("/s/not-a-real-token").status_code == 404
    assert client.get(f"/statement/{cid}").status_code == 404  # counting ids no longer finds statements


# ---- Offline voice queue ----

def test_transcribe_without_internet_says_offline_so_the_browser_keeps_the_audio(monkeypatch):
    import httpx

    async def no_network(self, *args, **kwargs):
        raise httpx.ConnectError("no network")

    monkeypatch.setenv("WISPR_API_KEY", "test-key")
    monkeypatch.setattr(httpx.AsyncClient, "post", no_network)
    r = client.post("/api/transcribe", json={"audio": "AAAA", "languages": ["hi"]})
    assert r.status_code == 503 and r.json()["error"] == "offline"


def test_entry_recorded_offline_keeps_the_time_it_was_spoken():
    import datetime as dt
    spoken = (dt.datetime.now() - dt.timedelta(hours=3)).replace(microsecond=0)
    r = client.post("/api/parse", json={"text": "Sunita ka 20 udhari", "spoken_at": spoken.isoformat()}).json()
    out = client.post("/api/commit", json={"draft_id": r["draft_id"]}).json()
    txn = next(t for t in client.get("/api/state").json()["recent"] if t["id"] == out["txn_id"])
    assert txn["ts"] == spoken.isoformat()
    logged = [a for a in client.get("/api/audit").json() if a["action"] == "offline_entry"]
    assert logged and logged[0]["ref"] == str(out["txn_id"]) and "spoken" in logged[0]["detail"]


def test_bad_or_future_spoken_time_falls_back_to_now():
    import datetime as dt
    for bad in ("yesterday-ish", (dt.datetime.now() + dt.timedelta(days=2)).isoformat()):
        r = client.post("/api/parse", json={"text": "Sunita ka 10 udhari", "spoken_at": bad}).json()
        assert r["type"] == "draft" and r["draft"]["spoken_at"] is None
        client.post("/api/cancel", json={"draft_id": r["draft_id"]})
