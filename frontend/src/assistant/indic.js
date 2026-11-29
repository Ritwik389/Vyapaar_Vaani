// Indic scripts to Roman letters, for matching Mitthu's wake name and commands in any language.
// A port of app/indic.py (to_roman): the main Indic scripts share one Unicode layout, so each is shifted
// to Devanagari and then romanised. Plain JavaScript, no Vue.
const SPECIAL = {
  'ൺ': 'ण्', 'ൻ': 'न्', 'ർ': 'र्', 'ൽ': 'ल्', 'ൾ': 'ळ्', 'ൿ': 'क्',
  'ੰ': 'ं', 'ੱ': '', 'ੲ': '', 'ੳ': '', 'ੵ': '',
  'ৎ': 'त्', 'ৰ': 'र', 'ৱ': 'व',
  'ௗ': '', 'ൗ': '', 'ౕ': '', 'ౖ': '', 'ೕ': '', 'ೖ': ''
}
export function toDevanagariScript(text) {
  let out = ''
  for (const ch of String(text)) {
    const cp = ch.codePointAt(0)
    if (ch in SPECIAL) out += SPECIAL[ch]
    else if (cp >= 0x0980 && cp <= 0x0D7F) {
      const off = cp & 0x7F
      out += off >= 0x66 && off <= 0x6F ? String(off - 0x66) : String.fromCodePoint(0x0900 + off)
    } else out += ch
  }
  return out
}

const VOWELS = { 'अ': 'a', 'आ': 'aa', 'इ': 'i', 'ई': 'ii', 'उ': 'u', 'ऊ': 'uu', 'ऋ': 'ri', 'ए': 'e', 'ऐ': 'ai', 'ओ': 'o', 'औ': 'au', 'ऑ': 'o', 'ऎ': 'e', 'ऒ': 'o' }
const MATRAS = { 'ा': 'aa', 'ि': 'i', 'ी': 'ii', 'ु': 'u', 'ू': 'uu', 'ृ': 'ri', 'े': 'e', 'ै': 'ai', 'ो': 'o', 'ौ': 'au', 'ॉ': 'o', 'ॆ': 'e', 'ॊ': 'o' }
const CONS = { 'क': 'k', 'ख': 'kh', 'ग': 'g', 'घ': 'gh', 'ङ': 'n', 'च': 'ch', 'छ': 'chh', 'ज': 'j', 'झ': 'jh', 'ञ': 'n', 'ट': 't', 'ठ': 'th', 'ड': 'd', 'ढ': 'dh', 'ण': 'n', 'त': 't', 'थ': 'th', 'द': 'd', 'ध': 'dh', 'न': 'n', 'ऩ': 'n', 'प': 'p', 'फ': 'ph', 'ब': 'b', 'भ': 'bh', 'म': 'm', 'य': 'y', 'र': 'r', 'ऱ': 'r', 'ल': 'l', 'ळ': 'l', 'ऴ': 'l', 'व': 'v', 'श': 'sh', 'ष': 'sh', 'स': 's', 'ह': 'h', 'क़': 'q', 'ख़': 'kh', 'ग़': 'g', 'ज़': 'z', 'ड़': 'r', 'ढ़': 'rh', 'फ़': 'f', 'य़': 'y' }
const NUKTA = { 'ज': 'z', 'फ': 'f', 'ड': 'r', 'ढ': 'rh', 'क': 'q', 'ख': 'kh', 'ग': 'g', 'य': 'y', 'स': 'sh', 'ल': 'l' }
const MARKS = { 'ं': 'n', 'ँ': 'n', 'ः': 'h' }

export function devaToRoman(word) {
  const w = [...word]
  let out = '', i = 0
  while (i < w.length) {
    const ch = w[i]
    if (ch in CONS) {
      let base = CONS[ch]
      if (w[i + 1] === '़') { base = NUKTA[ch] || base; i++ }
      const nxt = w[i + 1] || ''
      if (nxt in MATRAS) { out += base + MATRAS[nxt]; i += 2; continue }
      if (nxt === '्') { out += base; i += 2; continue }
      out += base + (nxt ? 'a' : '')
    } else if (ch in VOWELS) out += VOWELS[ch]
    else if (ch in MARKS) out += MARKS[ch]
    i++
  }
  return out
}

const WORD = /[ऀ-ॣ॰-ॿ]+/g
export const toRoman = text => toDevanagariScript(String(text ?? '').replace(/[‌‍]/g, '')).replace(WORD, devaToRoman)

// Spelling-tolerant key for comparing words: 'dikhaao' ~ 'dikhao', 'stok' ~ 'stock', 'vapas' ~ 'wapas'.
export function phonetic(s) {
  let t = String(s).toLowerCase().replace(/[^a-z0-9 ]/g, '')
  for (const [a, b] of [['aa', 'a'], ['ee', 'i'], ['ii', 'i'], ['oo', 'u'], ['uu', 'u'], ['ck', 'k'], ['ph', 'f'], ['w', 'v']]) t = t.split(a).join(b)
  return t.replace(/(.)\1+/g, '$1')
}
