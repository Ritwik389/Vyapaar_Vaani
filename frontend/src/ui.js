// Small UI helpers shared by the screens. No business logic: numbers come from the API.
import { reactive } from 'vue'

// Online flag for the header. The queue itself decides from real request failures (offline.js).
export const net = reactive({ online: typeof navigator === 'undefined' ? true : navigator.onLine })
if (typeof window !== 'undefined') {
  window.addEventListener('online', () => { net.online = true })
  window.addEventListener('offline', () => { net.online = false })
}

// A stable pale tint per person, from their name. Hues sit 45 degrees apart so neighbours differ.
export function tint(name = '') {
  let h = 0
  for (const c of String(name)) h = (h * 31 + c.codePointAt(0)) >>> 0
  return `hsl(${(h % 8) * 45} 70% 92%)`
}
export const initial = name => (String(name).trim()[0] || '?').toUpperCase()

export const KIND = { udhari: 'Udhari', payment: 'Paisa aaya', sale: 'Becha', stock_in: 'Stock aaya' }

const ACTIONS = {
  add_udhari: 'Udhari likhi', add_payment: 'Paisa aaya', add_sale: 'Bikri likhi', add_stock_in: 'Stock aaya',
  add_customer: 'Naya customer', add_item: 'Naya saaman', void: 'Entry cancel', customer_confirmed: 'Customer ne confirm kiya',
  offline_entry: 'Offline boli gayi entry'
}
export const actionLabel = a => ACTIONS[a] || a

// "qty=2 amount=40.0 said='...'" from the audit log, in plain words: "₹40 · 2 · “...”"
export function auditDetail(detail = '') {
  const m = /^qty=(\S+) amount=(\S+) said='(.*)'$/s.exec(detail)
  if (!m) return detail
  const [, qty, amount, said] = m
  const bits = [`₹${Number(amount).toLocaleString('en-IN')}`]
  if (Number(qty)) bits.push(`${Number(qty)} qty`)
  if (said && said !== 'demo data') bits.push(`“${said}”`)
  return bits.join(' · ')
}

// "abhi", "5 min pehle", "3 ghante pehle", "kal", "12 din pehle"
export function ago(ts, now = new Date()) {
  if (!ts) return '—'
  const s = Math.max(0, (now - new Date(ts)) / 1000)
  if (s < 60) return 'abhi'
  if (s < 3600) return `${Math.floor(s / 60)} min pehle`
  if (s < 86400) return `${Math.floor(s / 3600)} ghante pehle`
  const d = Math.floor(s / 86400)
  return d === 1 ? 'kal' : `${d} din pehle`
}

export const clock = ts => (ts ? new Date(ts).toLocaleString('en-IN', { day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit' }) : '—')

// Last good copy of the shop data, so the app still shows something when it opens offline.
const SNAP = 'vv_snapshot'
export function saveSnapshot(status, data) {
  try { localStorage.setItem(SNAP, JSON.stringify({ status, data, at: Date.now() })) } catch { /* storage is optional */ }
}
export function loadSnapshot() {
  try { return JSON.parse(localStorage.getItem(SNAP) || 'null') } catch { return null }
}
