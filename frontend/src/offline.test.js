import { describe, it, expect } from 'vitest'
import { createQueue, createReplayer, memoryBackend, isOfflineError, spokenLabel } from './offline.js'

function setup({ online = true } = {}) {
  const queue = createQueue(memoryBackend())
  const state = { online, busy: false, calls: 0, shown: [] }
  const replayer = createReplayer({
    queue,
    transcribe: async wav => {
      state.calls++
      if (!state.online) throw Object.assign(new Error('offline'), { data: { error: 'offline' } })
      return wav === 'silence' ? '' : `text of ${wav}`
    },
    show: async item => { state.shown.push(item.text); state.busy = true },  // owner now sees a read-back
    isBusy: () => state.busy
  })
  return { queue, state, replayer }
}

describe('offline queue', () => {
  it('replays saved entries oldest first, one at a time, until the owner deals with each', async () => {
    const { queue, state, replayer } = setup()
    await queue.add({ wav: 'A', spokenAt: '2026-11-28T18:10:00' })
    await queue.add({ text: 'do Maggi becha', spokenAt: '2026-11-28T18:12:00' })
    expect(await replayer.next()).toBe(true)
    expect(await replayer.next()).toBe(false)  // busy with the first read-back
    expect(state.shown).toEqual(['text of A'])
    await queue.remove((await queue.first()).id); state.busy = false  // owner said haan
    await replayer.next()
    expect(state.shown).toEqual(['text of A', 'do Maggi becha'])
  })

  it('keeps the recording while Wispr Flow is unreachable, and transcribes it only once', async () => {
    const { queue, state, replayer } = setup({ online: false })
    await queue.add({ wav: 'A', spokenAt: '2026-11-28T18:10:00' })
    expect(await replayer.next()).toBe(false)
    expect(await queue.count()).toBe(1)
    state.online = true
    await replayer.next()
    state.busy = false  // the owner went to a fresh entry instead; the saved one is still queued
    await replayer.next()
    expect(state.calls).toBe(2)  // one failed try, one success; the replay reused the transcript
    expect(state.shown).toEqual(['text of A', 'text of A'])
  })

  it('drops recordings that turn out to be silence', async () => {
    const { queue, state, replayer } = setup()
    await queue.add({ wav: 'silence', spokenAt: '2026-11-28T18:10:00' })
    await queue.add({ wav: 'B', spokenAt: '2026-11-28T18:11:00' })
    await replayer.next()
    expect(state.shown).toEqual(['text of B'])
    expect(await queue.count()).toBe(1)
  })

  it('knows an offline error from any other error', () => {
    expect(isOfflineError(new TypeError('Failed to fetch'))).toBe(true)
    expect(isOfflineError({ data: { error: 'offline' } })).toBe(true)
    expect(isOfflineError({ data: { error: 'wispr_failed' } })).toBe(false)
  })

  it('labels a saved entry with the time it was spoken', () => {
    const evening = new Date(2026, 10, 28, 18, 10), morning = new Date(2026, 10, 29, 9, 5)
    expect(spokenLabel(evening.toISOString(), evening)).toBe('Shaam 6:10 ki entry')
    expect(spokenLabel(morning.toISOString(), morning)).toBe('Subah 9:05 ki entry')
    expect(spokenLabel(evening.toISOString(), morning)).toBe('28/11 Shaam 6:10 ki entry')
  })
})
