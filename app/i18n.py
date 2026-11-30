"""Replies in the owner's language: read-backs, answers, questions, cautions, summaries and messages.

Each reply has two forms:
- `text`: what is shown on screen, in the chosen language;
- `say`: what the voice reads aloud. Hinglish is shown in Roman letters but spoken from the Hindi
  (Devanagari) templates, because a Hindi voice reading Roman letters sounds wrong.

Names of customers and items are written in the language's script when possible: a Devanagari alias if
the shop has one, otherwise a transliteration (indic.py). If a letter has no equivalent in the target
script, the Roman spelling is kept.

Hinglish, Hindi and English are complete. Marathi, Gujarati, Bengali, Punjabi, Tamil, Telugu, Kannada and
Malayalam are marked beta: they were written without a native speaker's review.
"""
from .indic import devanagari_to_script, roman_to_devanagari

DEFAULT = "hinglish"
LANGS = ("hinglish", "hi", "en", "mr", "gu", "bn", "pa", "ta", "te", "kn", "ml")
SPEECH_LANG = {"hinglish": "hi"}  # the language whose templates are spoken; others speak themselves
DEVANAGARI_LANGS = ("hi", "mr")


def norm_lang(lang):
    return lang if lang in LANGS else DEFAULT


UNITS = {
    "hinglish": {}, "en": {},
    "hi": {"kg": "किलो", "packet": "पैकेट", "litre": "लीटर", "piece": "पीस", "dozen": "दर्जन"},
    "mr": {"kg": "किलो", "packet": "पाकीट", "litre": "लिटर", "piece": "नग", "dozen": "डझन"},
    "gu": {"kg": "કિલો", "packet": "પેકેટ", "litre": "લિટર", "piece": "નંગ", "dozen": "ડઝન"},
    "bn": {"kg": "কেজি", "packet": "প্যাকেট", "litre": "লিটার", "piece": "পিস", "dozen": "ডজন"},
    "pa": {"kg": "ਕਿੱਲੋ", "packet": "ਪੈਕੇਟ", "litre": "ਲੀਟਰ", "piece": "ਪੀਸ", "dozen": "ਦਰਜਨ"},
    "ta": {"kg": "கிலோ", "packet": "பாக்கெட்", "litre": "லிட்டர்", "piece": "துண்டு", "dozen": "டஜன்"},
    "te": {"kg": "కిలో", "packet": "ప్యాకెట్", "litre": "లీటర్", "piece": "ముక్క", "dozen": "డజను"},
    "kn": {"kg": "ಕೆಜಿ", "packet": "ಪ್ಯಾಕೆಟ್", "litre": "ಲೀಟರ್", "piece": "ಪೀಸ್", "dozen": "ಡಜನ್"},
    "ml": {"kg": "കിലോ", "packet": "പാക്കറ്റ്", "litre": "ലിറ്റർ", "piece": "എണ്ണം", "dozen": "ഡസൻ"},
}
RUPEES = {"hinglish": "rupaye", "hi": "रुपये", "en": "rupees", "mr": "रुपये", "gu": "રૂપિયા", "bn": "টাকা",
          "pa": "ਰੁਪਏ", "ta": "ரூபாய்", "te": "రూపాయలు", "kn": "ರೂಪಾಯಿ", "ml": "രൂപ"}
MODES = {"hinglish": {"cash": "cash", "upi": "upi"}, "en": {"cash": "cash", "upi": "UPI"},
         "hi": {"cash": "नकद", "upi": "UPI"}, "mr": {"cash": "रोख", "upi": "UPI"}, "gu": {"cash": "રોકડ", "upi": "UPI"},
         "bn": {"cash": "নগদ", "upi": "UPI"}, "pa": {"cash": "ਨਕਦ", "upi": "UPI"}, "ta": {"cash": "ரொக்கம்", "upi": "UPI"},
         "te": {"cash": "నగదు", "upi": "UPI"}, "kn": {"cash": "ನಗದು", "upi": "UPI"}, "ml": {"cash": "പണം", "upi": "UPI"}}

T = {
    "hinglish": {
        "rb_udhari": "{who}, {amt} udhari. Sahi hai?", "rb_udhari_item": "{who}, {amt} udhari, {item}. Sahi hai?",
        "rb_payment": "{who} ne {amt} diye ({mode}). Sahi hai?", "rb_sale": "{item} becha, {amt}. Sahi hai?",
        "rb_stock": "{item} stock mein aaye. Sahi hai?",
        "a_due": "{who} ka {amt} baaki hai.", "a_nodue": "{who} ka kuch baaki nahi hai.",
        "a_top_owing": "Sabse purana baaki {who} ka hai, {days} din se, {amt}.", "a_none_owing": "Kisi ka baaki nahi hai.",
        "a_top_selling": "Is hafte sabse zyada: {list}", "a_no_sales": "Is hafte koi bikri nahi mili.",
        "a_item_stock": "{item} ka {qty} {unit} bacha hai (kam se kam {min} chahiye).",
        "a_low": "Kam stock: {list}.", "a_all_ok": "Sab stock theek hai.", "a_expiring": " Jaldi expire: {list}.",
        "a_reorder": "Mangwana hai: {list}.", "a_no_reorder": "Abhi kuch mangwane ki zaroorat nahi.",
        "a_unknown": "Yeh sawaal samajh nahi aaya. Poochiye jaise 'Ramesh ka kitna baaki hai?'",
        "q_unknown": "Samajh nahi aaya. Dobara bolein, jaise 'Ramesh ko 200 udhari'.",
        "q_who": "Kiska hisaab hai? Naam batayein.", "q_amount": "Kitne rupaye?",
        "q_sale_item": "Kya becha? Saaman ka naam batayein.", "q_sale_qty": "Kitna becha?",
        "q_stock_item": "Kaun sa saaman aaya?", "q_stock_qty": "Kitna aaya?", "q_rival": "{a} ya {b}?",
        "warn_credit": "Dhyan: pehle se {due} baaki hai, suggested limit {limit}. Phir bhi likhna hai?",
        "s_intro": "Aaj ka hisaab. Kul baaki {total_n} rupaye, {n} customers se.",
        "s_oldest": "Sabse purana baaki {who} ka, {days} din se.", "s_low": "Kam stock: {list}.",
        "s_expiring": "Jaldi expire: {list}.",
        "wa_udhari": "Namaste {who}, {shop} ke khaate mein {amt} udhari likhi gayi. Sahi hai to yahan confirm karein: {link}\nPaise dene ke liye: {pay}",
        "wa_reminder": "Namaste {who}, {shop} ke khaate mein {amt} baaki hai ({days} din se). Suvidha ho to bhej dein. Dhanyavaad.{pay}",
        "upi_not_set": "UPI id not set", "pay_line": "\nPaise dene ke liye: {pay}",
        "trust_age": "-{n} purana baaki ({days} din)", "trust_open": "-{n} abhi {amt} baaki",
        "trust_paid": "+10 pichle 30 din mein paisa diya", "trust_none": "koi baaki nahi",
    },
    "hi": {
        "rb_udhari": "{who}, {amt} उधारी। सही है?", "rb_udhari_item": "{who}, {amt} उधारी, {item}। सही है?",
        "rb_payment": "{who} ने {amt} दिए ({mode})। सही है?", "rb_sale": "{item} बेचा, {amt}। सही है?",
        "rb_stock": "{item} स्टॉक में आए। सही है?",
        "a_due": "{who} का {amt} बाकी है।", "a_nodue": "{who} का कुछ बाकी नहीं है।",
        "a_top_owing": "सबसे पुराना बाकी {who} का है, {days} दिन से, {amt}।", "a_none_owing": "किसी का बाकी नहीं है।",
        "a_top_selling": "इस हफ़्ते सबसे ज़्यादा: {list}।", "a_no_sales": "इस हफ़्ते कोई बिक्री नहीं मिली।",
        "a_item_stock": "{item} का {qty} {unit} बचा है (कम से कम {min} चाहिए)।",
        "a_low": "कम स्टॉक: {list}।", "a_all_ok": "सब स्टॉक ठीक है।", "a_expiring": " जल्दी एक्सपायर: {list}।",
        "a_reorder": "मंगवाना है: {list}।", "a_no_reorder": "अभी कुछ मंगवाने की ज़रूरत नहीं।",
        "a_unknown": "यह सवाल समझ नहीं आया। पूछिए जैसे 'रमेश का कितना बाकी है?'",
        "q_unknown": "समझ नहीं आया। दोबारा बोलें, जैसे 'रमेश को 200 उधारी'।",
        "q_who": "किसका हिसाब है? नाम बताइए।", "q_amount": "कितने रुपये?",
        "q_sale_item": "क्या बेचा? सामान का नाम बताइए।", "q_sale_qty": "कितना बेचा?",
        "q_stock_item": "कौन सा सामान आया?", "q_stock_qty": "कितना आया?", "q_rival": "{a} या {b}?",
        "warn_credit": "ध्यान: पहले से {due} बाकी है, सुझाई गई सीमा {limit}। फिर भी लिखना है?",
        "s_intro": "आज का हिसाब। कुल बाकी {total}, {n} ग्राहकों से।",
        "s_oldest": "सबसे पुराना बाकी {who} का, {days} दिन से।", "s_low": "कम स्टॉक: {list}।",
        "s_expiring": "जल्दी एक्सपायर: {list}।",
        "wa_udhari": "नमस्ते {who}, {shop} के खाते में {amt} उधारी लिखी गई। सही है तो यहाँ कन्फ़र्म करें: {link}\nपैसे देने के लिए: {pay}",
        "wa_reminder": "नमस्ते {who}, {shop} के खाते में {amt} बाकी है ({days} दिन से)। सुविधा हो तो भेज दें। धन्यवाद।{pay}",
        "upi_not_set": "UPI id सेट नहीं है", "pay_line": "\nपैसे देने के लिए: {pay}",
        "trust_age": "-{n} पुराना बाकी ({days} दिन)", "trust_open": "-{n} अभी {amt} बाकी",
        "trust_paid": "+10 पिछले 30 दिन में पैसे दिए", "trust_none": "कोई बाकी नहीं",
    },
    "en": {
        "rb_udhari": "{who}, {amt} on credit. Is that right?", "rb_udhari_item": "{who}, {amt} on credit, {item}. Is that right?",
        "rb_payment": "{who} paid {amt} ({mode}). Is that right?", "rb_sale": "Sold {item}, {amt}. Is that right?",
        "rb_stock": "{item} received into stock. Is that right?",
        "a_due": "{who} owes {amt}.", "a_nodue": "{who} owes nothing.",
        "a_top_owing": "The oldest due is {who}'s, {days} days old, {amt}.", "a_none_owing": "Nobody owes anything.",
        "a_top_selling": "Best sellers this week: {list}.", "a_no_sales": "No sales found this week.",
        "a_item_stock": "{item}: {qty} {unit} left (minimum {min}).",
        "a_low": "Low stock: {list}.", "a_all_ok": "All stock is fine.", "a_expiring": " Expiring soon: {list}.",
        "a_reorder": "To order: {list}.", "a_no_reorder": "Nothing needs ordering right now.",
        "a_unknown": "I didn't understand that question. Try 'How much does Ramesh owe?'",
        "q_unknown": "I didn't understand. Please say it again, for example 'Ramesh 200 credit'.",
        "q_who": "Whose account is it? Please say the name.", "q_amount": "How many rupees?",
        "q_sale_item": "What was sold? Please say the item.", "q_sale_qty": "How much was sold?",
        "q_stock_item": "Which item arrived?", "q_stock_qty": "How much arrived?", "q_rival": "{a} or {b}?",
        "warn_credit": "Careful: {due} is already due, suggested limit {limit}. Record it anyway?",
        "s_intro": "Today's summary. Total due {total}, from {n} customers.",
        "s_oldest": "Oldest due is {who}'s, {days} days old.", "s_low": "Low stock: {list}.",
        "s_expiring": "Expiring soon: {list}.",
        "wa_udhari": "Hello {who}, {amt} has been recorded as credit in your account at {shop}. If this is correct, please confirm here: {link}\nTo pay: {pay}",
        "wa_reminder": "Hello {who}, {amt} is due in your account at {shop} ({days} days). Please pay when convenient. Thank you.{pay}",
        "upi_not_set": "UPI id not set", "pay_line": "\nTo pay: {pay}",
        "trust_age": "-{n} old due ({days} days)", "trust_open": "-{n} {amt} due now",
        "trust_paid": "+10 paid in the last 30 days", "trust_none": "nothing due",
    },
    "mr": {
        "rb_udhari": "{who}, {amt} उधारी. बरोबर आहे का?", "rb_udhari_item": "{who}, {amt} उधारी, {item}. बरोबर आहे का?",
        "rb_payment": "{who} यांनी {amt} दिले ({mode}). बरोबर आहे का?", "rb_sale": "{item} विकले, {amt}. बरोबर आहे का?",
        "rb_stock": "{item} स्टॉकमध्ये आले. बरोबर आहे का?",
        "a_due": "{who} यांचे {amt} बाकी आहेत.", "a_nodue": "{who} यांचे काही बाकी नाही.",
        "a_top_owing": "सर्वात जुनी बाकी {who} यांची आहे, {days} दिवसांपासून, {amt}.", "a_none_owing": "कोणाचीही बाकी नाही.",
        "a_top_selling": "या आठवड्यात सर्वाधिक विक्री: {list}.", "a_no_sales": "या आठवड्यात विक्री झाली नाही.",
        "a_item_stock": "{item}: {qty} {unit} शिल्लक (किमान {min} हवे).",
        "a_low": "कमी स्टॉक: {list}.", "a_all_ok": "सर्व स्टॉक ठीक आहे.", "a_expiring": " लवकर एक्सपायर: {list}.",
        "a_reorder": "मागवायचे: {list}.", "a_no_reorder": "सध्या काही मागवायची गरज नाही.",
        "a_unknown": "हा प्रश्न समजला नाही. असे विचारा: 'रमेशचे किती बाकी आहे?'",
        "q_unknown": "समजले नाही. पुन्हा सांगा, जसे 'रमेश 200 उधारी'.",
        "q_who": "कोणाचा हिशोब आहे? नाव सांगा.", "q_amount": "किती रुपये?",
        "q_sale_item": "काय विकले? वस्तूचे नाव सांगा.", "q_sale_qty": "किती विकले?",
        "q_stock_item": "कोणती वस्तू आली?", "q_stock_qty": "किती आले?", "q_rival": "{a} की {b}?",
        "warn_credit": "लक्ष द्या: आधीच {due} बाकी आहे, सुचवलेली मर्यादा {limit}. तरीही लिहायचे?",
        "s_intro": "आजचा हिशोब. एकूण बाकी {total}, {n} ग्राहकांकडून.",
        "s_oldest": "सर्वात जुनी बाकी {who} यांची, {days} दिवसांपासून.", "s_low": "कमी स्टॉक: {list}.",
        "s_expiring": "लवकर एक्सपायर: {list}.",
        "wa_udhari": "नमस्कार {who}, {shop} येथील तुमच्या खात्यात {amt} उधारी नोंदवली आहे. बरोबर असल्यास येथे पुष्टी करा: {link}\nपैसे देण्यासाठी: {pay}",
        "wa_reminder": "नमस्कार {who}, {shop} येथील तुमच्या खात्यात {amt} बाकी आहे ({days} दिवसांपासून). सोयीनुसार पाठवा. धन्यवाद.{pay}",
        "upi_not_set": "UPI आयडी सेट नाही", "pay_line": "\nपैसे देण्यासाठी: {pay}",
        "trust_age": "-{n} जुनी बाकी ({days} दिवस)", "trust_open": "-{n} सध्या {amt} बाकी",
        "trust_paid": "+10 मागील 30 दिवसांत पैसे दिले", "trust_none": "काही बाकी नाही",
    },
    "gu": {
        "rb_udhari": "{who}, {amt} ઉધાર. બરાબર છે?", "rb_udhari_item": "{who}, {amt} ઉધાર, {item}. બરાબર છે?",
        "rb_payment": "{who}એ {amt} આપ્યા ({mode}). બરાબર છે?", "rb_sale": "{item} વેચ્યું, {amt}. બરાબર છે?",
        "rb_stock": "{item} સ્ટોકમાં આવ્યું. બરાબર છે?",
        "a_due": "{who}ના {amt} બાકી છે.", "a_nodue": "{who}નું કંઈ બાકી નથી.",
        "a_top_owing": "સૌથી જૂનું બાકી {who}નું છે, {days} દિવસથી, {amt}.", "a_none_owing": "કોઈનું બાકી નથી.",
        "a_top_selling": "આ અઠવાડિયે સૌથી વધુ વેચાણ: {list}.", "a_no_sales": "આ અઠવાડિયે કોઈ વેચાણ નથી.",
        "a_item_stock": "{item}: {qty} {unit} બાકી (ઓછામાં ઓછું {min} જોઈએ).",
        "a_low": "ઓછો સ્ટોક: {list}.", "a_all_ok": "બધો સ્ટોક બરાબર છે.", "a_expiring": " જલ્દી એક્સપાયર: {list}.",
        "a_reorder": "મંગાવવાનું: {list}.", "a_no_reorder": "હમણાં કંઈ મંગાવવાની જરૂર નથી.",
        "a_unknown": "આ પ્રશ્ન સમજાયો નહીં. આમ પૂછો: 'રમેશના કેટલા બાકી છે?'",
        "q_unknown": "સમજાયું નહીં. ફરી બોલો, જેમ કે 'રમેશ 200 ઉધાર'.",
        "q_who": "કોનો હિસાબ છે? નામ કહો.", "q_amount": "કેટલા રૂપિયા?",
        "q_sale_item": "શું વેચ્યું? વસ્તુનું નામ કહો.", "q_sale_qty": "કેટલું વેચ્યું?",
        "q_stock_item": "કઈ વસ્તુ આવી?", "q_stock_qty": "કેટલું આવ્યું?", "q_rival": "{a} કે {b}?",
        "warn_credit": "ધ્યાન: પહેલેથી {due} બાકી છે, સૂચવેલી મર્યાદા {limit}. છતાં લખવું છે?",
        "s_intro": "આજનો હિસાબ. કુલ બાકી {total}, {n} ગ્રાહકો પાસેથી.",
        "s_oldest": "સૌથી જૂનું બાકી {who}નું, {days} દિવસથી.", "s_low": "ઓછો સ્ટોક: {list}.",
        "s_expiring": "જલ્દી એક્સપાયર: {list}.",
        "wa_udhari": "નમસ્તે {who}, {shop}માં તમારા ખાતામાં {amt} ઉધાર લખાયું છે. બરાબર હોય તો અહીં કન્ફર્મ કરો: {link}\nચૂકવણી માટે: {pay}",
        "wa_reminder": "નમસ્તે {who}, {shop}માં તમારા ખાતામાં {amt} બાકી છે ({days} દિવસથી). અનુકૂળતાએ મોકલી આપજો. આભાર.{pay}",
        "upi_not_set": "UPI આઈડી સેટ નથી", "pay_line": "\nચૂકવણી માટે: {pay}",
        "trust_age": "-{n} જૂનું બાકી ({days} દિવસ)", "trust_open": "-{n} હાલ {amt} બાકી",
        "trust_paid": "+10 છેલ્લા 30 દિવસમાં ચૂકવ્યું", "trust_none": "કંઈ બાકી નથી",
    },
    "bn": {
        "rb_udhari": "{who}, {amt} বাকি। ঠিক আছে?", "rb_udhari_item": "{who}, {amt} বাকি, {item}। ঠিক আছে?",
        "rb_payment": "{who} {amt} দিয়েছেন ({mode})। ঠিক আছে?", "rb_sale": "{item} বিক্রি হয়েছে, {amt}। ঠিক আছে?",
        "rb_stock": "{item} স্টকে এসেছে। ঠিক আছে?",
        "a_due": "{who}-এর {amt} বাকি আছে।", "a_nodue": "{who}-এর কিছু বাকি নেই।",
        "a_top_owing": "সবচেয়ে পুরনো বাকি {who}-এর, {days} দিন ধরে, {amt}।", "a_none_owing": "কারও বাকি নেই।",
        "a_top_selling": "এই সপ্তাহে সবচেয়ে বেশি বিক্রি: {list}।", "a_no_sales": "এই সপ্তাহে কোনো বিক্রি নেই।",
        "a_item_stock": "{item}: {qty} {unit} আছে (অন্তত {min} দরকার)।",
        "a_low": "কম স্টক: {list}।", "a_all_ok": "সব স্টক ঠিক আছে।", "a_expiring": " শিগগির মেয়াদ শেষ: {list}।",
        "a_reorder": "আনাতে হবে: {list}।", "a_no_reorder": "এখন কিছু আনানোর দরকার নেই।",
        "a_unknown": "প্রশ্নটা বুঝতে পারিনি। এভাবে জিজ্ঞেস করুন: 'রমেশের কত বাকি?'",
        "q_unknown": "বুঝতে পারিনি। আবার বলুন, যেমন 'রমেশ 200 বাকি'।",
        "q_who": "কার হিসাব? নাম বলুন।", "q_amount": "কত টাকা?",
        "q_sale_item": "কী বিক্রি হলো? জিনিসের নাম বলুন।", "q_sale_qty": "কতটা বিক্রি হলো?",
        "q_stock_item": "কোন জিনিস এসেছে?", "q_stock_qty": "কতটা এসেছে?", "q_rival": "{a} না {b}?",
        "warn_credit": "সাবধান: আগে থেকেই {due} বাকি, প্রস্তাবিত সীমা {limit}। তবুও লিখবেন?",
        "s_intro": "আজকের হিসাব। মোট বাকি {total}, {n} জন গ্রাহকের কাছে।",
        "s_oldest": "সবচেয়ে পুরনো বাকি {who}-এর, {days} দিন ধরে।", "s_low": "কম স্টক: {list}।",
        "s_expiring": "শিগগির মেয়াদ শেষ: {list}।",
        "wa_udhari": "নমস্কার {who}, {shop}-এ আপনার খাতায় {amt} বাকি লেখা হয়েছে। ঠিক থাকলে এখানে নিশ্চিত করুন: {link}\nটাকা দিতে: {pay}",
        "wa_reminder": "নমস্কার {who}, {shop}-এ আপনার খাতায় {amt} বাকি আছে ({days} দিন ধরে)। সুবিধামতো পাঠিয়ে দেবেন। ধন্যবাদ।{pay}",
        "upi_not_set": "UPI আইডি সেট করা নেই", "pay_line": "\nটাকা দিতে: {pay}",
        "trust_age": "-{n} পুরনো বাকি ({days} দিন)", "trust_open": "-{n} এখন {amt} বাকি",
        "trust_paid": "+10 গত 30 দিনে টাকা দিয়েছেন", "trust_none": "কিছু বাকি নেই",
    },
    "pa": {
        "rb_udhari": "{who}, {amt} ਉਧਾਰ। ਠੀਕ ਹੈ?", "rb_udhari_item": "{who}, {amt} ਉਧਾਰ, {item}। ਠੀਕ ਹੈ?",
        "rb_payment": "{who} ਨੇ {amt} ਦਿੱਤੇ ({mode})। ਠੀਕ ਹੈ?", "rb_sale": "{item} ਵੇਚਿਆ, {amt}। ਠੀਕ ਹੈ?",
        "rb_stock": "{item} ਸਟਾਕ ਵਿੱਚ ਆਇਆ। ਠੀਕ ਹੈ?",
        "a_due": "{who} ਦਾ {amt} ਬਾਕੀ ਹੈ।", "a_nodue": "{who} ਦਾ ਕੁਝ ਬਾਕੀ ਨਹੀਂ।",
        "a_top_owing": "ਸਭ ਤੋਂ ਪੁਰਾਣਾ ਬਾਕੀ {who} ਦਾ ਹੈ, {days} ਦਿਨਾਂ ਤੋਂ, {amt}।", "a_none_owing": "ਕਿਸੇ ਦਾ ਬਾਕੀ ਨਹੀਂ।",
        "a_top_selling": "ਇਸ ਹਫ਼ਤੇ ਸਭ ਤੋਂ ਵੱਧ ਵਿਕਰੀ: {list}।", "a_no_sales": "ਇਸ ਹਫ਼ਤੇ ਕੋਈ ਵਿਕਰੀ ਨਹੀਂ।",
        "a_item_stock": "{item}: {qty} {unit} ਬਚਿਆ ਹੈ (ਘੱਟੋ-ਘੱਟ {min} ਚਾਹੀਦਾ)।",
        "a_low": "ਘੱਟ ਸਟਾਕ: {list}।", "a_all_ok": "ਸਾਰਾ ਸਟਾਕ ਠੀਕ ਹੈ।", "a_expiring": " ਜਲਦੀ ਮਿਆਦ ਖ਼ਤਮ: {list}।",
        "a_reorder": "ਮੰਗਵਾਉਣਾ ਹੈ: {list}।", "a_no_reorder": "ਹੁਣ ਕੁਝ ਮੰਗਵਾਉਣ ਦੀ ਲੋੜ ਨਹੀਂ।",
        "a_unknown": "ਇਹ ਸਵਾਲ ਸਮਝ ਨਹੀਂ ਆਇਆ। ਇੰਝ ਪੁੱਛੋ: 'ਰਮੇਸ਼ ਦਾ ਕਿੰਨਾ ਬਾਕੀ ਹੈ?'",
        "q_unknown": "ਸਮਝ ਨਹੀਂ ਆਇਆ। ਦੁਬਾਰਾ ਬੋਲੋ, ਜਿਵੇਂ 'ਰਮੇਸ਼ 200 ਉਧਾਰ'।",
        "q_who": "ਕਿਸਦਾ ਹਿਸਾਬ ਹੈ? ਨਾਮ ਦੱਸੋ।", "q_amount": "ਕਿੰਨੇ ਰੁਪਏ?",
        "q_sale_item": "ਕੀ ਵੇਚਿਆ? ਚੀਜ਼ ਦਾ ਨਾਮ ਦੱਸੋ।", "q_sale_qty": "ਕਿੰਨਾ ਵੇਚਿਆ?",
        "q_stock_item": "ਕਿਹੜੀ ਚੀਜ਼ ਆਈ?", "q_stock_qty": "ਕਿੰਨੀ ਆਈ?", "q_rival": "{a} ਜਾਂ {b}?",
        "warn_credit": "ਧਿਆਨ ਦਿਓ: ਪਹਿਲਾਂ ਹੀ {due} ਬਾਕੀ ਹੈ, ਸੁਝਾਈ ਹੱਦ {limit}। ਫਿਰ ਵੀ ਲਿਖਣਾ ਹੈ?",
        "s_intro": "ਅੱਜ ਦਾ ਹਿਸਾਬ। ਕੁੱਲ ਬਾਕੀ {total}, {n} ਗਾਹਕਾਂ ਤੋਂ।",
        "s_oldest": "ਸਭ ਤੋਂ ਪੁਰਾਣਾ ਬਾਕੀ {who} ਦਾ, {days} ਦਿਨਾਂ ਤੋਂ।", "s_low": "ਘੱਟ ਸਟਾਕ: {list}।",
        "s_expiring": "ਜਲਦੀ ਮਿਆਦ ਖ਼ਤਮ: {list}।",
        "wa_udhari": "ਸਤ ਸ੍ਰੀ ਅਕਾਲ {who}, {shop} ਵਿੱਚ ਤੁਹਾਡੇ ਖਾਤੇ ਵਿੱਚ {amt} ਉਧਾਰ ਲਿਖਿਆ ਗਿਆ। ਠੀਕ ਹੈ ਤਾਂ ਇੱਥੇ ਪੁਸ਼ਟੀ ਕਰੋ: {link}\nਪੈਸੇ ਦੇਣ ਲਈ: {pay}",
        "wa_reminder": "ਸਤ ਸ੍ਰੀ ਅਕਾਲ {who}, {shop} ਵਿੱਚ ਤੁਹਾਡੇ ਖਾਤੇ ਵਿੱਚ {amt} ਬਾਕੀ ਹੈ ({days} ਦਿਨਾਂ ਤੋਂ)। ਸਹੂਲਤ ਨਾਲ ਭੇਜ ਦਿਓ। ਧੰਨਵਾਦ।{pay}",
        "upi_not_set": "UPI ਆਈਡੀ ਸੈੱਟ ਨਹੀਂ", "pay_line": "\nਪੈਸੇ ਦੇਣ ਲਈ: {pay}",
        "trust_age": "-{n} ਪੁਰਾਣਾ ਬਾਕੀ ({days} ਦਿਨ)", "trust_open": "-{n} ਹੁਣ {amt} ਬਾਕੀ",
        "trust_paid": "+10 ਪਿਛਲੇ 30 ਦਿਨਾਂ ਵਿੱਚ ਪੈਸੇ ਦਿੱਤੇ", "trust_none": "ਕੁਝ ਬਾਕੀ ਨਹੀਂ",
    },
    "ta": {
        "rb_udhari": "{who}, {amt} கடன். சரியா?", "rb_udhari_item": "{who}, {amt} கடன், {item}. சரியா?",
        "rb_payment": "{who} {amt} கொடுத்தார் ({mode}). சரியா?", "rb_sale": "{item} விற்பனை, {amt}. சரியா?",
        "rb_stock": "{item} ஸ்டாக்கில் வந்தது. சரியா?",
        "a_due": "{who} {amt} தர வேண்டும்.", "a_nodue": "{who} எதுவும் தர வேண்டியதில்லை.",
        "a_top_owing": "மிகப் பழைய நிலுவை: {who}, {days} நாட்களாக, {amt}.", "a_none_owing": "யாருக்கும் நிலுவை இல்லை.",
        "a_top_selling": "இந்த வாரம் அதிகம் விற்றவை: {list}.", "a_no_sales": "இந்த வாரம் விற்பனை இல்லை.",
        "a_item_stock": "{item}: {qty} {unit} உள்ளது (குறைந்தது {min} வேண்டும்).",
        "a_low": "குறைந்த ஸ்டாக்: {list}.", "a_all_ok": "எல்லா ஸ்டாக்கும் சரியாக உள்ளது.", "a_expiring": " விரைவில் காலாவதி: {list}.",
        "a_reorder": "வாங்க வேண்டியவை: {list}.", "a_no_reorder": "இப்போது எதுவும் வாங்க தேவையில்லை.",
        "a_unknown": "இந்தக் கேள்வி புரியவில்லை. இப்படிக் கேளுங்கள்: 'ரமேஷ் எவ்வளவு தர வேண்டும்?'",
        "q_unknown": "புரியவில்லை. மீண்டும் சொல்லுங்கள், உதாரணமாக 'ரமேஷ் 200 கடன்'.",
        "q_who": "யாருடைய கணக்கு? பெயரைச் சொல்லுங்கள்.", "q_amount": "எத்தனை ரூபாய்?",
        "q_sale_item": "என்ன விற்றீர்கள்? பொருளின் பெயரைச் சொல்லுங்கள்.", "q_sale_qty": "எவ்வளவு விற்றீர்கள்?",
        "q_stock_item": "எந்தப் பொருள் வந்தது?", "q_stock_qty": "எவ்வளவு வந்தது?", "q_rival": "{a} அல்லது {b}?",
        "warn_credit": "கவனம்: ஏற்கனவே {due} நிலுவை, பரிந்துரைக்கப்பட்ட வரம்பு {limit}. இருந்தாலும் எழுதவா?",
        "s_intro": "இன்றைய கணக்கு. மொத்த நிலுவை {total}, {n} வாடிக்கையாளர்களிடம்.",
        "s_oldest": "மிகப் பழைய நிலுவை: {who}, {days} நாட்களாக.", "s_low": "குறைந்த ஸ்டாக்: {list}.",
        "s_expiring": "விரைவில் காலாவதி: {list}.",
        "wa_udhari": "வணக்கம் {who}, {shop} கடையில் உங்கள் கணக்கில் {amt} கடன் எழுதப்பட்டது. சரியென்றால் இங்கே உறுதிசெய்யுங்கள்: {link}\nபணம் செலுத்த: {pay}",
        "wa_reminder": "வணக்கம் {who}, {shop} கடையில் உங்கள் கணக்கில் {amt} நிலுவை உள்ளது ({days} நாட்களாக). வசதியான போது அனுப்புங்கள். நன்றி.{pay}",
        "upi_not_set": "UPI ஐடி அமைக்கப்படவில்லை", "pay_line": "\nபணம் செலுத்த: {pay}",
        "trust_age": "-{n} பழைய நிலுவை ({days} நாட்கள்)", "trust_open": "-{n} இப்போது {amt} நிலுவை",
        "trust_paid": "+10 கடந்த 30 நாட்களில் பணம் கொடுத்தார்", "trust_none": "நிலுவை இல்லை",
    },
    "te": {
        "rb_udhari": "{who}, {amt} అప్పు. సరేనా?", "rb_udhari_item": "{who}, {amt} అప్పు, {item}. సరేనా?",
        "rb_payment": "{who} {amt} ఇచ్చారు ({mode}). సరేనా?", "rb_sale": "{item} అమ్మకం, {amt}. సరేనా?",
        "rb_stock": "{item} స్టాక్‌లోకి వచ్చింది. సరేనా?",
        "a_due": "{who} {amt} ఇవ్వాలి.", "a_nodue": "{who} ఏమీ ఇవ్వనక్కర్లేదు.",
        "a_top_owing": "అన్నిటికంటే పాత బాకీ: {who}, {days} రోజులుగా, {amt}.", "a_none_owing": "ఎవరికీ బాకీ లేదు.",
        "a_top_selling": "ఈ వారం ఎక్కువగా అమ్ముడైనవి: {list}.", "a_no_sales": "ఈ వారం అమ్మకాలు లేవు.",
        "a_item_stock": "{item}: {qty} {unit} ఉంది (కనీసం {min} కావాలి).",
        "a_low": "తక్కువ స్టాక్: {list}.", "a_all_ok": "స్టాక్ అంతా బాగుంది.", "a_expiring": " త్వరలో గడువు ముగిసేవి: {list}.",
        "a_reorder": "తెప్పించాల్సినవి: {list}.", "a_no_reorder": "ఇప్పుడు ఏమీ తెప్పించనక్కర్లేదు.",
        "a_unknown": "ఈ ప్రశ్న అర్థం కాలేదు. ఇలా అడగండి: 'రమేష్ ఎంత ఇవ్వాలి?'",
        "q_unknown": "అర్థం కాలేదు. మళ్ళీ చెప్పండి, ఉదాహరణకు 'రమేష్ 200 అప్పు'.",
        "q_who": "ఎవరి లెక్క? పేరు చెప్పండి.", "q_amount": "ఎన్ని రూపాయలు?",
        "q_sale_item": "ఏమి అమ్మారు? వస్తువు పేరు చెప్పండి.", "q_sale_qty": "ఎంత అమ్మారు?",
        "q_stock_item": "ఏ వస్తువు వచ్చింది?", "q_stock_qty": "ఎంత వచ్చింది?", "q_rival": "{a} లేదా {b}?",
        "warn_credit": "జాగ్రత్త: ఇప్పటికే {due} బాకీ ఉంది, సూచించిన పరిమితి {limit}. అయినా రాయాలా?",
        "s_intro": "ఈరోజు లెక్క. మొత్తం బాకీ {total}, {n} మంది కస్టమర్ల నుండి.",
        "s_oldest": "అన్నిటికంటే పాత బాకీ: {who}, {days} రోజులుగా.", "s_low": "తక్కువ స్టాక్: {list}.",
        "s_expiring": "త్వరలో గడువు ముగిసేవి: {list}.",
        "wa_udhari": "నమస్తే {who}, {shop}లో మీ ఖాతాలో {amt} అప్పు రాయబడింది. సరైనదైతే ఇక్కడ నిర్ధారించండి: {link}\nచెల్లించడానికి: {pay}",
        "wa_reminder": "నమస్తే {who}, {shop}లో మీ ఖాతాలో {amt} బాకీ ఉంది ({days} రోజులుగా). వీలైనప్పుడు పంపండి. ధన్యవాదాలు.{pay}",
        "upi_not_set": "UPI ఐడి సెట్ చేయలేదు", "pay_line": "\nచెల్లించడానికి: {pay}",
        "trust_age": "-{n} పాత బాకీ ({days} రోజులు)", "trust_open": "-{n} ఇప్పుడు {amt} బాకీ",
        "trust_paid": "+10 గత 30 రోజుల్లో చెల్లించారు", "trust_none": "బాకీ లేదు",
    },
    "kn": {
        "rb_udhari": "{who}, {amt} ಸಾಲ. ಸರಿಯೇ?", "rb_udhari_item": "{who}, {amt} ಸಾಲ, {item}. ಸರಿಯೇ?",
        "rb_payment": "{who} {amt} ಕೊಟ್ಟರು ({mode}). ಸರಿಯೇ?", "rb_sale": "{item} ಮಾರಾಟ, {amt}. ಸರಿಯೇ?",
        "rb_stock": "{item} ಸ್ಟಾಕ್‌ಗೆ ಬಂತು. ಸರಿಯೇ?",
        "a_due": "{who} {amt} ಕೊಡಬೇಕು.", "a_nodue": "{who} ಏನೂ ಕೊಡಬೇಕಿಲ್ಲ.",
        "a_top_owing": "ಅತ್ಯಂತ ಹಳೆಯ ಬಾಕಿ: {who}, {days} ದಿನಗಳಿಂದ, {amt}.", "a_none_owing": "ಯಾರದೂ ಬಾಕಿ ಇಲ್ಲ.",
        "a_top_selling": "ಈ ವಾರ ಹೆಚ್ಚು ಮಾರಾಟವಾದವು: {list}.", "a_no_sales": "ಈ ವಾರ ಮಾರಾಟ ಇಲ್ಲ.",
        "a_item_stock": "{item}: {qty} {unit} ಉಳಿದಿದೆ (ಕನಿಷ್ಠ {min} ಬೇಕು).",
        "a_low": "ಕಡಿಮೆ ಸ್ಟಾಕ್: {list}.", "a_all_ok": "ಎಲ್ಲಾ ಸ್ಟಾಕ್ ಸರಿಯಾಗಿದೆ.", "a_expiring": " ಬೇಗ ಅವಧಿ ಮುಗಿಯುವವು: {list}.",
        "a_reorder": "ತರಿಸಬೇಕಾದವು: {list}.", "a_no_reorder": "ಈಗ ಏನೂ ತರಿಸುವ ಅಗತ್ಯವಿಲ್ಲ.",
        "a_unknown": "ಈ ಪ್ರಶ್ನೆ ಅರ್ಥವಾಗಲಿಲ್ಲ. ಹೀಗೆ ಕೇಳಿ: 'ರಮೇಶ್ ಎಷ್ಟು ಕೊಡಬೇಕು?'",
        "q_unknown": "ಅರ್ಥವಾಗಲಿಲ್ಲ. ಮತ್ತೆ ಹೇಳಿ, ಉದಾಹರಣೆಗೆ 'ರಮೇಶ್ 200 ಸಾಲ'.",
        "q_who": "ಯಾರ ಲೆಕ್ಕ? ಹೆಸರು ಹೇಳಿ.", "q_amount": "ಎಷ್ಟು ರೂಪಾಯಿ?",
        "q_sale_item": "ಏನು ಮಾರಿದಿರಿ? ವಸ್ತುವಿನ ಹೆಸರು ಹೇಳಿ.", "q_sale_qty": "ಎಷ್ಟು ಮಾರಿದಿರಿ?",
        "q_stock_item": "ಯಾವ ವಸ್ತು ಬಂತು?", "q_stock_qty": "ಎಷ್ಟು ಬಂತು?", "q_rival": "{a} ಅಥವಾ {b}?",
        "warn_credit": "ಎಚ್ಚರಿಕೆ: ಈಗಾಗಲೇ {due} ಬಾಕಿ ಇದೆ, ಸೂಚಿಸಿದ ಮಿತಿ {limit}. ಆದರೂ ಬರೆಯಬೇಕೇ?",
        "s_intro": "ಇಂದಿನ ಲೆಕ್ಕ. ಒಟ್ಟು ಬಾಕಿ {total}, {n} ಗ್ರಾಹಕರಿಂದ.",
        "s_oldest": "ಅತ್ಯಂತ ಹಳೆಯ ಬಾಕಿ: {who}, {days} ದಿನಗಳಿಂದ.", "s_low": "ಕಡಿಮೆ ಸ್ಟಾಕ್: {list}.",
        "s_expiring": "ಬೇಗ ಅವಧಿ ಮುಗಿಯುವವು: {list}.",
        "wa_udhari": "ನಮಸ್ಕಾರ {who}, {shop} ಅಂಗಡಿಯಲ್ಲಿ ನಿಮ್ಮ ಖಾತೆಗೆ {amt} ಸಾಲ ಬರೆಯಲಾಗಿದೆ. ಸರಿಯಾಗಿದ್ದರೆ ಇಲ್ಲಿ ದೃಢೀಕರಿಸಿ: {link}\nಪಾವತಿಸಲು: {pay}",
        "wa_reminder": "ನಮಸ್ಕಾರ {who}, {shop} ಅಂಗಡಿಯಲ್ಲಿ ನಿಮ್ಮ ಖಾತೆಯಲ್ಲಿ {amt} ಬಾಕಿ ಇದೆ ({days} ದಿನಗಳಿಂದ). ಅನುಕೂಲವಾದಾಗ ಕಳುಹಿಸಿ. ಧನ್ಯವಾದಗಳು.{pay}",
        "upi_not_set": "UPI ಐಡಿ ಹೊಂದಿಸಿಲ್ಲ", "pay_line": "\nಪಾವತಿಸಲು: {pay}",
        "trust_age": "-{n} ಹಳೆಯ ಬಾಕಿ ({days} ದಿನ)", "trust_open": "-{n} ಈಗ {amt} ಬಾಕಿ",
        "trust_paid": "+10 ಕಳೆದ 30 ದಿನಗಳಲ್ಲಿ ಪಾವತಿಸಿದ್ದಾರೆ", "trust_none": "ಬಾಕಿ ಇಲ್ಲ",
    },
    "ml": {
        "rb_udhari": "{who}, {amt} കടം. ശരിയാണോ?", "rb_udhari_item": "{who}, {amt} കടം, {item}. ശരിയാണോ?",
        "rb_payment": "{who} {amt} തന്നു ({mode}). ശരിയാണോ?", "rb_sale": "{item} വിറ്റു, {amt}. ശരിയാണോ?",
        "rb_stock": "{item} സ്റ്റോക്കിൽ വന്നു. ശരിയാണോ?",
        "a_due": "{who} {amt} തരാനുണ്ട്.", "a_nodue": "{who} ഒന്നും തരാനില്ല.",
        "a_top_owing": "ഏറ്റവും പഴയ കുടിശ്ശിക: {who}, {days} ദിവസമായി, {amt}.", "a_none_owing": "ആർക്കും കുടിശ്ശികയില്ല.",
        "a_top_selling": "ഈ ആഴ്ച ഏറ്റവും കൂടുതൽ വിറ്റത്: {list}.", "a_no_sales": "ഈ ആഴ്ച വിൽപ്പനയില്ല.",
        "a_item_stock": "{item}: {qty} {unit} ബാക്കി (കുറഞ്ഞത് {min} വേണം).",
        "a_low": "കുറഞ്ഞ സ്റ്റോക്ക്: {list}.", "a_all_ok": "എല്ലാ സ്റ്റോക്കും ശരിയാണ്.", "a_expiring": " ഉടൻ കാലാവധി തീരുന്നവ: {list}.",
        "a_reorder": "വാങ്ങേണ്ടവ: {list}.", "a_no_reorder": "ഇപ്പോൾ ഒന്നും വാങ്ങേണ്ടതില്ല.",
        "a_unknown": "ഈ ചോദ്യം മനസ്സിലായില്ല. ഇങ്ങനെ ചോദിക്കൂ: 'രമേഷ് എത്ര തരാനുണ്ട്?'",
        "q_unknown": "മനസ്സിലായില്ല. വീണ്ടും പറയൂ, ഉദാഹരണത്തിന് 'രമേഷ് 200 കടം'.",
        "q_who": "ആരുടെ കണക്കാണ്? പേര് പറയൂ.", "q_amount": "എത്ര രൂപ?",
        "q_sale_item": "എന്താണ് വിറ്റത്? സാധനത്തിന്റെ പേര് പറയൂ.", "q_sale_qty": "എത്ര വിറ്റു?",
        "q_stock_item": "ഏത് സാധനമാണ് വന്നത്?", "q_stock_qty": "എത്ര വന്നു?", "q_rival": "{a} അല്ലെങ്കിൽ {b}?",
        "warn_credit": "ശ്രദ്ധിക്കുക: ഇതിനകം {due} കുടിശ്ശികയുണ്ട്, നിർദ്ദേശിച്ച പരിധി {limit}. എന്നിട്ടും എഴുതണോ?",
        "s_intro": "ഇന്നത്തെ കണക്ക്. ആകെ കുടിശ്ശിക {total}, {n} ഉപഭോക്താക്കളിൽ നിന്ന്.",
        "s_oldest": "ഏറ്റവും പഴയ കുടിശ്ശിക: {who}, {days} ദിവസമായി.", "s_low": "കുറഞ്ഞ സ്റ്റോക്ക്: {list}.",
        "s_expiring": "ഉടൻ കാലാവധി തീരുന്നവ: {list}.",
        "wa_udhari": "നമസ്കാരം {who}, {shop} കടയിൽ നിങ്ങളുടെ അക്കൗണ്ടിൽ {amt} കടം എഴുതി. ശരിയാണെങ്കിൽ ഇവിടെ സ്ഥിരീകരിക്കൂ: {link}\nപണം നൽകാൻ: {pay}",
        "wa_reminder": "നമസ്കാരം {who}, {shop} കടയിൽ നിങ്ങളുടെ അക്കൗണ്ടിൽ {amt} കുടിശ്ശികയുണ്ട് ({days} ദിവസമായി). സൗകര്യം പോലെ അയയ്ക്കൂ. നന്ദി.{pay}",
        "upi_not_set": "UPI ഐഡി സജ്ജമാക്കിയിട്ടില്ല", "pay_line": "\nപണം നൽകാൻ: {pay}",
        "trust_age": "-{n} പഴയ കുടിശ്ശിക ({days} ദിവസം)", "trust_open": "-{n} ഇപ്പോൾ {amt} കുടിശ്ശിക",
        "trust_paid": "+10 കഴിഞ്ഞ 30 ദിവസത്തിൽ പണം തന്നു", "trust_none": "കുടിശ്ശികയില്ല",
    },
}


def fmt(n):
    return f"{n:g}"


class Name:
    """A customer or item name, with the shop's aliases (one may be written in Devanagari)."""
    def __init__(self, name, aliases=""):
        self.name, self.aliases = name or "", aliases or ""


class Money:
    def __init__(self, n):
        self.n = n


class Qty:  # "2 kg Aloo": quantity, unit and item name
    def __init__(self, qty, unit, item):
        self.qty, self.unit, self.item = qty, unit, item


class Many:  # a list of values joined with commas
    def __init__(self, values):
        self.values = list(values)


class Unit:
    def __init__(self, unit):
        self.unit = unit


class Sold:  # "Maggi (10 packet)" in the best-sellers answer
    def __init__(self, item, qty, unit):
        self.item, self.qty, self.unit = item, qty, unit


class Need:  # "Maggi 4 packet" in the reorder answer
    def __init__(self, item, qty, unit):
        self.item, self.qty, self.unit = item, qty, unit


class Mode:
    def __init__(self, mode):
        self.mode = mode


def _deva_name(n):
    for a in n.aliases.split(","):
        a = a.strip()
        if a and any("ऀ" <= ch <= "ॿ" for ch in a):
            return a
    return roman_to_devanagari(n.name)


def name_in(n, lang):
    if lang in ("hinglish", "en") or not n.name:
        return n.name
    deva = _deva_name(n)
    return deva if lang in DEVANAGARI_LANGS else (devanagari_to_script(deva, lang) or n.name)


def unit_in(u, lang):
    return UNITS.get(lang, {}).get(u or "", u or "")


def _render(value, lang, spoken):
    if isinstance(value, Name):
        return name_in(value, lang)
    if isinstance(value, Money):
        return f"{fmt(value.n)} {RUPEES[lang]}" if spoken else f"₹{fmt(value.n)}"
    if isinstance(value, Unit):
        return unit_in(value.unit, lang)
    if isinstance(value, Mode):
        return MODES[lang].get(value.mode, value.mode)
    if isinstance(value, Qty):
        parts = [fmt(value.qty) if value.qty else "", unit_in(value.unit, lang), name_in(value.item, lang)]
        return " ".join(p for p in parts if p)
    if isinstance(value, Sold):
        return f"{name_in(value.item, lang)} ({fmt(value.qty)} {unit_in(value.unit, lang)})"
    if isinstance(value, Need):
        return f"{name_in(value.item, lang)} {fmt(value.qty)} {unit_in(value.unit, lang)}"
    if isinstance(value, Many):
        return ", ".join(_render(v, lang, spoken) for v in value.values)
    if isinstance(value, float):
        return fmt(value)
    return str(value)


def render(lang, key, spoken=False, **params):
    lang = norm_lang(lang)
    template = T[lang].get(key) or T[DEFAULT][key]
    return template.format(**{k: _render(v, lang, spoken) for k, v in params.items()})


def say_lang(lang):
    lang = norm_lang(lang)
    return SPEECH_LANG.get(lang, lang)


def both(lang, key, **params):
    """(text to show, text to speak) for one reply."""
    return render(lang, key, **params), render(say_lang(lang), key, spoken=True, **params)


# ---- Customer confirm page, statement page and server messages ----
# Hinglish strings are word for word what these pages said before, so the default pages look the same.
# The eight beta languages share the same caveat as above: no native speaker's review yet.
LANG_NAMES = {"hinglish": "Hinglish", "hi": "हिन्दी", "en": "English", "mr": "मराठी", "gu": "ગુજરાતી", "bn": "বাংলা",
              "pa": "ਪੰਜਾਬੀ", "ta": "தமிழ்", "te": "తెలుగు", "kn": "ಕನ್ನಡ", "ml": "മലയാളം"}
HTML_LANG = {"hinglish": "hi"}  # <html lang>; the rest use their own code

PAGES = {
    "hinglish": {
        "cp_not_found_h": "Link nahi mila", "cp_not_found_p": "Yeh link galat hai ya purana ho gaya.",
        "cp_cancel_h": "Entry cancel ho chuki hai",
        "cp_cancel_p": "{who}, {amt} ki yeh udhari dukaan ne cancel kar di hai. Kuch karna nahi hai.",
        "cp_thanks_h": "Dhanyavaad {who}", "cp_thanks_p": "Aapne {amt} ki udhari confirm kar di hai.",
        "cp_ask_h": "{who}, kya yeh sahi hai?", "cp_written": "Udhari, likhi gayi {date}", "cp_yes": "Haan, sahi hai",
        "cp_wrong": "Galat hai to dukaan se baat karein.",
        "st_page_title": "Statement - {who}", "st_title": "Khata: {who}", "st_date": "Date", "st_type": "Type",
        "st_amount": "Amount", "st_confirmed": "Customer confirmed", "st_balance": "Balance", "st_udhari": "udhari",
        "st_payment": "payment", "st_yes": "haan", "st_due": "Baaki",
        "st_note": "Cancelled entries are not shown; see the audit log.", "st_print": "Print / PDF",
        "e_too_long": "Recording bahut lambi hai. Chhota bolein.",
        "e_rate": "Thoda ruk kar bolein, bahut jaldi jaldi bola gaya.",
        "e_no_key": "WISPR_API_KEY not set. Type the entry instead.",
        "e_offline": "Internet nahi hai. Awaaz save kar li, net aane par likhunga.",
        "e_voice_failed": "Voice service error. Dobara koshish karein.",
        "e_draft_expired": "Draft expired. Please say it again.",
        "e_entry_gone": "Entry not found or already cancelled", "e_no_due": "Is customer ka kuch baaki nahi hai",
        "e_not_found": "Customer not found", "e_pin": "PIN galat hai.", "e_login": "Dukaan ka PIN daaliye.",
    },
    "en": {
        "cp_not_found_h": "Link not found", "cp_not_found_p": "This link is wrong or has expired.",
        "cp_cancel_h": "This entry was cancelled",
        "cp_cancel_p": "{who}, the shop has cancelled this credit of {amt}. There is nothing to do.",
        "cp_thanks_h": "Thank you, {who}", "cp_thanks_p": "You have confirmed the credit of {amt}.",
        "cp_ask_h": "{who}, is this correct?", "cp_written": "Credit, written on {date}", "cp_yes": "Yes, it's correct",
        "cp_wrong": "If it's wrong, please talk to the shop.",
        "st_page_title": "Statement - {who}", "st_title": "Account: {who}", "st_date": "Date", "st_type": "Type",
        "st_amount": "Amount", "st_confirmed": "Customer confirmed", "st_balance": "Balance", "st_udhari": "credit",
        "st_payment": "payment", "st_yes": "yes", "st_due": "Due",
        "st_note": "Cancelled entries are not shown; see the audit log.", "st_print": "Print / PDF",
        "e_too_long": "The recording is too long. Please say it in shorter parts.",
        "e_rate": "Please wait a moment: too many recordings too quickly.",
        "e_no_key": "Voice service key not set. Type the entry instead.",
        "e_offline": "No internet. The recording is saved; I'll write it when the net is back.",
        "e_voice_failed": "Voice service error. Please try again.",
        "e_draft_expired": "This entry expired. Please say it again.",
        "e_entry_gone": "Entry not found or already cancelled.", "e_no_due": "This customer owes nothing.",
        "e_not_found": "Customer not found.", "e_pin": "Wrong PIN.", "e_login": "Enter the shop PIN.",
    },
    "hi": {
        "cp_not_found_h": "लिंक नहीं मिला", "cp_not_found_p": "यह लिंक गलत है या पुराना हो गया है।",
        "cp_cancel_h": "यह एंट्री रद्द हो चुकी है",
        "cp_cancel_p": "{who}, {amt} की यह उधारी दुकान ने रद्द कर दी है। कुछ करने की ज़रूरत नहीं।",
        "cp_thanks_h": "धन्यवाद {who}", "cp_thanks_p": "आपने {amt} की उधारी की पुष्टि कर दी है।",
        "cp_ask_h": "{who}, क्या यह सही है?", "cp_written": "उधारी, {date} को लिखी गई", "cp_yes": "हाँ, सही है",
        "cp_wrong": "गलत है तो दुकान से बात करें।",
        "st_page_title": "खाता - {who}", "st_title": "खाता: {who}", "st_date": "तारीख", "st_type": "प्रकार",
        "st_amount": "रकम", "st_confirmed": "ग्राहक ने माना", "st_balance": "शेष", "st_udhari": "उधारी",
        "st_payment": "जमा", "st_yes": "हाँ", "st_due": "बाकी",
        "st_note": "रद्द की गई एंट्री यहाँ नहीं दिखतीं; ऑडिट लॉग देखें।", "st_print": "प्रिंट / PDF",
        "e_too_long": "रिकॉर्डिंग बहुत लंबी है। छोटा बोलें।", "e_rate": "थोड़ा रुककर बोलें, बहुत जल्दी-जल्दी बोला गया।",
        "e_no_key": "वॉइस सेवा की चाबी सेट नहीं है। एंट्री टाइप कर दें।",
        "e_offline": "इंटरनेट नहीं है। आवाज़ सेव कर ली, नेट आने पर लिखूँगा।",
        "e_voice_failed": "वॉइस सेवा में दिक्कत है। दोबारा कोशिश करें।", "e_draft_expired": "एंट्री पुरानी हो गई। दोबारा बोलें।",
        "e_entry_gone": "एंट्री नहीं मिली या पहले ही रद्द हो चुकी है।", "e_no_due": "इस ग्राहक का कुछ बाकी नहीं है।",
        "e_not_found": "ग्राहक नहीं मिला।", "e_pin": "PIN गलत है।", "e_login": "दुकान का PIN डालें।",
    },
    "mr": {
        "cp_not_found_h": "लिंक सापडली नाही", "cp_not_found_p": "ही लिंक चुकीची आहे किंवा जुनी झाली आहे.",
        "cp_cancel_h": "ही नोंद रद्द झाली आहे",
        "cp_cancel_p": "{who}, {amt} ची ही उधारी दुकानाने रद्द केली आहे. काही करायची गरज नाही.",
        "cp_thanks_h": "धन्यवाद {who}", "cp_thanks_p": "तुम्ही {amt} च्या उधारीची पुष्टी केली आहे.",
        "cp_ask_h": "{who}, हे बरोबर आहे का?", "cp_written": "उधारी, {date} रोजी नोंदवली", "cp_yes": "हो, बरोबर आहे",
        "cp_wrong": "चुकीचे असल्यास दुकानाशी बोला.",
        "st_page_title": "खाते - {who}", "st_title": "खाते: {who}", "st_date": "तारीख", "st_type": "प्रकार",
        "st_amount": "रक्कम", "st_confirmed": "ग्राहकाने मान्य केले", "st_balance": "शिल्लक", "st_udhari": "उधारी",
        "st_payment": "जमा", "st_yes": "हो", "st_due": "बाकी",
        "st_note": "रद्द केलेल्या नोंदी येथे दिसत नाहीत; ऑडिट लॉग पहा.", "st_print": "प्रिंट / PDF",
        "e_too_long": "रेकॉर्डिंग खूप लांब आहे. थोडक्यात बोला.", "e_rate": "थोडे थांबून बोला, खूप पटापट बोलले गेले.",
        "e_no_key": "व्हॉइस सेवेची की सेट नाही. नोंद टाइप करा.",
        "e_offline": "इंटरनेट नाही. आवाज जतन केला, नेट आल्यावर लिहीन.",
        "e_voice_failed": "व्हॉइस सेवेत अडचण आहे. पुन्हा प्रयत्न करा.", "e_draft_expired": "ही नोंद जुनी झाली. पुन्हा बोला.",
        "e_entry_gone": "नोंद सापडली नाही किंवा आधीच रद्द झाली आहे.", "e_no_due": "या ग्राहकाचे काही बाकी नाही.",
        "e_not_found": "ग्राहक सापडला नाही.", "e_pin": "PIN चुकीचा आहे.", "e_login": "दुकानाचा PIN टाका.",
    },
    "gu": {
        "cp_not_found_h": "લિંક મળી નહીં", "cp_not_found_p": "આ લિંક ખોટી છે અથવા જૂની થઈ ગઈ છે.",
        "cp_cancel_h": "આ એન્ટ્રી રદ થઈ ગઈ છે",
        "cp_cancel_p": "{who}, {amt}નું આ ઉધાર દુકાને રદ કર્યું છે. કંઈ કરવાની જરૂર નથી.",
        "cp_thanks_h": "આભાર {who}", "cp_thanks_p": "તમે {amt}ના ઉધારની પુષ્ટિ કરી છે.",
        "cp_ask_h": "{who}, શું આ બરાબર છે?", "cp_written": "ઉધાર, {date}ના રોજ લખાયું", "cp_yes": "હા, બરાબર છે",
        "cp_wrong": "ખોટું હોય તો દુકાન સાથે વાત કરો.",
        "st_page_title": "ખાતું - {who}", "st_title": "ખાતું: {who}", "st_date": "તારીખ", "st_type": "પ્રકાર",
        "st_amount": "રકમ", "st_confirmed": "ગ્રાહકે માન્યું", "st_balance": "બાકી રકમ", "st_udhari": "ઉધાર",
        "st_payment": "જમા", "st_yes": "હા", "st_due": "બાકી",
        "st_note": "રદ કરેલી એન્ટ્રીઓ અહીં દેખાતી નથી; ઓડિટ લોગ જુઓ.", "st_print": "પ્રિન્ટ / PDF",
        "e_too_long": "રેકોર્ડિંગ બહુ લાંબું છે. ટૂંકમાં બોલો.", "e_rate": "થોડું રોકાઈને બોલો, બહુ ઝડપથી બોલાયું.",
        "e_no_key": "વોઇસ સેવાની કી સેટ નથી. એન્ટ્રી ટાઇપ કરો.",
        "e_offline": "ઇન્ટરનેટ નથી. અવાજ સાચવી લીધો, નેટ આવે ત્યારે લખીશ.",
        "e_voice_failed": "વોઇસ સેવામાં તકલીફ છે. ફરી પ્રયાસ કરો.", "e_draft_expired": "એન્ટ્રી જૂની થઈ ગઈ. ફરી બોલો.",
        "e_entry_gone": "એન્ટ્રી મળી નહીં અથવા પહેલેથી રદ થઈ ગઈ છે.", "e_no_due": "આ ગ્રાહકનું કંઈ બાકી નથી.",
        "e_not_found": "ગ્રાહક મળ્યો નહીં.", "e_pin": "PIN ખોટો છે.", "e_login": "દુકાનનો PIN નાખો.",
    },
    "bn": {
        "cp_not_found_h": "লিংক পাওয়া যায়নি", "cp_not_found_p": "এই লিংকটি ভুল বা পুরনো হয়ে গেছে।",
        "cp_cancel_h": "এই এন্ট্রি বাতিল হয়ে গেছে",
        "cp_cancel_p": "{who}, {amt}-এর এই বাকি দোকান বাতিল করেছে। কিছু করার দরকার নেই।",
        "cp_thanks_h": "ধন্যবাদ {who}", "cp_thanks_p": "আপনি {amt}-এর বাকি নিশ্চিত করেছেন।",
        "cp_ask_h": "{who}, এটা কি ঠিক?", "cp_written": "বাকি, {date} তারিখে লেখা", "cp_yes": "হ্যাঁ, ঠিক আছে",
        "cp_wrong": "ভুল হলে দোকানের সঙ্গে কথা বলুন।",
        "st_page_title": "খাতা - {who}", "st_title": "খাতা: {who}", "st_date": "তারিখ", "st_type": "ধরন",
        "st_amount": "পরিমাণ", "st_confirmed": "গ্রাহক মেনেছেন", "st_balance": "ব্যালান্স", "st_udhari": "বাকি",
        "st_payment": "জমা", "st_yes": "হ্যাঁ", "st_due": "বাকি",
        "st_note": "বাতিল এন্ট্রি এখানে দেখানো হয় না; অডিট লগ দেখুন।", "st_print": "প্রিন্ট / PDF",
        "e_too_long": "রেকর্ডিং খুব লম্বা। ছোট করে বলুন।", "e_rate": "একটু থেমে বলুন, খুব তাড়াতাড়ি বলা হয়েছে।",
        "e_no_key": "ভয়েস পরিষেবার কী সেট নেই। এন্ট্রি টাইপ করুন।",
        "e_offline": "ইন্টারনেট নেই। আওয়াজ সেভ করা হয়েছে, নেট এলে লিখব।",
        "e_voice_failed": "ভয়েস পরিষেবায় সমস্যা। আবার চেষ্টা করুন।", "e_draft_expired": "এন্ট্রির সময় পেরিয়ে গেছে। আবার বলুন।",
        "e_entry_gone": "এন্ট্রি পাওয়া যায়নি বা আগেই বাতিল হয়েছে।", "e_no_due": "এই গ্রাহকের কিছু বাকি নেই।",
        "e_not_found": "গ্রাহক পাওয়া যায়নি।", "e_pin": "PIN ভুল।", "e_login": "দোকানের PIN দিন।",
    },
    "pa": {
        "cp_not_found_h": "ਲਿੰਕ ਨਹੀਂ ਮਿਲਿਆ", "cp_not_found_p": "ਇਹ ਲਿੰਕ ਗਲਤ ਹੈ ਜਾਂ ਪੁਰਾਣਾ ਹੋ ਗਿਆ ਹੈ।",
        "cp_cancel_h": "ਇਹ ਐਂਟਰੀ ਰੱਦ ਹੋ ਚੁੱਕੀ ਹੈ",
        "cp_cancel_p": "{who}, {amt} ਦਾ ਇਹ ਉਧਾਰ ਦੁਕਾਨ ਨੇ ਰੱਦ ਕਰ ਦਿੱਤਾ ਹੈ। ਕੁਝ ਕਰਨ ਦੀ ਲੋੜ ਨਹੀਂ।",
        "cp_thanks_h": "ਧੰਨਵਾਦ {who}", "cp_thanks_p": "ਤੁਸੀਂ {amt} ਦੇ ਉਧਾਰ ਦੀ ਪੁਸ਼ਟੀ ਕਰ ਦਿੱਤੀ ਹੈ।",
        "cp_ask_h": "{who}, ਕੀ ਇਹ ਸਹੀ ਹੈ?", "cp_written": "ਉਧਾਰ, {date} ਨੂੰ ਲਿਖਿਆ", "cp_yes": "ਹਾਂ, ਸਹੀ ਹੈ",
        "cp_wrong": "ਗਲਤ ਹੈ ਤਾਂ ਦੁਕਾਨ ਨਾਲ ਗੱਲ ਕਰੋ।",
        "st_page_title": "ਖਾਤਾ - {who}", "st_title": "ਖਾਤਾ: {who}", "st_date": "ਤਾਰੀਖ", "st_type": "ਕਿਸਮ",
        "st_amount": "ਰਕਮ", "st_confirmed": "ਗਾਹਕ ਨੇ ਮੰਨਿਆ", "st_balance": "ਬਕਾਇਆ", "st_udhari": "ਉਧਾਰ",
        "st_payment": "ਜਮ੍ਹਾ", "st_yes": "ਹਾਂ", "st_due": "ਬਾਕੀ",
        "st_note": "ਰੱਦ ਕੀਤੀਆਂ ਐਂਟਰੀਆਂ ਇੱਥੇ ਨਹੀਂ ਦਿਖਦੀਆਂ; ਆਡਿਟ ਲੌਗ ਵੇਖੋ।", "st_print": "ਪ੍ਰਿੰਟ / PDF",
        "e_too_long": "ਰਿਕਾਰਡਿੰਗ ਬਹੁਤ ਲੰਬੀ ਹੈ। ਛੋਟਾ ਬੋਲੋ।", "e_rate": "ਥੋੜ੍ਹਾ ਰੁਕ ਕੇ ਬੋਲੋ, ਬਹੁਤ ਜਲਦੀ ਬੋਲਿਆ ਗਿਆ।",
        "e_no_key": "ਵੌਇਸ ਸੇਵਾ ਦੀ ਕੁੰਜੀ ਸੈੱਟ ਨਹੀਂ। ਐਂਟਰੀ ਟਾਈਪ ਕਰੋ।",
        "e_offline": "ਇੰਟਰਨੈੱਟ ਨਹੀਂ ਹੈ। ਆਵਾਜ਼ ਸੇਵ ਕਰ ਲਈ, ਨੈੱਟ ਆਉਣ ਤੇ ਲਿਖਾਂਗਾ।",
        "e_voice_failed": "ਵੌਇਸ ਸੇਵਾ ਵਿੱਚ ਦਿੱਕਤ ਹੈ। ਦੁਬਾਰਾ ਕੋਸ਼ਿਸ਼ ਕਰੋ।", "e_draft_expired": "ਐਂਟਰੀ ਪੁਰਾਣੀ ਹੋ ਗਈ। ਦੁਬਾਰਾ ਬੋਲੋ।",
        "e_entry_gone": "ਐਂਟਰੀ ਨਹੀਂ ਮਿਲੀ ਜਾਂ ਪਹਿਲਾਂ ਹੀ ਰੱਦ ਹੋ ਚੁੱਕੀ ਹੈ।", "e_no_due": "ਇਸ ਗਾਹਕ ਦਾ ਕੁਝ ਬਾਕੀ ਨਹੀਂ।",
        "e_not_found": "ਗਾਹਕ ਨਹੀਂ ਮਿਲਿਆ।", "e_pin": "PIN ਗਲਤ ਹੈ।", "e_login": "ਦੁਕਾਨ ਦਾ PIN ਪਾਓ।",
    },
    "ta": {
        "cp_not_found_h": "இணைப்பு கிடைக்கவில்லை", "cp_not_found_p": "இந்த இணைப்பு தவறானது அல்லது காலாவதியானது.",
        "cp_cancel_h": "இந்தப் பதிவு ரத்து செய்யப்பட்டது",
        "cp_cancel_p": "{who}, {amt} கடனைக் கடை ரத்து செய்துவிட்டது. நீங்கள் எதுவும் செய்ய வேண்டாம்.",
        "cp_thanks_h": "நன்றி {who}", "cp_thanks_p": "{amt} கடனை நீங்கள் உறுதிப்படுத்தினீர்கள்.",
        "cp_ask_h": "{who}, இது சரியா?", "cp_written": "கடன், {date} அன்று பதிவு செய்யப்பட்டது", "cp_yes": "ஆம், சரி",
        "cp_wrong": "தவறு என்றால் கடையிடம் பேசுங்கள்.",
        "st_page_title": "கணக்கு - {who}", "st_title": "கணக்கு: {who}", "st_date": "தேதி", "st_type": "வகை",
        "st_amount": "தொகை", "st_confirmed": "வாடிக்கையாளர் ஒப்புக்கொண்டார்", "st_balance": "இருப்பு", "st_udhari": "கடன்",
        "st_payment": "செலுத்தியது", "st_yes": "ஆம்", "st_due": "நிலுவை",
        "st_note": "ரத்து செய்த பதிவுகள் இங்கு காட்டப்படாது; தணிக்கை பதிவைப் பாருங்கள்.", "st_print": "அச்சிடு / PDF",
        "e_too_long": "பதிவு மிக நீளமாக உள்ளது. சுருக்கமாகச் சொல்லுங்கள்.",
        "e_rate": "சற்று நிறுத்திச் சொல்லுங்கள், மிக வேகமாகச் சொல்லப்பட்டது.",
        "e_no_key": "குரல் சேவை சாவி அமைக்கப்படவில்லை. பதிவைத் தட்டச்சு செய்யுங்கள்.",
        "e_offline": "இணையம் இல்லை. குரல் சேமிக்கப்பட்டது, இணையம் வந்ததும் எழுதுகிறேன்.",
        "e_voice_failed": "குரல் சேவையில் சிக்கல். மீண்டும் முயற்சிக்கவும்.",
        "e_draft_expired": "பதிவு காலாவதியானது. மீண்டும் சொல்லுங்கள்.",
        "e_entry_gone": "பதிவு கிடைக்கவில்லை அல்லது ஏற்கனவே ரத்து செய்யப்பட்டது.",
        "e_no_due": "இந்த வாடிக்கையாளருக்கு நிலுவை இல்லை.", "e_not_found": "வாடிக்கையாளர் கிடைக்கவில்லை.",
        "e_pin": "PIN தவறு.", "e_login": "கடையின் PIN ஐ உள்ளிடுங்கள்.",
    },
    "te": {
        "cp_not_found_h": "లింక్ దొరకలేదు", "cp_not_found_p": "ఈ లింక్ తప్పు లేదా పాతది అయింది.",
        "cp_cancel_h": "ఈ ఎంట్రీ రద్దు అయింది",
        "cp_cancel_p": "{who}, {amt} ఈ అప్పును దుకాణం రద్దు చేసింది. మీరు ఏమీ చేయనవసరం లేదు.",
        "cp_thanks_h": "ధన్యవాదాలు {who}", "cp_thanks_p": "మీరు {amt} అప్పును నిర్ధారించారు.",
        "cp_ask_h": "{who}, ఇది సరైనదేనా?", "cp_written": "అప్పు, {date} న రాశారు", "cp_yes": "అవును, సరే",
        "cp_wrong": "తప్పైతే దుకాణంతో మాట్లాడండి.",
        "st_page_title": "ఖాతా - {who}", "st_title": "ఖాతా: {who}", "st_date": "తేదీ", "st_type": "రకం",
        "st_amount": "మొత్తం", "st_confirmed": "కస్టమర్ ఒప్పుకున్నారు", "st_balance": "నిల్వ", "st_udhari": "అప్పు",
        "st_payment": "చెల్లింపు", "st_yes": "అవును", "st_due": "బాకీ",
        "st_note": "రద్దు చేసిన ఎంట్రీలు ఇక్కడ కనిపించవు; ఆడిట్ లాగ్ చూడండి.", "st_print": "ప్రింట్ / PDF",
        "e_too_long": "రికార్డింగ్ చాలా పొడవుగా ఉంది. చిన్నగా చెప్పండి.", "e_rate": "కొంచెం ఆగి చెప్పండి, చాలా వేగంగా చెప్పారు.",
        "e_no_key": "వాయిస్ సేవ కీ సెట్ కాలేదు. ఎంట్రీని టైప్ చేయండి.",
        "e_offline": "ఇంటర్నెట్ లేదు. వాయిస్ సేవ్ చేశాను, నెట్ వచ్చాక రాస్తాను.",
        "e_voice_failed": "వాయిస్ సేవలో సమస్య. మళ్ళీ ప్రయత్నించండి.", "e_draft_expired": "ఎంట్రీ గడువు ముగిసింది. మళ్ళీ చెప్పండి.",
        "e_entry_gone": "ఎంట్రీ దొరకలేదు లేదా ఇప్పటికే రద్దు అయింది.", "e_no_due": "ఈ కస్టమర్ బాకీ ఏమీ లేదు.",
        "e_not_found": "కస్టమర్ దొరకలేదు.", "e_pin": "PIN తప్పు.", "e_login": "దుకాణం PIN ఇవ్వండి.",
    },
    "kn": {
        "cp_not_found_h": "ಲಿಂಕ್ ಸಿಗಲಿಲ್ಲ", "cp_not_found_p": "ಈ ಲಿಂಕ್ ತಪ್ಪಾಗಿದೆ ಅಥವಾ ಹಳೆಯದಾಗಿದೆ.",
        "cp_cancel_h": "ಈ ನಮೂದು ರದ್ದಾಗಿದೆ",
        "cp_cancel_p": "{who}, {amt} ಈ ಸಾಲವನ್ನು ಅಂಗಡಿ ರದ್ದುಗೊಳಿಸಿದೆ. ನೀವು ಏನೂ ಮಾಡಬೇಕಿಲ್ಲ.",
        "cp_thanks_h": "ಧನ್ಯವಾದ {who}", "cp_thanks_p": "ನೀವು {amt} ಸಾಲವನ್ನು ದೃಢೀಕರಿಸಿದ್ದೀರಿ.",
        "cp_ask_h": "{who}, ಇದು ಸರಿಯೇ?", "cp_written": "ಸಾಲ, {date} ರಂದು ಬರೆಯಲಾಗಿದೆ", "cp_yes": "ಹೌದು, ಸರಿ",
        "cp_wrong": "ತಪ್ಪಾಗಿದ್ದರೆ ಅಂಗಡಿಯವರೊಂದಿಗೆ ಮಾತನಾಡಿ.",
        "st_page_title": "ಖಾತೆ - {who}", "st_title": "ಖಾತೆ: {who}", "st_date": "ದಿನಾಂಕ", "st_type": "ವಿಧ",
        "st_amount": "ಮೊತ್ತ", "st_confirmed": "ಗ್ರಾಹಕರು ಒಪ್ಪಿದ್ದಾರೆ", "st_balance": "ಬಾಕಿ ಮೊತ್ತ", "st_udhari": "ಸಾಲ",
        "st_payment": "ಪಾವತಿ", "st_yes": "ಹೌದು", "st_due": "ಬಾಕಿ",
        "st_note": "ರದ್ದಾದ ನಮೂದುಗಳು ಇಲ್ಲಿ ಕಾಣುವುದಿಲ್ಲ; ಆಡಿಟ್ ಲಾಗ್ ನೋಡಿ.", "st_print": "ಮುದ್ರಿಸಿ / PDF",
        "e_too_long": "ರೆಕಾರ್ಡಿಂಗ್ ತುಂಬಾ ಉದ್ದವಾಗಿದೆ. ಚಿಕ್ಕದಾಗಿ ಹೇಳಿ.", "e_rate": "ಸ್ವಲ್ಪ ನಿಲ್ಲಿಸಿ ಹೇಳಿ, ತುಂಬಾ ವೇಗವಾಗಿ ಹೇಳಲಾಯಿತು.",
        "e_no_key": "ಧ್ವನಿ ಸೇವೆಯ ಕೀ ಹೊಂದಿಸಿಲ್ಲ. ನಮೂದನ್ನು ಟೈಪ್ ಮಾಡಿ.",
        "e_offline": "ಇಂಟರ್ನೆಟ್ ಇಲ್ಲ. ಧ್ವನಿ ಉಳಿಸಲಾಗಿದೆ, ನೆಟ್ ಬಂದಾಗ ಬರೆಯುತ್ತೇನೆ.",
        "e_voice_failed": "ಧ್ವನಿ ಸೇವೆಯಲ್ಲಿ ತೊಂದರೆ. ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.", "e_draft_expired": "ನಮೂದಿನ ಅವಧಿ ಮುಗಿದಿದೆ. ಮತ್ತೆ ಹೇಳಿ.",
        "e_entry_gone": "ನಮೂದು ಸಿಗಲಿಲ್ಲ ಅಥವಾ ಈಗಾಗಲೇ ರದ್ದಾಗಿದೆ.", "e_no_due": "ಈ ಗ್ರಾಹಕರ ಬಾಕಿ ಏನೂ ಇಲ್ಲ.",
        "e_not_found": "ಗ್ರಾಹಕರು ಸಿಗಲಿಲ್ಲ.", "e_pin": "PIN ತಪ್ಪಾಗಿದೆ.", "e_login": "ಅಂಗಡಿಯ PIN ನಮೂದಿಸಿ.",
    },
    "ml": {
        "cp_not_found_h": "ലിങ്ക് കണ്ടെത്തിയില്ല", "cp_not_found_p": "ഈ ലിങ്ക് തെറ്റാണ് അല്ലെങ്കിൽ പഴയതായി.",
        "cp_cancel_h": "ഈ എൻട്രി റദ്ദാക്കി",
        "cp_cancel_p": "{who}, {amt} ഈ കടം കട റദ്ദാക്കി. നിങ്ങൾ ഒന്നും ചെയ്യേണ്ടതില്ല.",
        "cp_thanks_h": "നന്ദി {who}", "cp_thanks_p": "{amt} കടം നിങ്ങൾ സ്ഥിരീകരിച്ചു.",
        "cp_ask_h": "{who}, ഇത് ശരിയാണോ?", "cp_written": "കടം, {date} ന് എഴുതിയത്", "cp_yes": "അതെ, ശരിയാണ്",
        "cp_wrong": "തെറ്റാണെങ്കിൽ കടയുമായി സംസാരിക്കുക.",
        "st_page_title": "കണക്ക് - {who}", "st_title": "കണക്ക്: {who}", "st_date": "തീയതി", "st_type": "തരം",
        "st_amount": "തുക", "st_confirmed": "ഉപഭോക്താവ് സമ്മതിച്ചു", "st_balance": "ബാക്കി തുക", "st_udhari": "കടം",
        "st_payment": "അടച്ചത്", "st_yes": "അതെ", "st_due": "കുടിശ്ശിക",
        "st_note": "റദ്ദാക്കിയ എൻട്രികൾ ഇവിടെ കാണിക്കില്ല; ഓഡിറ്റ് ലോഗ് നോക്കുക.", "st_print": "പ്രിന്റ് / PDF",
        "e_too_long": "റെക്കോർഡിംഗ് വളരെ നീളമുള്ളതാണ്. ചുരുക്കി പറയുക.", "e_rate": "അൽപ്പം നിർത്തി പറയുക, വളരെ വേഗത്തിൽ പറഞ്ഞു.",
        "e_no_key": "വോയ്സ് സേവന കീ സജ്ജമാക്കിയിട്ടില്ല. എൻട്രി ടൈപ്പ് ചെയ്യുക.",
        "e_offline": "ഇന്റർനെറ്റ് ഇല്ല. ശബ്ദം സേവ് ചെയ്തു, നെറ്റ് വരുമ്പോൾ എഴുതാം.",
        "e_voice_failed": "വോയ്സ് സേവനത്തിൽ പ്രശ്നം. വീണ്ടും ശ്രമിക്കുക.", "e_draft_expired": "എൻട്രിയുടെ സമയം കഴിഞ്ഞു. വീണ്ടും പറയുക.",
        "e_entry_gone": "എൻട്രി കണ്ടെത്തിയില്ല അല്ലെങ്കിൽ ഇതിനകം റദ്ദാക്കി.", "e_no_due": "ഈ ഉപഭോക്താവിന് കുടിശ്ശിക ഇല്ല.",
        "e_not_found": "ഉപഭോക്താവിനെ കണ്ടെത്തിയില്ല.", "e_pin": "PIN തെറ്റാണ്.", "e_login": "കടയുടെ PIN നൽകുക.",
    },
}
for _lang, _keys in PAGES.items():
    T[_lang].update(_keys)


def html_lang(lang):
    lang = norm_lang(lang)
    return HTML_LANG.get(lang, lang)
