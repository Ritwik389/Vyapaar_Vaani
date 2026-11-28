// Tiny energy-based voice activity detector. Audio is only kept (and later sent) while someone is speaking.
export function createVad(opts = {}) {
  const o = { minSpeechMs: 300, hangoverMs: 700, maxMs: 6000, prerollFrames: 6, floor: 0.015, ...opts }
  let noise = 0.005, inSpeech = false, buf = [], pre = [], silenceMs = 0, totalMs = 0, voicedMs = 0

  const rms = f => { let s = 0; for (let i = 0; i < f.length; i++) s += f[i] * f[i]; return Math.sqrt(s / f.length) }
  const join = frames => { const n = frames.reduce((a, f) => a + f.length, 0), out = new Float32Array(n); let p = 0; for (const f of frames) { out.set(f, p); p += f.length } return out }

  return {
    // Feed one frame; returns a Float32Array when a whole spoken segment has just ended, else null.
    feed(frame, rate) {
      const ms = frame.length / rate * 1000, level = rms(frame), thr = Math.max(o.floor, noise * 3)
      if (!inSpeech) {
        noise = noise * 0.95 + level * 0.05  // learn the room noise only while nobody speaks
        pre.push(frame); if (pre.length > o.prerollFrames) pre.shift()
        if (level > thr) { inSpeech = true; buf = [...pre]; pre = []; silenceMs = 0; totalMs = ms; voicedMs = ms }
        return null
      }
      buf.push(frame); totalMs += ms
      if (level > thr) { silenceMs = 0; voicedMs += ms } else silenceMs += ms
      if (silenceMs >= o.hangoverMs || totalMs >= o.maxMs) {
        const keep = voicedMs >= o.minSpeechMs
        const seg = keep ? join(buf) : null
        inSpeech = false; buf = []; silenceMs = 0; totalMs = 0; voicedMs = 0
        return seg
      }
      return null
    },
    reset() { inSpeech = false; buf = []; pre = []; silenceMs = 0; totalMs = 0; voicedMs = 0 },
    get speaking() { return inSpeech }
  }
}
