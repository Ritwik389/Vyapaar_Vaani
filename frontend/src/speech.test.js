import { describe, it, expect } from 'vitest'
import { pickVoice } from './speech.js'
import { t, ts, setLang, meta, speechLang } from './i18n.js'

const VOICES = [
  { name: 'Samantha', lang: 'en-US', local: true }, { name: 'Rishi', lang: 'en-IN', local: true },
  { name: 'Lekha', lang: 'hi-IN', local: true }, { name: 'Google हिन्दी', lang: 'hi-IN', local: false },
  { name: 'Vani', lang: 'ta-IN', local: true }, { name: 'Some Telugu', lang: 'te', local: true }
]

describe('voice and language', () => {
  it('prefers a Google voice for the exact locale, then any voice of the language', () => {
    expect(pickVoice('hi-IN', VOICES).name).toBe('Google हिन्दी')
    expect(pickVoice('ta-IN', VOICES).name).toBe('Vani')
    expect(pickVoice('te-IN', VOICES).name).toBe('Some Telugu')  // same language, different locale tag
    expect(pickVoice('en-IN', VOICES).name).toBe('Rishi')
    expect(pickVoice('ml-IN', VOICES)).toBeNull()                  // no Malayalam voice: the UI says so
  })
  it('Hinglish is shown in Roman letters but spoken from the Hindi text', () => {
    setLang('hinglish')
    expect(speechLang()).toBe('hi')
    expect(meta().tts).toBe('hi-IN')
    expect(t('st_saved')).toBe('Likh liya.')
    expect(ts('st_saved')).toBe('लिख लिया।')
  })
  it('each language speaks itself and recognises speech in its own locale', () => {
    setLang('ta')
    expect(speechLang()).toBe('ta')
    expect(meta().stt).toBe('ta-IN')
    expect(meta().wispr[0]).toBe('ta')
    expect(ts('st_saved')).toBe(t('st_saved'))
    setLang('hinglish')
  })
})
