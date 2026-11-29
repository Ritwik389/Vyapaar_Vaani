// Mitthu's command understanding: small, rule-based. It only navigates and reads.
// It never saves anything: business entries still go through the read-back and "haan".
// Hinglish and English words always work; the chosen language adds its own words (ctx.lang). Text in any
// Indic script is romanised first (indic.js) and words are compared on a spelling-tolerant key.
import { norm, lev } from './wake.js'
import { toRoman, phonetic } from './indic.js'

// Command words of the other languages, in their own scripts (beta: needs a native speaker's review).
const LANG_WORDS = {
  hi: { nav: 'खोलो दिखाओ', stock: 'स्टॉक सामान माल', report: 'रिपोर्ट', audit: 'ऑडिट', khata: 'खाता', summary: 'हिसाब', tell: 'सुनाओ बताओ', sleep: 'सो जाओ', help: 'मदद', dictate: 'लिखो', yes: 'हाँ हां सही', no: 'नहीं नही', back: 'वापस', q: 'कितना कितने क्या कौन' },
  mr: { nav: 'उघडा उघड दाखवा', stock: 'माल साठा स्टॉक', report: 'अहवाल रिपोर्ट', audit: 'ऑडिट', khata: 'खाते खाता', summary: 'हिशोब', tell: 'सांगा ऐकवा', sleep: 'झोप', help: 'मदत', dictate: 'लिहा', yes: 'हो बरोबर', no: 'नाही', back: 'मागे', q: 'किती काय कोण' },
  gu: { nav: 'ખોલો બતાવો', stock: 'માલ સ્ટોક', report: 'રિપોર્ટ', audit: 'ઓડિટ', khata: 'ખાતું ખાતા', summary: 'હિસાબ', tell: 'સંભળાવો કહો', sleep: 'સૂઈ', help: 'મદદ', dictate: 'લખો', yes: 'હા બરાબર', no: 'ના', back: 'પાછા', q: 'કેટલા કેટલું શું કોણ' },
  bn: { nav: 'খোলো খুলুন দেখাও', stock: 'মাল স্টক', report: 'রিপোর্ট', audit: 'অডিট', khata: 'খাতা', summary: 'হিসাব', tell: 'শোনাও বলো', sleep: 'ঘুমাও', help: 'সাহায্য', dictate: 'লেখো', yes: 'হ্যাঁ ঠিক', no: 'না', back: 'পিছনে', q: 'কত কী কে' },
  pa: { nav: 'ਖੋਲ੍ਹੋ ਖੋਲੋ ਦਿਖਾਓ', stock: 'ਮਾਲ ਸਟਾਕ', report: 'ਰਿਪੋਰਟ', audit: 'ਆਡਿਟ', khata: 'ਖਾਤਾ', summary: 'ਹਿਸਾਬ', tell: 'ਸੁਣਾਓ ਦੱਸੋ', sleep: 'ਸੌਂ', help: 'ਮਦਦ', dictate: 'ਲਿਖੋ', yes: 'ਹਾਂ ਠੀਕ', no: 'ਨਹੀਂ', back: 'ਪਿੱਛੇ', q: 'ਕਿੰਨਾ ਕਿੰਨੇ ਕੀ ਕੌਣ' },
  ta: { nav: 'திற திறங்க காட்டு காட்டுங்க', stock: 'சரக்கு ஸ்டாக்', report: 'அறிக்கை ரிப்போர்ட்', audit: 'தணிக்கை ஆடிட்', khata: 'கணக்கு', summary: 'கணக்கு', tell: 'சொல்லு சொல்லுங்க', sleep: 'தூங்கு', help: 'உதவி', dictate: 'எழுது', yes: 'ஆமா ஆம் சரி', no: 'இல்லை வேண்டாம்', back: 'பின்னால்', q: 'எவ்வளவு என்ன யார் எத்தனை' },
  te: { nav: 'తెరువు తెరవండి చూపించు', stock: 'సరుకు స్టాక్', report: 'నివేదిక రిపోర్ట్', audit: 'ఆడిట్', khata: 'ఖాతా', summary: 'లెక్క', tell: 'చెప్పు చెప్పండి', sleep: 'నిద్రపో', help: 'సహాయం', dictate: 'రాయి', yes: 'అవును సరే', no: 'కాదు వద్దు', back: 'వెనక్కి', q: 'ఎంత ఏమి ఎవరు ఎన్ని' },
  kn: { nav: 'ತೆರೆ ತೋರಿಸು ತೆಗೆ', stock: 'ಸರಕು ಸ್ಟಾಕ್', report: 'ವರದಿ ರಿಪೋರ್ಟ್', audit: 'ಆಡಿಟ್', khata: 'ಖಾತೆ', summary: 'ಲೆಕ್ಕ', tell: 'ಹೇಳು ಹೇಳಿ', sleep: 'ಮಲಗು', help: 'ಸಹಾಯ', dictate: 'ಬರೆ', yes: 'ಹೌದು ಸರಿ', no: 'ಇಲ್ಲ ಬೇಡ', back: 'ಹಿಂದೆ', q: 'ಎಷ್ಟು ಏನು ಯಾರು' },
  ml: { nav: 'തുറക്കൂ തുറക്ക് കാണിക്കൂ', stock: 'സ്റ്റോക്ക് സാധനം', report: 'റിപ്പോർട്ട്', audit: 'ഓഡിറ്റ്', khata: 'കണക്ക്', summary: 'കണക്ക്', tell: 'പറയൂ പറ', sleep: 'ഉറങ്ങൂ', help: 'സഹായം', dictate: 'എഴുതൂ', yes: 'അതെ ശരി', no: 'ഇല്ല വേണ്ട', back: 'പിന്നോട്ട്', q: 'എത്ര എന്ത് ആര്' }
}
// Hinglish speech often comes back from a Hindi recogniser in Devanagari, so it also takes the Hindi words.
const extra = (lang, key) => (LANG_WORDS[lang === 'hinglish' || !lang ? 'hi' : lang]?.[key] || '').split(' ').filter(Boolean).map(w => phonetic(toRoman(w)))

const QUESTION = ['kitna', 'kitne', 'kitni', 'kab', 'kya', 'kaun', 'kaunsa', 'kisne', 'mangwana', 'mangwao', 'who', 'what', 'when', 'how']
const NAV_VERBS = ['kholo', 'khol', 'dikhao', 'dikha', 'dekho', 'dekh', 'jao', 'chalo', 'open', 'show', 'go']
const DESTINATIONS = [
  { name: 'stock', label: 'Stock', words: ['stock', 'saaman', 'samaan', 'maal', 'godown'] },
  { name: 'audit', label: 'Audit', words: ['audit', 'history', 'badlav', 'log'] },
  { name: 'report', label: 'Report', words: ['report', 'rapat'] },
  { name: 'khata', label: 'Khata', words: ['khata', 'khaata', 'udhari', 'baaki', 'home', 'ghar'] }
]
const SLEEP = ['so jao', 'so ja', 'band karo', 'bas karo', 'chup', 'go to sleep', 'stop listening']
const HELP = ['help', 'madad', 'kya kar sakte', 'kya kya']
const DICTATE = ['likho', 'likhna', 'likh do', 'note karo', 'entry']
const YES = ['haan', 'han', 'sahi', 'ok', 'okay', 'theek', 'yes']
const NO = ['nahi', 'nahin', 'na', 'galat', 'no', 'cancel']

export const HELP_TEXT = 'Aap bol sakte hain: stock kholo, report kholo, Ramesh ka khata kholo, hisaab sunao, ya likho.'

const words = t => t.split(' ').filter(Boolean)
// Words are compared on their phonetic keys, so 'dikhaao' (from दिखाओ) matches 'dikhao'.
const hasAny = (t, list) => {
  const key = phonetic(t), toks = words(key)
  return list.some(w => { const k = phonetic(w); return k.includes(' ') ? ` ${key} `.includes(` ${k} `) : toks.includes(k) })
}

export function findCustomer(t, customers = []) {
  const toks = words(t)
  let best = null
  for (const c of customers) {
    const names = [c.name, ...String(c.aliases || '').split(',')].map(n => norm(toRoman(n))).filter(Boolean)
    for (const n of names) {
      const parts = words(n).filter(p => p !== 'ji')
      for (const p of parts) for (const tok of toks) {
        const score = 1 - lev(p, tok) / Math.max(p.length, tok.length)
        if (p.length >= 3 && score >= 0.8 && (!best || score > best.score)) best = { id: c.id, name: c.name, score }
      }
    }
  }
  return best
}

export function matchIntent(text, ctx = {}) {
  const t = norm(toRoman(text))
  const n = words(t).length
  const L = key => extra(ctx.lang, key)
  if (!t) return { type: 'unknown' }
  if (hasAny(t, [...SLEEP, ...L('sleep')])) return { type: 'sleep' }
  if (ctx.draftPending && n <= 3) {
    if (hasAny(t, [...NO, ...L('no')])) return { type: 'reject' }
    if (hasAny(t, [...YES, ...L('yes')])) return { type: 'confirm' }
  }
  if (hasAny(t, [...HELP, ...L('help')])) return { type: 'help' }
  if (hasAny(t, ['wapas', 'piche', 'back', ...L('back')])) return { type: 'back' }
  const navVerb = hasAny(t, [...NAV_VERBS, ...L('nav')])
  const asking = hasAny(t, [...QUESTION, ...L('q')]) && !navVerb
  if (!asking && hasAny(t, [...DICTATE, ...L('dictate')]) && !navVerb) return { type: 'dictate' }
  if (hasAny(t, ['hisaab', 'summary', ...L('summary')]) && hasAny(t, ['sunao', 'suna', 'bolo', 'batao', 'sunaiye', 'tell', 'read', ...L('tell')])) return { type: 'read_report' }
  if (asking) return { type: 'ask', text: String(text).trim() }  // the original words go to the server
  const cust = findCustomer(t, ctx.customers)
  if (cust && (navVerb || hasAny(t, ['khata', 'khaata', 'profile', 'account', ...L('khata')]))) return { type: 'customer', id: cust.id, label: cust.name }
  for (const d of DESTINATIONS) {
    if (hasAny(t, [...d.words, ...L(d.name)]) && (navVerb || n <= 2)) return { type: 'nav', name: d.name, label: d.label }
  }
  return { type: 'unknown' }
}
