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
import { matchIntent } from './intents.js'
import { i18n, meta, speechLang, t, ts } from '../i18n.js'

const IDLE_MS = 10 * 60 * 1000   // goes back to sleep after 10 quiet minutes
const AWAKE_MS = 8000            // how long it keeps listening after hearing its name
const DICTATE_MS = 12000         // window for the next entry after "Mitthu, likho"
const name = () => store.status.assistant_name || 'Mitthu'
const offlineNote = () => t('mt_offline', { name: name() })

export const mitthu = reactive({ armed: false, phase: 'off', message: '' })

let router, vad, stopTap, muted = false, busy = false, awakeUntil = 0, dictateUntil = 0, idleTimer

export function initMitthu(r) { router = r }

const say = text => { muted = true; mitthu.phase = 'speaking'; speak(text, () => { muted = false; vad && vad.reset(); if (mitthu.armed) mitthu.phase = 'listening' }) }
const resetIdle = () => { clearTimeout(idleTimer); idleTimer = setTimeout(() => disarm(t('mt_idle_sleep', { name: name() })), IDLE_MS) }
const onHidden = () => { if (document.hidden) disarm(t('mt_hidden_sleep', { name: name() })) }

export async function arm() {
  if (mitthu.armed) return true
  if (!store.status.wispr_configured) {
    mitthu.message = t('mt_need_key', { name: name() })
    return false
  }
  if (!navigator.onLine) { mitthu.message = offlineNote(); return false }
  try {
    vad = createVad()
    stopTap = await openMicTap(onFrame)
  } catch {
    mitthu.message = t('mt_mic')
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
    const r = await api('/api/transcribe', { audio: wav, languages: meta().wispr, lang: i18n.lang })
    await heard(r.text)  // the transcript is used right here and never stored
  } catch (err) {
    if (isOfflineError(err)) {
      // Only a "Mitthu, likho" dictation is kept, like a mic entry. Any other segment is discarded
      // unheard, and Mitthu switches off: it cannot hear its name without the voice service.
      if (Date.now() < dictateUntil) { dictateUntil = 0; await saveForLater({ wav, spokenAt }) }
      disarm(offlineNote())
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
  if (!cmd) { chime(); awakeUntil = now + AWAKE_MS; mitthu.phase = 'awake'; return say(ts('mt_hi')) }
  awakeUntil = 0
  return run(cmd)
}

function spokenName(id, label) {
  if (!['hi', 'mr'].includes(speechLang())) return label
  const c = store.data.customers.find(x => x.id === id)
  const deva = String(c?.aliases || '').split(',').map(a => a.trim()).find(a => /[\u0900-\u097F]/.test(a))
  return deva || label
}

// Also used by the typed command box, so Mitthu works with no key and no microphone.
export async function run(text) {
  const ctx = { customers: store.data.customers, draftPending: !!store.draftId, lang: i18n.lang }
  let it = matchIntent(text, ctx)
  // The word rules come first (instant, offline). Only what they miss goes to the server's AI, which can
  // navigate, read or pass a question on, but never confirm or cancel an entry.
  if (it.type === 'unknown' && navigator.onLine && store.status.nlu && (store.status.nlu.cloud || store.status.nlu.edge)) {
    try { it = await api('/api/command', { text: String(text).trim(), lang: i18n.lang }) } catch { /* keep unknown */ }
    if (it.type === 'confirm' || it.type === 'reject') it = { type: 'unknown' }
  }
  return dispatch(it)
}

async function dispatch(it) {
  switch (it.type) {
    case 'sleep': disarm(); return speak(ts('mt_sleeping'))
    case 'confirm': return confirm()
    case 'reject': return reject()
    case 'help': return say(ts('help_text'))
    case 'back': router.back(); return say(ts('mt_back'))
    case 'dictate': dictateUntil = Date.now() + DICTATE_MS; mitthu.phase = 'awake'; return say(ts('mt_dictate'))
    case 'nav': router.push({ name: it.name }); return say(ts('mt_opened', { label: t(`tab_${it.name}`, {}, speechLang()) }))
    case 'customer': router.push({ name: 'customer', params: { id: it.id } }); return say(ts('mt_cust_opened', { label: spokenName(it.id, it.label) }))
    case 'read_report': { const r = await api(`/api/report?lang=${i18n.lang}`); return say(r.say || r.speak) }
    case 'ask': {
      const r = await api('/api/parse', { text: it.text, lang: i18n.lang })
      if (r.type === 'answer' || r.type === 'clarify') return say(r.say || r.text)
      if (r.draft_id) await api('/api/cancel', { draft_id: r.draft_id })  // Mitthu never starts an entry by itself
      return say(ts('mt_use_likho'))
    }
    default: return say(`${ts('mt_unknown')} ${ts('help_text')}`)
  }
}
