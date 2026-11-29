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
