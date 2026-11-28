// Mitthu: the voice navigator. OFF until the owner arms it. Speech goes to Wispr Flow (through our
// server, so the key stays private), and only segments where someone is speaking are sent.
import { reactive } from 'vue'
import { api } from '../api.js'
import { speak, chime } from '../speech.js'
import { openMicTap, resampleTo16k, wavBase64 } from '../audio.js'
import { store, confirm, reject, handleText, saveForLater } from '../store.js'
import { isOfflineError } from '../offline.js'
import { createVad } from './vad.js'
import { matchWake, norm } from './wake.js'
import { matchIntent, HELP_TEXT } from './intents.js'

const IDLE_MS = 10 * 60 * 1000   // goes back to sleep after 10 quiet minutes
const AWAKE_MS = 8000            // how long it keeps listening after hearing its name
const DICTATE_MS = 12000         // window for the next entry after "Mitthu, likho"
const OFFLINE_NOTE = 'Net nahi hai, isliye Mitthu so gaya. Mic button dabakar bolein ya type karein.'

export const mitthu = reactive({ armed: false, phase: 'off', message: '' })

let router, vad, stopTap, muted = false, busy = false, awakeUntil = 0, dictateUntil = 0, idleTimer

export function initMitthu(r) { router = r }

const say = text => { muted = true; mitthu.phase = 'speaking'; speak(text, () => { muted = false; vad && vad.reset(); if (mitthu.armed) mitthu.phase = 'listening' }) }
const resetIdle = () => { clearTimeout(idleTimer); idleTimer = setTimeout(() => disarm('Mitthu so gaya, kaafi der se koi nahi bola.'), IDLE_MS) }
const onHidden = () => { if (document.hidden) disarm('Screen band hui, isliye Mitthu so gaya.') }

export async function arm() {
  if (mitthu.armed) return true
  if (!store.status.wispr_configured) {
    mitthu.message = `${store.status.assistant_name || 'Mitthu'} ko Wispr Flow key chahiye. Tab tak neeche type karke kahein.`
    return false
  }
  if (!navigator.onLine) { mitthu.message = OFFLINE_NOTE; return false }
  try {
    vad = createVad()
    stopTap = await openMicTap(onFrame)
  } catch {
    mitthu.message = 'Mic allow karein (localhost ya https par chalta hai).'
    return false
  }
  mitthu.armed = true; mitthu.phase = 'listening'; mitthu.message = ''
  document.addEventListener('visibilitychange', onHidden)
  resetIdle()
  return true
}

export function disarm(note = '') {
  clearTimeout(idleTimer)
  document.removeEventListener('visibilitychange', onHidden)
  if (stopTap) stopTap()
  stopTap = null; vad = null; awakeUntil = 0; dictateUntil = 0; muted = false
  mitthu.armed = false; mitthu.phase = 'off'; mitthu.message = note
}

async function onFrame(frame, rate) {
  if (muted || busy || !vad) return
  const seg = vad.feed(frame, rate)
  if (!seg) return
  busy = true; mitthu.phase = 'thinking'
  const wav = wavBase64(resampleTo16k(seg, rate)), spokenAt = new Date().toISOString()
  try {
    const r = await api('/api/transcribe', { audio: wav, languages: ['hi', 'en'] })
    await heard(r.text)  // the transcript is used right here and never stored
  } catch (err) {
    if (isOfflineError(err)) {
      // Only a "Mitthu, likho" dictation is kept, like a mic entry. Any other segment is discarded
      // unheard, and Mitthu switches off: it cannot hear its name without the voice service.
      if (Date.now() < dictateUntil) { dictateUntil = 0; await saveForLater({ wav, spokenAt }) }
      disarm(OFFLINE_NOTE)
    } /* any other failed segment is just dropped; Mitthu keeps listening */
  } finally { busy = false; if (mitthu.armed && !muted) mitthu.phase = 'listening' }
}

async function heard(text) {
  const now = Date.now()
  const w = matchWake(text, store.status.assistant_name)
  const dictating = now < dictateUntil
  const awake = now < awakeUntil
  if (!w.woke && !awake && !dictating) return  // not meant for Mitthu: discarded
  resetIdle()
  if (dictating) { dictateUntil = 0; return handleText(w.woke ? w.rest : text) }
  const cmd = w.woke ? w.rest : norm(text)
  if (!cmd) { chime(); awakeUntil = now + AWAKE_MS; mitthu.phase = 'awake'; return say('Haan, boliye.') }
  awakeUntil = 0
  return run(cmd)
}

// Also used by the typed command box, so Mitthu works with no key and no microphone.
export async function run(text) {
  const ctx = { customers: store.data.customers, draftPending: !!store.draftId }
  const it = matchIntent(text, ctx)
  switch (it.type) {
    case 'sleep': disarm(); return speak('Theek hai, so raha hoon.')
    case 'confirm': return confirm()
    case 'reject': return reject()
    case 'help': return say(HELP_TEXT)
    case 'back': router.back(); return say('Wapas aa gaye.')
    case 'dictate': dictateUntil = Date.now() + DICTATE_MS; mitthu.phase = 'awake'; return say('Boliye, kya likhna hai?')
    case 'nav': router.push({ name: it.name }); return say(`${it.label} khol diya.`)
    case 'customer': router.push({ name: 'customer', params: { id: it.id } }); return say(`${it.label} ka khata khol diya.`)
    case 'read_report': { const r = await api('/api/report'); return say(r.speak) }
    case 'ask': {
      const r = await api('/api/parse', { text: it.text })
      if (r.type === 'answer' || r.type === 'clarify') return say(r.text)
      if (r.draft_id) await api('/api/cancel', { draft_id: r.draft_id })  // Mitthu never starts an entry by itself
      return say("Entry likhne ke liye bolein 'likho'.")
    }
    default: return say(`Samajh nahi aaya. ${HELP_TEXT}`)
  }
}
