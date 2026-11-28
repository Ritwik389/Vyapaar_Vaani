"""Parser tests: no network, no keys. Run from the project root: python -m pytest tests -q"""
from app.parser import parse

CUSTOMERS = [
    {"id": 1, "name": "Sharma ji", "aliases": ""},
    {"id": 2, "name": "Ramesh", "aliases": ""},
    {"id": 3, "name": "Rakesh", "aliases": ""},
]
ITEMS = [
    {"id": 1, "name": "Maggi", "unit": "packet", "price": 14, "aliases": "noodles"},
    {"id": 2, "name": "Parle-G", "unit": "packet", "price": 5, "aliases": "parle g"},
    {"id": 3, "name": "Aloo", "unit": "kg", "price": 20, "aliases": "potato"},
]


def p(text):
    return parse(text, CUSTOMERS, ITEMS)


def test_udhari_with_digits():
    d = p("Sharma ji ka 500 udhari")
    assert d["kind"] == "udhari" and d["amount"] == 500 and d["customer_id"] == 1


def test_udhari_with_hindi_number_words():
    d = p("Sharma ji ka paanch sau udhari")
    assert d["kind"] == "udhari" and d["amount"] == 500


def test_payment():
    d = p("Ramesh ne 100 rupaye diye")
    assert d["kind"] == "payment" and d["amount"] == 100 and d["customer_id"] == 2


def test_upi_payment_mode():
    d = p("Ramesh ne 100 diye upi se")
    assert d["kind"] == "payment" and d["mode"] == "upi"


def test_stock_in():
    d = p("50 Parle-G aaye")
    assert d["kind"] == "stock_in" and d["qty"] == 50 and d["item_id"] == 2


def test_sale():
    d = p("do Maggi becha")
    assert d["kind"] == "sale" and d["qty"] == 2 and d["item_id"] == 1


def test_item_udhari_computes_amount_from_price():
    d = p("Sharma ji ko do kilo aloo udhari")
    assert d["kind"] == "udhari" and d["amount"] == 40


def test_alias_and_spelling_variation():
    assert p("Sharmaji ka 200 udhari")["customer_id"] == 1


def test_missing_amount_asks_a_question():
    d = p("Sharma ji ka udhari")
    assert d["ask"]


def test_ambiguous_name_asks_which_one():
    d = p("Ra ka 100 udhari")
    assert d["ask"] or d["customer_id"] is None


def test_unknown_customer_offered_as_new():
    d = p("Mohan ka 300 udhari")
    assert d["new_customer"] and d["customer_id"] is None


def test_question_is_a_query():
    assert p("Ramesh ka kitna baaki hai")["kind"] == "query"
    assert p("kya khatam ho raha hai")["kind"] == "query"


def test_devanagari_input():
    d = p("शर्मा जी का 500 उधारी")
    assert d["kind"] in ("udhari", "unknown") 
