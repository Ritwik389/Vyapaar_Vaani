"""Every language in the picker: the parser understands its core words, and replies come back in it.

Hinglish, Hindi and English are complete. The other eight are beta (see app/i18n.py)."""
import os
import tempfile

import pytest

os.environ.setdefault("DB_PATH", os.path.join(tempfile.mkdtemp(), "test.db"))
os.environ.pop("WISPR_API_KEY", None)

from fastapi.testclient import TestClient  # noqa: E402

from app.i18n import LANGS, T  # noqa: E402
from app.indic import devanagari_to_script, roman_to_devanagari, to_roman  # noqa: E402
from app.main import app  # noqa: E402
from app.parser import parse  # noqa: E402

C = [{"id": 1, "name": "Sharma ji", "aliases": "शर्मा जी"}, {"id": 2, "name": "Ramesh", "aliases": "रमेश"},
     {"id": 4, "name": "Geeta", "aliases": "गीता"}, {"id": 5, "name": "Raju", "aliases": "राजू"}]
I = [{"id": 1, "name": "Aloo", "unit": "kg", "price": 20, "aliases": "potato,आलू"},
     {"id": 3, "name": "Maggi", "unit": "packet", "price": 14, "aliases": "noodles,मैगी"}]

# (language, credit, payment, sale, question about Ramesh's dues)
SENTENCES = [
    ("en", "Ramesh 500 credit", "Ramesh paid 100", "sold 2 maggi", "how much does Ramesh owe?"),
    ("mr", "रमेश 500 उधारी", "रमेश यांनी 100 रुपये दिले", "दोन मॅगी विकले", "रमेशचे किती बाकी आहे?"),
    ("gu", "રમેશ 500 ઉધાર", "રમેશએ 100 રૂપિયા આપ્યા", "બે મેગી વેચ્યા", "રમેશના કેટલા બાકી છે?"),
    ("bn", "রমেশ 500 টাকা বাকি", "রমেশ 100 টাকা দিয়েছে", "দুই ম্যাগি বিক্রি", "রমেশের কত বাকি?"),
    ("pa", "ਰਮੇਸ਼ 500 ਉਧਾਰ", "ਰਮੇਸ਼ ਨੇ 100 ਰੁਪਏ ਦਿੱਤੇ", "ਦੋ ਮੈਗੀ ਵੇਚੇ", "ਰਮੇਸ਼ ਦਾ ਕਿੰਨਾ ਬਾਕੀ ਹੈ?"),
    ("ta", "ரமேஷுக்கு 500 கடன்", "ரமேஷ் 100 ரூபாய் கொடுத்தார்", "இரண்டு மேகி விற்றேன்", "ரமேஷ் எவ்வளவு தர வேண்டும்?"),
    ("te", "రమేష్ 500 అప్పు", "రమేష్ 100 రూపాయలు ఇచ్చారు", "రెండు మ్యాగీ అమ్మాను", "రమేష్ ఎంత ఇవ్వాలి?"),
    ("kn", "ರಮೇಶ್ 500 ಸಾಲ", "ರಮೇಶ್ 100 ರೂಪಾಯಿ ಕೊಟ್ಟರು", "ಎರಡು ಮ್ಯಾಗಿ ಮಾರಿದೆ", "ರಮೇಶ್ ಎಷ್ಟು ಕೊಡಬೇಕು?"),
    ("ml", "രമേഷ് 500 കടം", "രമേഷ് 100 രൂപ തന്നു", "രണ്ട് മാഗി വിറ്റു", "രമേഷ് എത്ര തരാനുണ്ട്?"),
]


@pytest.mark.parametrize("lang,credit,paid,sold,ask", SENTENCES)
def test_parser_understands_each_language(lang, credit, paid, sold, ask):
    d = parse(credit, C, I, lang)
    assert (d["kind"], d["customer_name"], d["amount"]) == ("udhari", "Ramesh", 500), d
    d = parse(paid, C, I, lang)
    assert (d["kind"], d["customer_name"], d["amount"]) == ("payment", "Ramesh", 100), d
    d = parse(sold, C, I, lang)
    assert (d["kind"], d["item_name"], d["qty"], d["amount"]) == ("sale", "Maggi", 2, 28), d
    d = parse(ask, C, I, lang)
    assert (d["kind"], d["query"], d["customer_name"]) == ("query", "dues_customer", "Ramesh"), d


def test_a_languages_words_do_not_leak_into_hinglish():
    # Bengali/Kannada use "baki" for credit; in Hinglish "baaki" is the question word, so it must not
    # turn a Hinglish sentence into a credit entry.
    assert parse("Ramesh ka baaki batao", C, I)["kind"] != "udhari"


def test_every_language_has_every_reply():
    for lang in LANGS:
        missing = set(T["hinglish"]) - set(T[lang])
        assert not missing, (lang, missing)
        for key, template in T[lang].items():
            assert template.count("{") == T["hinglish"][key].count("{") or key == "s_intro", (lang, key)


def test_script_helpers():
    assert to_roman("ரமேஷுக்கு") == "rameshukku" and to_roman("௫௦௦") == "500"
    assert roman_to_devanagari("Sharma ji") == "शर्मा जी"
    assert devanagari_to_script("रमेश", "ta") == "ரமேஷ்" and devanagari_to_script("रमेश", "gu") == "રમેશ"
    assert devanagari_to_script("धूप", "xx") is None


client = TestClient(app)
client.__enter__()


def test_hinglish_is_shown_in_roman_but_spoken_in_devanagari():
    r = client.post("/api/parse", json={"text": "Sharma ji ka 500 udhari", "lang": "hinglish"}).json()
    assert r["readback"] == "Sharma ji, ₹500 udhari. Sahi hai?"
    assert r["say"].startswith("शर्मा जी, 500 रुपये उधारी")


@pytest.mark.parametrize("lang,shown,spoken", [
    ("hi", "रमेश का ₹", "रमेश का"), ("en", "Ramesh owes ₹", "rupees"), ("ta", "ரமேஷ் ₹", "ரூபாய்"),
    ("bn", "রমেশ-এর ₹", "টাকা"), ("mr", "रमेश यांचे ₹", "रुपये")])
def test_answers_come_back_in_the_chosen_language(lang, shown, spoken):
    r = client.post("/api/parse", json={"text": "Ramesh ka kitna baaki hai?", "lang": lang}).json()
    assert r["type"] == "answer" and r["text"].startswith(shown) and spoken in r["say"], r


def test_report_trust_and_reminder_follow_the_language():
    assert client.get("/api/report?lang=hi").json()["say"].startswith("आज का हिसाब")
    assert client.get("/api/report?lang=en").json()["speak"].startswith("Today's summary")
    assert "old due" in " ".join(client.get("/api/trust/5?lang=en").json()["reasons"])
    assert client.get("/api/reminder/5?lang=en").json()["message"].startswith("Hello")
    assert client.get("/api/report?lang=zz").json()["speak"].startswith("Aaj ka hisaab")  # unknown -> Hinglish


def test_clarifying_question_in_the_chosen_language():
    r = client.post("/api/parse", json={"text": "Sharma ji ka udhari", "lang": "hi"}).json()
    assert r["type"] == "clarify" and r["text"] == "कितने रुपये?"
