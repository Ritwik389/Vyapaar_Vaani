// Audio helpers. Wispr Flow wants a base64 16 kHz mono PCM WAV.
export function resampleTo16k(f32, rate) {
  if (rate === 16000) return f32
  const ratio = rate / 16000, n = Math.floor(f32.length / ratio), out = new Float32Array(n)
  for (let i = 0; i < n; i++) {
    const pos = i * ratio, a = Math.floor(pos), b = Math.min(a + 1, f32.length - 1), f = pos - a
    out[i] = f32[a] * (1 - f) + f32[b] * f
  }
  return out
}

export function wavBase64(pcm) {  // pcm: Float32Array at 16 kHz
  const view = new DataView(new ArrayBuffer(44 + pcm.length * 2))
  const str = (o, s) => [...s].forEach((c, i) => view.setUint8(o + i, c.charCodeAt(0)))
  str(0, 'RIFF'); view.setUint32(4, 36 + pcm.length * 2, true); str(8, 'WAVEfmt ')
  view.setUint32(16, 16, true); view.setUint16(20, 1, true); view.setUint16(22, 1, true)
  view.setUint32(24, 16000, true); view.setUint32(28, 32000, true); view.setUint16(32, 2, true)
  view.setUint16(34, 16, true); str(36, 'data'); view.setUint32(40, pcm.length * 2, true)
  pcm.forEach((s, i) => view.setInt16(44 + i * 2, Math.max(-1, Math.min(1, s)) * 32767, true))
  let bin = ''
  const bytes = new Uint8Array(view.buffer)
  for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode(...bytes.subarray(i, i + 0x8000))
  return btoa(bin)
}

export async function blobToWav16k(blob) {  // for the tap-to-talk recording
  const ctx = new (window.AudioContext || window.webkitAudioContext)()
  const audio = await ctx.decodeAudioData(await blob.arrayBuffer())
  const off = new OfflineAudioContext(1, Math.ceil(audio.duration * 16000), 16000)
  const src = off.createBufferSource()
  src.buffer = audio; src.connect(off.destination); src.start()
  const pcm = (await off.startRendering()).getChannelData(0)
  ctx.close()
  return wavBase64(pcm)
}

// Mitthu's microphone tap: an AudioWorklet loaded from a Blob (no extra file to serve).
const WORKLET = `class Tap extends AudioWorkletProcessor {
  constructor(){ super(); this.buf = new Float32Array(2048); this.n = 0 }
  process(inputs){ const ch = inputs[0][0]; if(!ch) return true
    for (let i = 0; i < ch.length; i++){ this.buf[this.n++] = ch[i]
      if (this.n === 2048){ this.port.postMessage(this.buf.slice(0)); this.n = 0 } }
    return true } }
registerProcessor('tap', Tap)`

export async function openMicTap(onFrame) {
  const stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } })
  const ctx = new (window.AudioContext || window.webkitAudioContext)()
  const url = URL.createObjectURL(new Blob([WORKLET], { type: 'application/javascript' }))
  await ctx.audioWorklet.addModule(url)
  URL.revokeObjectURL(url)
  const node = new AudioWorkletNode(ctx, 'tap')
  node.port.onmessage = e => onFrame(e.data, ctx.sampleRate)
  ctx.createMediaStreamSource(stream).connect(node)  // not connected to destination: no echo
  return () => { node.disconnect(); stream.getTracks().forEach(t => t.stop()); ctx.close() }
}
