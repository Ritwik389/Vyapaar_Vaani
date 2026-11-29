import { describe, it, expect } from 'vitest'
import { matchWake } from './wake.js'
import { matchIntent } from './intents.js'
import { toRoman, phonetic } from './indic.js'

const customers = [{ id: 2, name: 'Ramesh', aliases: 'रमेश' }, { id: 5, name: 'Raju', aliases: 'राजू' }]
const m = (t, lang) => matchIntent(t, { customers, lang })

describe('Mitthu in every language', () => {
  it('romanises any Indic script the same way as the server', () => {
    expect(toRoman('ரமேஷுக்கு')).toBe('rameshukku')
    expect(toRoman('স্টক')).toBe('stak')
    expect(phonetic(toRoman('स्टॉक'))).toBe(phonetic('stock'))
  })
  it('wakes on the name written in other scripts', () => {
    expect(matchWake('மிட்டு ஸ்டாக் திற', 'Mitthu').woke).toBe(true)
    expect(matchWake('মিঠু হিসাব শোনাও', 'Mitthu').woke).toBe(true)
    expect(matchWake('మిట్టు', 'Mitthu').woke).toBe(true)
  })
  it('understands Hindi in Devanagari, also for Hinglish', () => {
    expect(m('स्टॉक खोलो', 'hi')).toMatchObject({ type: 'nav', name: 'stock' })
    expect(m('रिपोर्ट दिखाओ', 'hinglish')).toMatchObject({ type: 'nav', name: 'report' })
    expect(m('हिसाब सुनाओ', 'hi')).toMatchObject({ type: 'read_report' })
    expect(m('रमेश का खाता खोलो', 'hi')).toMatchObject({ type: 'customer', id: 2 })
    expect(m('सो जाओ', 'hinglish')).toMatchObject({ type: 'sleep' })
  })
  it('understands the beta languages', () => {
    expect(m('ஸ்டாக் திற', 'ta')).toMatchObject({ type: 'nav', name: 'stock' })
    expect(m('கணக்கு சொல்லு', 'ta')).toMatchObject({ type: 'read_report' })
    expect(m('రిపోర్ట్ చూపించు', 'te')).toMatchObject({ type: 'nav', name: 'report' })
    expect(m('ಸಹಾಯ', 'kn')).toMatchObject({ type: 'help' })
    expect(m('ഉറങ്ങൂ', 'ml')).toMatchObject({ type: 'sleep' })
    expect(m('স্টক খোলো', 'bn')).toMatchObject({ type: 'nav', name: 'stock' })
    expect(m('ਰਮੇਸ਼ ਦਾ ਖਾਤਾ ਖੋਲ੍ਹੋ', 'pa')).toMatchObject({ type: 'customer', id: 2 })
    expect(m('માલ બતાવો', 'gu')).toMatchObject({ type: 'nav', name: 'stock' })
    expect(m('हिशोब सांगा', 'mr')).toMatchObject({ type: 'read_report' })
  })
  it('sends questions to the server with the original words', () => {
    expect(m('ரமேஷ் எவ்வளவு தர வேண்டும்?', 'ta')).toEqual({ type: 'ask', text: 'ரமேஷ் எவ்வளவு தர வேண்டும்?' })
    expect(m('ఎంత', 'te')).toMatchObject({ type: 'ask' })
  })
  it('only treats yes and no as answers while a draft is waiting, in any language', () => {
    expect(matchIntent('ஆமா', { customers, lang: 'ta', draftPending: true })).toMatchObject({ type: 'confirm' })
    expect(matchIntent('ನಾ', { customers, lang: 'kn', draftPending: true }).type).not.toBe('confirm')
    expect(matchIntent('नहीं', { customers, lang: 'hi', draftPending: true })).toMatchObject({ type: 'reject' })
  })
})
