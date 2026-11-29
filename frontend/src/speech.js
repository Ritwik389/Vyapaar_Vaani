// Free browser voice, in the owner's language. onEnd lets Mitthu stop "hearing itself".
// The voice is chosen explicitly: Chrome otherwise reads Hindi with whatever default voice it has. When the
// device has no voice for the language, voiceMissing() tells the UI so it can say so.
import { reactive } from 'vue'
import { i18n, meta, speechLang, t } from './i18n.js'

export const voices = reactive({ list: [], ready: false })
const hasSynth = typeof window !== 'undefined' && 'speechSynthesis' in window
function loadVoices() {
  voices.list = speechSynthesis.getVoices().map(v => ({ name: v.name, lang: v.lang.replace('_', '-'), local: v.localService }))
  voices.ready = voices.list.length > 0
}
if (hasSynth) {
  loadVoices()
  speechSynthesis.addEventListener?.('voiceschanged', loadVoices)
}

// Best voice for a locale like 'hi-IN': exact locale first, then the same language; Google voices first
// (most natural in Chrome), then on-device ones.
export function pickVoice(locale, list = voices.list) {
  const want = locale.toLowerCase(), lang = want.split('-')[0]
  const exact = list.filter(v => v.lang.toLowerCase() === want)
  const same = list.filter(v => v.lang.toLowerCase().split('-')[0] === lang)
  const best = l => l.find(v => /google/i.test(v.name)) || l.find(v => v.local) || l[0]
  return best(exact) || best(same) || null
}
export const speechLocale = () => meta(speechLang()).tts
export const voiceMissing = () => voices.ready && !pickVoice(speechLocale())

export function speak(text, onEnd) {
  if (!hasSynth) { onEnd && onEnd(); return }
  speechSynthesis.cancel()
  const locale = speechLocale()
  const words = String(text).replace(/₹\s?([\d.,]+)/g, (_, n) => `${n} ${t('rupees', {}, speechLang())}`)
  const u = new SpeechSynthesisUtterance(words)
  u.lang = locale
  const chosen = pickVoice(locale)
  if (chosen) u.voice = speechSynthesis.getVoices().find(v => v.name === chosen.name) || null
  u.rate = i18n.lang === 'en' ? 1 : 0.95  // a little slower for Indian-language voices, easier to follow in a shop
  u.onend = u.onerror = () => onEnd && onEnd()
  speechSynthesis.speak(u)
}

export function chime() {  // short rising beep so the owner knows Mitthu woke up
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)()
    const o = ctx.createOscillator(), g = ctx.createGain()
    o.frequency.setValueAtTime(660, ctx.currentTime)
    o.frequency.linearRampToValueAtTime(990, ctx.currentTime + 0.12)
    g.gain.setValueAtTime(0.15, ctx.currentTime)
    g.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.18)
    o.connect(g); g.connect(ctx.destination); o.start(); o.stop(ctx.currentTime + 0.2)
    setTimeout(() => ctx.close(), 400)
  } catch { /* sound is a nicety, never required */ }
}
