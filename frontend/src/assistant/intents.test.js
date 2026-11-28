import { describe, it, expect } from 'vitest'
import { matchWake } from './wake.js'
import { matchIntent } from './intents.js'
import { createVad } from './vad.js'
import { resampleTo16k, wavBase64 } from '../audio.js'

const customers = [{ id: 1, name: 'Sharma ji', aliases: '' }, { id: 2, name: 'Ramesh', aliases: '' }, { id: 3, name: 'Rakesh', aliases: '' }]

describe('wake name', () => {
  it('wakes on the name at the start, with or without a command', () => {
    expect(matchWake('Mitthu', 'Mitthu')).toEqual({ woke: true, rest: '' })
    expect(matchWake('Mitthu, stock kholo', 'Mitthu')).toEqual({ woke: true, rest: 'stock kholo' })
  })
  it('tolerates common mis-spellings and Devanagari', () => {
    expect(matchWake('Mithu report kholo', 'Mitthu').woke).toBe(true)
    expect(matchWake('मिट्ठू हिसाब सुनाओ', 'Mitthu').woke).toBe(true)
  })
  it('wakes on the name at the very end', () => {
    expect(matchWake('stock kholo mitthu', 'Mitthu')).toEqual({ woke: true, rest: 'stock kholo' })
  })
  it('does not wake on ordinary shop talk or a name buried mid-sentence', () => {
    expect(matchWake('Sharma ji ka 500 udhari', 'Mitthu').woke).toBe(false)
    expect(matchWake('do kilo aloo aur ek mitthu paan dena bhaiya', 'Mitthu').woke).toBe(false)
    expect(matchWake('mitti ka tel dena', 'Mitthu').woke).toBe(false)
  })
})

describe('intents', () => {
  const m = t => matchIntent(t, { customers })
  it('navigates', () => {
    expect(m('stock kholo')).toMatchObject({ type: 'nav', name: 'stock' })
    expect(m('report dikhao')).toMatchObject({ type: 'nav', name: 'report' })
    expect(m('audit')).toMatchObject({ type: 'nav', name: 'audit' })
    expect(m('khata kholo')).toMatchObject({ type: 'nav', name: 'khata' })
  })
  it('opens a customer, not a rival with a similar name', () => {
    expect(m('Ramesh ka khata kholo')).toMatchObject({ type: 'customer', id: 2 })
    expect(m('sharma ji dikhao')).toMatchObject({ type: 'customer', id: 1 })
  })
  it('sends questions to the server instead of navigating', () => {
    expect(m('Ramesh ka kitna baaki hai')).toMatchObject({ type: 'ask' })
    expect(m('kya khatam ho raha hai')).toMatchObject({ type: 'ask' })
    expect(m('kya mangwana hai')).toMatchObject({ type: 'ask' })
  })
  it('reads the report, dictates and sleeps', () => {
    expect(m('hisaab sunao')).toMatchObject({ type: 'read_report' })
    expect(m('likho')).toMatchObject({ type: 'dictate' })
    expect(m('so jao')).toMatchObject({ type: 'sleep' })
  })
  it('only treats haan and nahi as answers while a draft is waiting', () => {
    expect(matchIntent('haan', { customers })).toMatchObject({ type: 'unknown' })
    expect(matchIntent('haan', { customers, draftPending: true })).toMatchObject({ type: 'confirm' })
    expect(matchIntent('nahi', { customers, draftPending: true })).toMatchObject({ type: 'reject' })
  })
  it('says unknown for anything else', () => {
    expect(m('bhaiya chai pilao')).toMatchObject({ type: 'unknown' })
  })
})

describe('voice activity detector', () => {
  const frame = (amp, n = 2048) => Float32Array.from({ length: n }, (_, i) => amp * Math.sin(i / 5))
  it('ignores silence and short clicks, returns a segment after real speech', () => {
    const v = createVad()
    for (let i = 0; i < 20; i++) expect(v.feed(frame(0.001), 16000)).toBeNull()
    let out = null
    for (let i = 0; i < 10; i++) out = v.feed(frame(0.3), 16000) || out
    for (let i = 0; i < 12 && !out; i++) out = v.feed(frame(0.001), 16000)
    expect(out).toBeInstanceOf(Float32Array)
    expect(out.length).toBeGreaterThan(2048 * 10)
  })
  it('drops a click shorter than the minimum speech length', () => {
    const v = createVad()
    let out = v.feed(frame(0.3), 16000)
    for (let i = 0; i < 12 && !out; i++) out = v.feed(frame(0.001), 16000)
    expect(out).toBeNull()
  })
})

describe('audio helpers', () => {
  it('resamples 48 kHz to 16 kHz and writes a valid WAV header', () => {
    const out = resampleTo16k(new Float32Array(4800), 48000)
    expect(out.length).toBe(1600)
    const bin = atob(wavBase64(out)), bytes = [...bin].map(c => c.charCodeAt(0))
    expect(bin.slice(0, 4)).toBe('RIFF')
    expect(bytes.length).toBe(44 + 1600 * 2)
  })
})
