import { toRoman } from './indic.js'

// Wake-name matching on the transcript Wispr Flow returns. The name must be at the start (first 3 words)
// or the very end of what was said, which keeps ordinary shop talk from waking the assistant.
const DEVANAGARI = { 'मिट्ठू': 'mitthu', 'मिठ्ठू': 'mitthu', 'मिट्टू': 'mitthu', 'मिथु': 'mitthu', 'मिट्ठु': 'mitthu' }

export const norm = s => String(s ?? '').toLowerCase()
  .replace(/[.,!?;:।"'()\-]/g, ' ').replace(/\s+/g, ' ').trim()

export function lev(a, b) {
  const d = Array.from({ length: a.length + 1 }, (_, i) => [i, ...Array(b.length).fill(0)])
  for (let j = 1; j <= b.length; j++) d[0][j] = j
  for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++)
    d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1))
  return d[a.length][b.length]
}

const similar = (a, b) => 1 - lev(a, b) / Math.max(a.length, b.length)

export function matchWake(text, name = 'Mitthu', threshold = 0.8) {
  const want = norm(name).replace(/\s+/g, '')
  // Known Devanagari spellings first, then any Indic script romanised: 'மிட்டு' -> 'mittu'
  const tokens = norm(text).split(' ').filter(Boolean).map(t => DEVANAGARI[t] || norm(toRoman(t)))
  if (!tokens.length) return { woke: false, rest: '' }
  const slots = new Set([0, 1, 2, tokens.length - 1].filter(i => i >= 0 && i < tokens.length))
  for (const i of slots) {
    if (similar(tokens[i], want) >= threshold) {
      const rest = tokens.filter((_, k) => k !== i).join(' ')
      return { woke: true, rest }
    }
  }
  return { woke: false, rest: norm(text) }
}
