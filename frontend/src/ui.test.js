import { describe, it, expect } from 'vitest'
import { tint, initial, ago, actionLabel, auditDetail } from './ui.js'

describe('ui helpers', () => {
  it('gives each person the same tint every time', () => {
    expect(tint('Ramesh')).toBe(tint('Ramesh'))
    expect(initial(' sharma ji')).toBe('S')
  })
  it('says how long ago in short Hinglish', () => {
    const now = new Date(2026, 10, 29, 12, 0)
    expect(ago(new Date(2026, 10, 29, 11, 59, 30), now)).toBe('abhi')
    expect(ago(new Date(2026, 10, 29, 11, 10), now)).toBe('50 min pehle')
    expect(ago(new Date(2026, 10, 28, 11, 0), now)).toBe('kal')
    expect(ago(new Date(2026, 10, 19, 12, 0), now)).toBe('10 din pehle')
    expect(ago(null)).toBe('—')
  })
  it('turns audit details into plain words', () => {
    expect(auditDetail("qty=2.0 amount=40.0 said='Ramesh ko do kilo aloo udhari'")).toBe('₹40 · 2 qty · “Ramesh ko do kilo aloo udhari”')
    expect(auditDetail("qty=0 amount=500 said='demo data'")).toBe('₹500')
    expect(auditDetail('via link')).toBe('via link')
  })
  it('names audit actions in the shop\'s words', () => {
    expect(actionLabel('offline_entry')).toBe('Offline boli gayi entry')
    expect(actionLabel('something_new')).toBe('something_new')
  })
})
