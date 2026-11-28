import { reactive } from 'vue'
import { api } from './api.js'
import { speak } from './speech.js'
import { createQueue, createReplayer, idbBackend, memoryBackend, isOfflineError, spokenLabel } from './offline.js'

export const EXAMPLES = ['Sharma ji ka 500 udhari', 'do Maggi becha', '50 Parle-G aaye', 'Ramesh ne 100 rupaye diye',
  'Ramesh ka kitna baaki hai?', 'kya khatam ho raha hai?', 'kya mangwana hai?']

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

export async function refresh() { store.data = await api('/api/state'); store.version++ }
export async function loadStatus() { store.status = await api('/api/status') }

// ---- Offline queue (offline.js): record now, transcribe with Wispr Flow when the net is back ----
const queue = createQueue(typeof indexedDB === 'undefined' ? memoryBackend() : idbBackend())
const replayer = createReplayer({
  queue,
  transcribe: wav => api('/api/transcribe', { audio: wav, languages: ['hi', 'en'] }).then(r => r.text || ''),
  show: item => {
    store.queueItem = { id: item.id, spokenAt: item.spokenAt, audio: item.wav || null, done: false }
    return handleText(item.text, item)
  },
  isBusy: () => store.confirming || store.hold || !!(store.queueItem && !store.queueItem.done)
})
const countQueued = async () => { store.queued = await queue.count().catch(() => store.queued) }
const replaySoon = () => setTimeout(() => replayer.next(), 1500)  // let "Likh liya" be heard first

export async function saveForLater(item) {  // item: { wav } or { text }, plus spokenAt
  try { await queue.add(item) } catch { return show('Phone mein jagah nahi mili. Net aane par dobara bolein.') }
  await countQueued()
  show(`Internet nahi hai. Save kar liya (${store.queued} baaki), net aane par likhunga.`)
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
  const label = queued ? `${spokenLabel(queued.spokenAt)}: ` : ''
  try {
    const r = await api('/api/parse', queued ? { text, spoken_at: queued.spokenAt } : { text })
    store.draftId = r.draft_id || null
    store.warning = r.warning || null
    if (queued && r.type !== 'draft') await finishQueued(true)  // an answer or a question: nothing to save
    show(label + (r.type === 'draft' ? r.readback : r.text), r.type === 'draft', label + (r.speak || r.readback || r.text))
  } catch (err) {
    if (!isOfflineError(err)) return show(err.message)
    if (queued) { store.queueItem = null; return }  // our server is unreachable too: it stays saved
    await saveForLater({ text, spokenAt: new Date().toISOString() })
  }
}

export async function confirm() {
  if (!store.draftId) return
  try {
    const r = await api('/api/commit', { draft_id: store.draftId })
    store.draftId = null; store.warning = null
    show('Likh liya.')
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
  show(wasSaved ? 'Theek hai, yeh entry chhod di.' : 'Theek hai, dobara bolein.')
  replaySoon()
}

export async function voidEntry(id) {
  await api(`/api/void/${id}?reason=owner%20cancelled`, {})
  await refresh()
}
