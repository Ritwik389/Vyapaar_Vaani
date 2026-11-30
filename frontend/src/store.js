import { reactive } from 'vue'
import { api } from './api.js'
import { speak } from './speech.js'
import { i18n, meta, speechLang, t, ts } from './i18n.js'
import { createQueue, createReplayer, idbBackend, memoryBackend, isOfflineError, spokenLabel } from './offline.js'

export const store = reactive({
  status: {}, data: { customers: [], dues: [], items: [], recent: [], low: [], expiring: [] },
  reply: '', confirming: false, draftId: null, warning: null, after: null, said: '', version: 0,
  queued: 0,        // saved entries waiting for the internet or for the owner
  queueItem: null,  // the saved entry on screen: { id, spokenAt, audio, done }
  hold: false       // a replayed udhari is showing its WhatsApp button: wait for "Aage badho"
})

export function show(text, confirming = false, spoken = text) {
  store.reply = text; store.confirming = confirming; store.after = null
  speak(spoken)
}
// A message from the app itself, shown in the owner's language and spoken in the voice's language.
const tell = (key, params = {}) => show(t(key, params), false, ts(key, params))

export async function refresh() { store.data = await api('/api/state'); store.version++ }
export async function loadStatus() { store.status = await api('/api/status') }

// ---- Offline queue (offline.js): record now, transcribe with Wispr Flow when the net is back ----
const queue = createQueue(typeof indexedDB === 'undefined' ? memoryBackend() : idbBackend())
const replayer = createReplayer({
  queue,
  transcribe: wav => api('/api/transcribe', { audio: wav, languages: meta().wispr, lang: i18n.lang }).then(r => r.text || ''),
  show: item => {
    store.queueItem = { id: item.id, spokenAt: item.spokenAt, audio: item.wav || null, done: false }
    return handleText(item.text, item)
  },
  isBusy: () => store.confirming || store.hold || !!(store.queueItem && !store.queueItem.done)
})
const countQueued = async () => { store.queued = await queue.count().catch(() => store.queued) }
const replaySoon = () => setTimeout(() => replayer.next(), 1500)  // let "Likh liya" be heard first

export async function saveForLater(item) {  // item: { wav } or { text }, plus spokenAt
  try { await queue.add(item) } catch { return tell('st_no_space') }
  await countQueued()
  tell('st_queued', { n: store.queued })
}

async function finishQueued(keepOnScreen = false) {  // the saved entry on screen has been dealt with
  const it = store.queueItem
  if (it && !it.done) { await queue.remove(it.id); it.done = true }
  if (!keepOnScreen) store.queueItem = null
  await countQueued()
}

export async function nextSaved() {  // the "Aage badho" button
  store.hold = false
  await finishQueued()
  replayer.next()
}

export async function startQueue() {
  await countQueued()
  replayer.next()
  window.addEventListener('online', () => replayer.next())
  setInterval(() => navigator.onLine && replayer.next(), 30000)  // 'online' events are not reliable
}

// queued: an item from the offline queue being replayed, or null for something just said or typed.
export async function handleText(text, queued = null) {
  text = String(text || '').trim()
  if (!text) return
  if (!queued) { store.queueItem = null; store.hold = false }  // a fresh entry comes first; saved ones wait
  store.said = text
  // A replayed entry starts with when it was said, in the owner's language (and in the voice's).
  const when = lang => `${spokenLabel(queued.spokenAt, new Date(), { parts: t('sl_parts', {}, lang), tpl: t('sl_tpl', {}, lang) })}: `
  const label = queued ? when(i18n.lang) : '', sayLabel = queued ? when(speechLang()) : ''
  try {
    const body = { text, lang: i18n.lang, ...(queued ? { spoken_at: queued.spokenAt } : {}) }
    const r = await api('/api/parse', body)
    store.draftId = r.draft_id || null
    store.warning = r.warning || null
    if (queued && r.type !== 'draft') await finishQueued(true)  // an answer or a question: nothing to save
    show(label + (r.type === 'draft' ? r.readback : r.text), r.type === 'draft', sayLabel + (r.say || r.speak || r.readback || r.text))
  } catch (err) {
    if (!isOfflineError(err)) return show(err.message)
    if (queued) { store.queueItem = null; return }  // our server is unreachable too: it stays saved
    await saveForLater({ text, spokenAt: new Date().toISOString() })
  }
}

export async function confirm() {
  if (!store.draftId) return
  try {
    const r = await api('/api/commit', { draft_id: store.draftId, lang: i18n.lang })
    store.draftId = null; store.warning = null
    tell('st_saved')
    store.after = r.wa_link ? { wa: r.wa_link, url: r.confirm_url } : null
    store.said = ''
    await finishQueued()
    if (r.wa_link && store.queued) store.hold = true  // send the WhatsApp first, then "Aage badho"
    else replaySoon()
    await refresh()
  } catch (err) { store.queueItem = null; show(err.message) }  // a saved entry stays queued
}

export async function reject() {
  const wasSaved = !!store.queueItem
  if (store.draftId) await api('/api/cancel', { draft_id: store.draftId })
  store.draftId = null; store.warning = null
  await finishQueued()  // "nahi" to a saved entry drops it; the owner can say it again
  tell(wasSaved ? 'st_dropped' : 'st_rejected')
  replaySoon()
}

export async function voidEntry(id) {
  await api(`/api/void/${id}?reason=owner%20cancelled&lang=${i18n.lang}`, {})
  await refresh()
}
