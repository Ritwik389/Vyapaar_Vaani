// Offline queue: record now, transcribe with Wispr Flow later. Plain JavaScript, no Vue.
// Each item: { id, spokenAt (ISO time), wav (base64 16 kHz WAV, voice only), text (typed, or the
// transcript once Wispr Flow has returned it) }. Items stay queued until the owner deals with them.

export function memoryBackend() {  // used by the tests, and when IndexedDB is unavailable
  const rows = new Map()
  let next = 1
  return {
    add: async item => { const id = next++; rows.set(id, { ...item, id }); return id },
    put: async item => { rows.set(item.id, { ...item }) },
    remove: async id => { rows.delete(id) },
    all: async () => [...rows.values()].sort((a, b) => a.id - b.id)
  }
}

export function idbBackend(name = 'vyapaarvaani', table = 'queue') {
  let opened
  const open = () => opened || (opened = new Promise((resolve, reject) => {
    const req = indexedDB.open(name, 1)
    req.onupgradeneeded = () => req.result.createObjectStore(table, { keyPath: 'id', autoIncrement: true })
    req.onsuccess = () => resolve(req.result)
    req.onerror = () => reject(req.error)
  }))
  const run = async (mode, fn) => {
    const db = await open()
    return new Promise((resolve, reject) => {
      const tx = db.transaction(table, mode), req = fn(tx.objectStore(table))
      tx.oncomplete = () => resolve(req.result)
      tx.onerror = () => reject(tx.error)
    })
  }
  return {
    add: item => run('readwrite', s => s.add(item)),
    put: item => run('readwrite', s => s.put(item)),
    remove: id => run('readwrite', s => s.delete(id)),
    all: () => run('readonly', s => s.getAll())  // in insertion order (auto-increment key)
  }
}

export function createQueue(backend) {
  return {
    add: item => backend.add({ ...item }),
    update: item => backend.put(item),
    remove: id => backend.remove(id),
    first: async () => (await backend.all())[0] || null,
    count: async () => (await backend.all()).length
  }
}

// Shows saved items one at a time, oldest first. Nothing new is shown while the owner is busy
// with a read-back. If Wispr Flow is still unreachable the item simply stays queued.
export function createReplayer({ queue, transcribe, show, isBusy }) {
  let running = false
  async function next() {
    if (running || isBusy()) return false
    running = true
    try {
      for (;;) {
        const item = await queue.first()
        if (!item) return false
        if (item.wav && item.text == null) {
          item.text = await transcribe(item.wav)  // throws while still offline
          await queue.update(item)                // keep the transcript: never pay for it twice
        }
        if (String(item.text).trim()) { await show(item); return true }
        await queue.remove(item.id)               // silence or an empty transcript: nothing to confirm
      }
    } catch { return false } finally { running = false }
  }
  return { next }
}

// A network failure (fetch could not reach our server) or our server saying Wispr Flow is unreachable.
export const isOfflineError = err => err instanceof TypeError || err?.data?.error === 'offline'

// "Shaam 6:10 ki entry", with the date if it was not today. Read out before an offline read-back.
// words: the language's names for night, morning, afternoon, evening, night and its sentence template.
const HINGLISH_WORDS = { parts: ['Raat', 'Subah', 'Dopahar', 'Shaam', 'Raat'], tpl: '{day}{part} {time} ki entry' }
export function spokenLabel(iso, today = new Date(), words = HINGLISH_WORDS) {
  const d = new Date(iso), h = d.getHours()
  const part = words.parts[h < 4 ? 0 : h < 12 ? 1 : h < 16 ? 2 : h < 20 ? 3 : 4]
  const day = d.toDateString() === today.toDateString() ? '' : `${d.getDate()}/${d.getMonth() + 1} `
  const time = `${h % 12 || 12}:${String(d.getMinutes()).padStart(2, '0')}`
  return words.tpl.replace('{day}', day).replace('{part}', part).replace('{time}', time)
}
