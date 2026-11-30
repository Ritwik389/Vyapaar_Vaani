"""Customer pages and messages in every language; owner PIN; phone numbers stay on the server; the cloud AI
path end to end through the API."""
import json
import os
import tempfile

import httpx
import pytest

os.environ.setdefault("DB_PATH", os.path.join(tempfile.mkdtemp(), "test.db"))
os.environ.pop("WISPR_API_KEY", None)

from fastapi.testclient import TestClient  # noqa: E402

from app import main, nlu  # noqa: E402
from app.i18n import LANGS, PAGES  # noqa: E402
from app.main import app  # noqa: E402

client = TestClient(app)
client.__enter__()


@pytest.fixture(autouse=True)
def clean(monkeypatch):
    for k in ("OWNER_PIN", "HF_TOKEN", "LLM_API_KEY", "LOCAL_LLM_URL"):
        monkeypatch.delenv(k, raising=False)
    main._CALLS.clear()
    nlu._down.clear()
    nlu._cache.clear()
    yield
    nlu.transport = None


def udhari(text, lang):
    r = client.post("/api/parse", json={"text": text, "lang": lang}).json()
    assert r["type"] == "draft", r
    out = client.post("/api/commit", json={"draft_id": r["draft_id"], "lang": lang}).json()
    return out["confirm_url"].rsplit("/", 1)[1]


def test_confirm_page_uses_the_language_of_the_whatsapp_message():
    token = udhari("Ramesh ko 40 udhari", "hi")
    page = client.get(f"/c/{token}").text
    assert "रमेश, क्या यह सही है?" in page and "हाँ, सही है" in page and "<html lang=hi>" in page
    assert "Tamil" not in page and "இது சரியா?" in client.get(f"/c/{token}?lang=ta").text
    assert "धन्यवाद रमेश" in client.post(f"/c/{token}").text


@pytest.mark.parametrize("lang", LANGS)
def test_every_language_renders_every_page(lang):
    token = udhari("Raju ko 10 udhari", lang)
    for page in (client.get(f"/c/{token}").text, client.post(f"/c/{token}").text,
                 client.get(f"/c/missing?lang={lang}").text):
        assert "{" not in page.split("</style>")[1]  # no template left unfilled
    link = next(c["statement"] for c in client.get("/api/state").json()["customers"] if c["name"] == "Raju")
    st = client.get(f"{link}?lang={lang}").text
    assert PAGES[lang]["st_due"] in st and PAGES[lang]["st_print"] in st


def test_hinglish_pages_read_exactly_as_before():
    token = udhari("Geeta ko 20 udhari", "hinglish")
    page = client.get(f"/c/{token}").text
    for s in ("Geeta, kya yeh sahi hai?", "Udhari, likhi gayi", "Haan, sahi hai", "Galat hai to dukaan se baat karein."):
        assert s in page


def test_server_messages_follow_the_owner_language():
    r = client.post("/api/transcribe", json={"audio": "A" * (main.MAX_AUDIO_B64 + 1), "lang": "ta"})
    assert r.status_code == 413 and r.json()["message"] == PAGES["ta"]["e_too_long"]
    r = client.post("/api/commit", json={"draft_id": "nope", "lang": "hi"})
    assert r.status_code == 404 and r.json()["message"] == PAGES["hi"]["e_draft_expired"]
    r = client.post("/api/void/999999?lang=en")
    assert r.status_code == 404 and r.json()["message"] == PAGES["en"]["e_entry_gone"]
    r = client.post("/api/transcribe", json={"audio": "AAAA", "lang": "bn"})
    assert r.json()["error"] == "key_not_set" and r.json()["message"] == PAGES["bn"]["e_no_key"]


def test_phone_numbers_never_reach_the_browser():
    for path in ("/api/state", "/api/report"):
        assert "91999990000" not in client.get(path).text


def test_owner_pin_locks_the_ledger_but_not_the_customer_page(monkeypatch):
    token = udhari("Sunita ko 30 udhari", "hinglish")
    link = next(c["statement"] for c in client.get("/api/state").json()["customers"] if c["name"] == "Sunita")
    monkeypatch.setenv("OWNER_PIN", "4321")
    guest = TestClient(app)
    assert guest.get("/api/status").json()["pin_required"] is True
    r = guest.get("/api/state?lang=en")
    assert r.status_code == 401 and r.json()["error"] == "login" and r.json()["message"] == PAGES["en"]["e_login"]
    assert guest.get(link).status_code == 401
    assert guest.get(f"/c/{token}").status_code == 200  # the customer's link from WhatsApp still opens
    assert guest.post("/api/login", json={"pin": "1111"}).status_code == 401
    assert guest.post("/api/login", json={"pin": "4321"}).status_code == 200
    assert guest.get("/api/state").status_code == 200 and guest.get(link).status_code == 200
    monkeypatch.setenv("OWNER_PIN", "9999")  # changing the PIN logs everyone out
    assert guest.get("/api/state").status_code == 401


def test_pin_guessing_is_rate_limited(monkeypatch):
    monkeypatch.setenv("OWNER_PIN", "4321")
    codes = [client.post("/api/login", json={"pin": str(n)}).status_code for n in range(7)]
    assert codes[:5] == [401] * 5 and codes[5:] == [429, 429]


def test_cloud_ai_through_the_api_is_logged_in_the_audit(monkeypatch):
    monkeypatch.setenv("HF_TOKEN", "hf_test")
    nlu.transport = httpx.MockTransport(lambda req: httpx.Response(200, json={"choices": [{"message": {
        "content": json.dumps({"kind": "udhari", "customer": "Customer A", "amount": 250})}}]}))
    assert client.get("/api/status").json()["nlu"] == {"cloud": True, "edge": False}
    r = client.post("/api/parse", json={"text": "Ramesh ko dhai sau udhari"}).json()
    assert r["type"] == "draft" and r["engine"] == "cloud" and r["draft"]["amount"] == 250
    out = client.post("/api/commit", json={"draft_id": r["draft_id"]}).json()
    logged = next(a for a in client.get("/api/audit").json() if a["ref"] == str(out["txn_id"]))
    assert "engine=cloud" in logged["detail"]
