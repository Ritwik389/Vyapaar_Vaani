// Free browser voice. hi-IN voices depend on the device. onEnd lets Mitthu stop "hearing itself".
export function speak(text, onEnd) {
  if (!('speechSynthesis' in window)) { onEnd && onEnd(); return }
  speechSynthesis.cancel()
  const u = new SpeechSynthesisUtterance(String(text).replace(/₹/g, ' rupaye '))
  u.lang = 'hi-IN'
  u.onend = u.onerror = () => onEnd && onEnd()
  speechSynthesis.speak(u)
}

export function chime() {  // short rising beep so the owner knows Mitthu woke up
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)()
    const o = ctx.createOscillator(), g = ctx.createGain()
    o.frequency.setValueAtTime(660, ctx.currentTime)
    o.frequency.linearRampToValueAtTime(990, ctx.currentTime + 0.12)
    g.gain.setValueAtTime(0.15, ctx.currentTime)
    g.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.18)
    o.connect(g); g.connect(ctx.destination); o.start(); o.stop(ctx.currentTime + 0.2)
    setTimeout(() => ctx.close(), 400)
  } catch { /* sound is a nicety, never required */ }
}
