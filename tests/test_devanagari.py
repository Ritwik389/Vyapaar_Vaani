"""Hindi in Devanagari, as the browser's hi-IN recogniser (and sometimes Wispr Flow) returns it.

The first case is a real failure seen while testing: "शर्मा जी की 500 उधारी" created a new customer
called "Ji" because names were not transliterated."""
from app.parser import parse, transliterate

CUSTOMERS = [{"id": 1, "name": "Sharma ji", "aliases": ""}, {"id": 2, "name": "Ramesh", "aliases": ""},
             {"id": 3, "name": "Rakesh", "aliases": ""}, {"id": 4, "name": "Geeta", "aliases": ""},
             {"id": 5, "name": "Raju", "aliases": ""}, {"id": 6, "name": "Dinesh", "aliases": ""}]
ITEMS = [{"id": 1, "name": "Aloo", "unit": "kg", "price": 20, "aliases": "batata,potato"},
         {"id": 3, "name": "Maggi", "unit": "packet", "price": 14, "aliases": "noodles"},
         {"id": 4, "name": "Parle-G", "unit": "packet", "price": 5, "aliases": "parle g,biscuit"}]


def p(text):
    return parse(text, CUSTOMERS, ITEMS)


def test_transliteration_basics():
    assert transliterate("रमेश") == "ramesh"
    assert transliterate("शर्मा") == "sharmaa"
    assert transliterate("ज़्यादा") == "zyaadaa"


def test_devanagari_udhari_matches_existing_customer_not_a_new_one():
    d = p("शर्मा जी की 500 उधारी")
    assert d["kind"] == "udhari" and d["customer_name"] == "Sharma ji" and d["new_customer"] is None
    assert d["amount"] == 500 and d["ask"] is None


def test_devanagari_payment_sale_stock_and_question():
    d = p("रमेश ने 100 रुपये दिए")
    assert (d["kind"], d["customer_name"], d["amount"]) == ("payment", "Ramesh", 100)
    d = p("दो मैगी बेचा")
    assert (d["kind"], d["item_name"], d["qty"], d["amount"]) == ("sale", "Maggi", 2, 28)
    d = p("50 पारले जी आये")
    assert (d["kind"], d["item_name"], d["qty"]) == ("stock_in", "Parle-G", 50)
    d = p("राजू का कितना बाकी है")
    assert (d["kind"], d["query"], d["customer_name"]) == ("query", "dues_customer", "Raju")


def test_names_containing_keywords_are_not_broken():
    # "दिनेश" contains "ने" and used to be split into "दि ne श"
    d = p("दिनेश को 200 उधारी")
    assert d["customer_name"] == "Dinesh" and d["amount"] == 200


def test_item_spelled_differently_in_hindi_still_matches():
    d = p("गीता को दो किलो आलू उधारी")
    assert (d["customer_name"], d["item_name"], d["qty"], d["amount"]) == ("Geeta", "Aloo", 2, 40)
