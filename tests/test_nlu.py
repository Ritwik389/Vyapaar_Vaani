"""Cloud AI -> edge AI -> rules. No network: the model servers are faked with httpx.MockTransport."""
import json
import os
import tempfile

import httpx
import pytest

os.environ.setdefault("DB_PATH", os.path.join(tempfile.mkdtemp(), "test.db"))

from app import nlu  # noqa: E402
from app.parser import parse  # noqa: E402

C = [{"id": 1, "name": "Sharma ji", "aliases": "शर्मा जी"}, {"id": 2, "name": "Ramesh", "aliases": "रमेश"},
     {"id": 5, "name": "Raju", "aliases": "राजू"}]
I = [{"id": 1, "name": "Aloo", "unit": "kg", "price": 20, "aliases": "potato,आलू"},
     {"id": 3, "name": "Maggi", "unit": "packet", "price": 14, "aliases": "noodles,मैगी"}]
CLOUD, EDGE = "router.huggingface.co", "edge.local"


@pytest.fixture(autouse=True)
def clean(monkeypatch):
    for k in ("LLM_API_KEY", "HF_TOKEN", "LOCAL_LLM_URL", "LLM_BASE_URL", "LLM_MODEL", "LOCAL_LLM_MODEL"):
        monkeypatch.delenv(k, raising=False)
    nlu._down.clear()
    nlu._cache.clear()
    yield
    nlu.transport = None


def fake(monkeypatch, cloud=None, edge=None):
    """Fake model servers. cloud/edge: a dict reply, a raw string, or an exception class. Returns the call log."""
    seen = []
    if cloud is not None:
        monkeypatch.setenv("HF_TOKEN", "hf_test")
    if edge is not None:
        monkeypatch.setenv("LOCAL_LLM_URL", f"http://{EDGE}/v1")

    def handler(req):
        body = json.loads(req.content)
        seen.append((req.url.host, body))
        reply = cloud if req.url.host == CLOUD else edge
        if isinstance(reply, type) and issubclass(reply, Exception):
            raise reply("down", request=req)
        content = reply if isinstance(reply, str) else json.dumps(reply)
        return httpx.Response(200, json={"choices": [{"message": {"content": content}}]})

    nlu.transport = httpx.MockTransport(handler)
    return seen


def sent_text(seen, host=CLOUD):
    return " ".join(m["content"] for h, b in seen if h == host for m in b["messages"] if m["role"] == "user")


def test_without_any_ai_the_rules_answer_exactly_as_before():
    d, engine = nlu.understand("Sharma ji ka 500 udhari", C, I)
    assert engine == "rules" and d == parse("Sharma ji ka 500 udhari", C, I)


def test_cloud_reads_word_numbers_the_rules_cannot(monkeypatch):
    assert parse("Ramesh ko dhai sau udhari", C, I)["amount"] != 250  # the old parser misses "dhai sau"
    fake(monkeypatch, cloud={"kind": "udhari", "customer": "Customer A", "amount": 250})
    d, engine = nlu.understand("Ramesh ko dhai sau udhari", C, I)
    assert engine == "cloud" and d["customer_id"] == 2 and d["amount"] == 250 and d["ask"] is None


def test_cloud_never_sees_customer_names_phones_or_the_customer_list(monkeypatch):
    seen = fake(monkeypatch, cloud={"kind": "payment", "customer": "Customer A", "amount": 150})
    d, engine = nlu.understand("रमेश ने डेढ़ सौ दिए, number 98765 43210", C, I)
    text = sent_text(seen)
    assert engine == "cloud" and d["customer_id"] == 2 and d["kind"] == "payment"
    for secret in ("रमेश", "Ramesh", "Sharma", "शर्मा", "Raju", "राजू", "98765", "43210"):
        assert secret not in text, secret
    assert "Customer A" in text and "Aloo" in text  # the item catalogue is not personal and helps the model


def test_masking_keeps_the_sentence_and_takes_the_honorific():
    masked, labels = nlu.mask_customers("Sharma ji ka 500 udhari aur Ramesh ne 100 diye", C)
    assert masked == "Customer A ka 500 udhari aur Customer B ne 100 diye" and labels == {"Customer A": 1, "Customer B": 2}
    masked, labels = nlu.mask_customers("ரமேஷுக்கு 500 கடன்", C, "ta")  # Tamil case ending
    assert masked.startswith("Customer A") and labels == {"Customer A": 2}


def test_edge_runs_on_the_shop_machine_and_may_see_names(monkeypatch):
    seen = fake(monkeypatch, cloud="sorry, I cannot help", edge={"kind": "udhari", "customer": "Ramesh", "amount": 200})
    d, engine = nlu.understand("Ramesh ko 200 udhari", C, I)
    assert engine == "edge" and d["customer_id"] == 2 and d["amount"] == 200
    assert "Ramesh" in sent_text(seen, EDGE) and "Ramesh" not in sent_text(seen, CLOUD)


def test_an_invented_amount_falls_back_to_the_rules(monkeypatch):
    fake(monkeypatch, cloud={"kind": "udhari", "customer": "Customer A", "amount": 5000})
    d, engine = nlu.understand("Ramesh ko 500 udhari", C, I)
    assert engine == "rules" and d["amount"] == 500


def test_quantity_times_price_is_allowed(monkeypatch):
    fake(monkeypatch, cloud={"kind": "sale", "item": "Aloo", "qty": 2, "unit": "kg"})
    d, engine = nlu.understand("2 kilo aloo becha", C, I)
    assert engine == "cloud" and d["item_id"] == 1 and d["qty"] == 2 and d["amount"] == 40


def test_offline_trips_the_breaker_so_later_calls_do_not_wait(monkeypatch):
    seen = fake(monkeypatch, cloud=httpx.ConnectError)
    assert nlu.understand("Ramesh ko 200 udhari", C, I)[1] == "rules"
    assert nlu.understand("Raju ko 100 udhari", C, I)[1] == "rules"
    assert len(seen) == 1  # the second call skipped the cloud


def test_unknown_or_bad_replies_go_to_the_rules(monkeypatch):
    fake(monkeypatch, cloud={"kind": "unknown"})
    assert nlu.understand("Ramesh ko 200 udhari", C, I) == (parse("Ramesh ko 200 udhari", C, I), "rules")
    nlu._cache.clear()
    fake(monkeypatch, cloud={"kind": "udhari", "customer": "Customer A", "amount": "lots"})
    d, engine = nlu.understand("Ramesh ko dhai sau udhari", C, I)
    assert engine == "cloud" and d["amount"] == 0 and d["ask_key"] == "q_amount"  # asks instead of guessing


def test_new_and_existing_names(monkeypatch):
    fake(monkeypatch, cloud={"kind": "udhari", "new_customer": "dinesh", "amount": 300})
    d, _ = nlu.understand("Dinesh ko 300 udhari", C, I)
    assert d["new_customer"] == "Dinesh" and d["customer_id"] is None and d["ask"] is None
    nlu._cache.clear()
    fake(monkeypatch, cloud={"kind": "udhari", "new_customer": "Raju", "amount": 100})
    d, _ = nlu.understand("Raju ko 100 udhari", C, I)
    assert d["customer_id"] == 5 and d["new_customer"] is None  # a "new" name the shop already has


def test_questions_are_only_classified(monkeypatch):
    fake(monkeypatch, cloud={"kind": "query", "query": "dues_customer", "customer": "Customer A"})
    d, engine = nlu.understand("Ramesh ka hisaab kitna hua bhai?", C, I)
    assert engine == "cloud" and d["query"] == "dues_customer" and d["customer_id"] == 2


def test_fenced_json_and_providers_without_json_mode(monkeypatch):
    assert nlu._loads('```json\n{"kind": "sale"}\n```') == {"kind": "sale"}
    calls = []

    def handler(req):
        body = json.loads(req.content)
        calls.append("response_format" in body)
        if "response_format" in body:
            return httpx.Response(400, json={"error": "json mode not supported"})
        return httpx.Response(200, json={"choices": [{"message": {"content": '{"kind": "stock_in", "item": "Maggi", "qty": 20}'}}]})

    monkeypatch.setenv("HF_TOKEN", "hf_test")
    nlu.transport = httpx.MockTransport(handler)
    d, engine = nlu.understand("20 maggi aaye", C, I)
    assert calls == [True, False] and engine == "cloud" and d["item_id"] == 3 and d["qty"] == 20


def test_mitthu_commands_never_confirm_or_cancel(monkeypatch):
    fake(monkeypatch, cloud={"type": "nav", "page": "stock"})
    assert nlu.command("godaam ka haal dikhao", C) == {"type": "nav", "name": "stock", "label": "Stock", "engine": "cloud"}
    nlu._cache.clear()
    fake(monkeypatch, cloud={"type": "customer", "customer": "Customer A"})
    assert nlu.command("Ramesh bhai ka panna kholo", C)["id"] == 2
    for bad in ({"type": "confirm"}, {"type": "reject"}, {"type": "nav", "page": "settings"}):
        nlu._cache.clear()
        fake(monkeypatch, cloud=bad)
        assert nlu.command("haan theek hai save karo", C)["type"] == "unknown"
    assert nlu.command("kuch bhi", C, allow_cloud=False) == {"type": "unknown", "engine": "rules"}
