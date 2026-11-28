// Mitthu's command understanding: small, rule-based, Hinglish + English. It only navigates and reads.
// It never saves anything: business entries still go through the read-back and "haan".
import { norm, lev } from './wake.js'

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
const hasAny = (t, list) => list.some(w => (w.includes(' ') ? t.includes(w) : words(t).includes(w)))

export function findCustomer(t, customers = []) {
  const toks = words(t)
  let best = null
  for (const c of customers) {
    const names = [c.name, ...String(c.aliases || '').split(',')].map(norm).filter(Boolean)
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
  const t = norm(text)
  const n = words(t).length
  if (!t) return { type: 'unknown' }
  if (hasAny(t, SLEEP)) return { type: 'sleep' }
  if (ctx.draftPending && n <= 3) {
    if (hasAny(t, NO)) return { type: 'reject' }
    if (hasAny(t, YES)) return { type: 'confirm' }
  }
  if (hasAny(t, HELP)) return { type: 'help' }
  if (hasAny(t, ['wapas', 'piche', 'back'])) return { type: 'back' }
  const navVerb = hasAny(t, NAV_VERBS)
  const asking = hasAny(t, QUESTION) && !navVerb
  if (!asking && hasAny(t, DICTATE) && !navVerb) return { type: 'dictate' }
  if ((t.includes('hisaab') || t.includes('summary')) && hasAny(t, ['sunao', 'suna', 'bolo', 'batao', 'sunaiye'])) return { type: 'read_report' }
  if (asking) return { type: 'ask', text: t }
  const cust = findCustomer(t, ctx.customers)
  if (cust && (navVerb || hasAny(t, ['khata', 'khaata', 'profile']))) return { type: 'customer', id: cust.id, label: cust.name }
  for (const d of DESTINATIONS) {
    if (hasAny(t, d.words) && (navVerb || n <= 2)) return { type: 'nav', name: d.name, label: d.label }
  }
  return { type: 'unknown' }
}
