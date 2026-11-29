// Language of the app: on-screen text, speech recognition, Wispr Flow language hints and the voice that
// reads replies. The choice is remembered on this device. Hinglish is shown in Roman letters but spoken
// with the Hindi text, because a Hindi voice reading Roman letters sounds wrong.
import { reactive } from 'vue'
import hinglish from './locales/hinglish.js'
import hi from './locales/hi.js'
import en from './locales/en.js'
import mr from './locales/mr.js'
import gu from './locales/gu.js'
import bn from './locales/bn.js'
import pa from './locales/pa.js'
import ta from './locales/ta.js'
import te from './locales/te.js'
import kn from './locales/kn.js'
import ml from './locales/ml.js'

const MESSAGES = { hinglish, hi, en, mr, gu, bn, pa, ta, te, kn, ml }

// stt: speech recognition locale. tts: voice locale. wispr: ISO 639-1 hints for Wispr Flow. intl: dates.
export const LANGUAGES = [
  { code: 'hinglish', label: 'Hinglish', english: 'Hindi + English (Roman)', stt: 'hi-IN', tts: 'hi-IN', speakAs: 'hi', wispr: ['hi', 'en'], intl: 'en-IN' },
  { code: 'hi', label: 'हिन्दी', english: 'Hindi', stt: 'hi-IN', tts: 'hi-IN', wispr: ['hi', 'en'], intl: 'hi-IN' },
  { code: 'en', label: 'English', english: 'English', stt: 'en-IN', tts: 'en-IN', wispr: ['en', 'hi'], intl: 'en-IN' },
  { code: 'mr', label: 'मराठी', english: 'Marathi', stt: 'mr-IN', tts: 'mr-IN', wispr: ['mr', 'hi', 'en'], intl: 'mr-IN', beta: true },
  { code: 'gu', label: 'ગુજરાતી', english: 'Gujarati', stt: 'gu-IN', tts: 'gu-IN', wispr: ['gu', 'hi', 'en'], intl: 'gu-IN', beta: true },
  { code: 'bn', label: 'বাংলা', english: 'Bengali', stt: 'bn-IN', tts: 'bn-IN', wispr: ['bn', 'en'], intl: 'bn-IN', beta: true },
  { code: 'pa', label: 'ਪੰਜਾਬੀ', english: 'Punjabi', stt: 'pa-IN', tts: 'pa-IN', wispr: ['pa', 'hi', 'en'], intl: 'pa-IN', beta: true },
  { code: 'ta', label: 'தமிழ்', english: 'Tamil', stt: 'ta-IN', tts: 'ta-IN', wispr: ['ta', 'en'], intl: 'ta-IN', beta: true },
  { code: 'te', label: 'తెలుగు', english: 'Telugu', stt: 'te-IN', tts: 'te-IN', wispr: ['te', 'en'], intl: 'te-IN', beta: true },
  { code: 'kn', label: 'ಕನ್ನಡ', english: 'Kannada', stt: 'kn-IN', tts: 'kn-IN', wispr: ['kn', 'en'], intl: 'kn-IN', beta: true },
  { code: 'ml', label: 'മലയാളം', english: 'Malayalam', stt: 'ml-IN', tts: 'ml-IN', wispr: ['ml', 'en'], intl: 'ml-IN', beta: true }
]

const KEY = 'vv_lang'
const saved = (() => { try { return localStorage.getItem(KEY) } catch { return null } })()
const known = code => LANGUAGES.some(l => l.code === code)

export const i18n = reactive({ lang: known(saved) ? saved : 'hinglish', chosen: known(saved) })

export const meta = (code = i18n.lang) => LANGUAGES.find(l => l.code === code) || LANGUAGES[0]
export const speechLang = (code = i18n.lang) => meta(code).speakAs || code

export function setLang(code) {
  if (!known(code)) return
  i18n.lang = code
  i18n.chosen = true
  try { localStorage.setItem(KEY, code) } catch { /* the choice is a per-device convenience */ }
  if (typeof document !== 'undefined') document.documentElement.lang = meta(code).stt.split('-')[0]
}

function lookup(lang, key) {
  return MESSAGES[lang]?.[key] ?? MESSAGES.en[key] ?? MESSAGES.hinglish[key] ?? key
}
const fill = (s, params) => s.replace(/\{(\w+)\}/g, (m, k) => (k in params ? params[k] : m))

// Text to show. Arrays (example chips, Mitthu commands) come back as arrays with {params} filled in.
export function t(key, params = {}, lang = i18n.lang) {
  const s = lookup(lang, key)
  if (Array.isArray(s)) return s.map(x => fill(x, params))
  return typeof s === 'string' ? fill(s, params) : s
}
// Text to speak: the same message in the voice's language (Hinglish speaks the Hindi text).
export const ts = (key, params = {}) => t(key, params, speechLang())
// A sentence split around {who}, so a name can be shown in bold without HTML in translations.
export function tAround(key, params = {}, lang = i18n.lang) {
  const [before, after = ''] = t(key, params, lang).split('{who}')
  return { before, after }
}
export const unitName = (u, lang = i18n.lang) => lookup(lang, 'units')?.[u] ?? u
