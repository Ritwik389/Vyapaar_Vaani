<script setup>
// Tap to talk. With a Wispr Flow key the recording goes to /api/transcribe; with no internet it is kept
// in the offline queue (store.saveForLater). Without a key it falls back to the browser's recogniser.
import { ref, computed, onBeforeUnmount } from 'vue'
import { api } from '../api.js'
import { blobToWav16k } from '../audio.js'
import { store, show, handleText, saveForLater } from '../store.js'
import { isOfflineError } from '../offline.js'
import Icon from './Icon.vue'

const MAX_MS = 60000  // a recording stops by itself after a minute
const phase = ref('idle')  // idle | rec | thinking
const seconds = ref(0)
const canvas = ref(null)
let recorder = null, chunks = [], stream = null, timer = null, stopTimer = null, raf = 0, audioCtx = null

const hint = computed(() => ({
  idle: store.status.wispr_configured ? 'Tap karke bolein' : 'Tap karke bolein (browser mic)',
  rec: 'Bol rahe hain… dobara tap karke roken',
  thinking: 'Samajh raha hoon…'
}[phase.value]))
const time = computed(() => `${Math.floor(seconds.value / 60)}:${String(seconds.value % 60).padStart(2, '0')}`)

function drawWave(source) {  // live bars from the same mic stream, so the owner sees it is listening
  const analyser = audioCtx.createAnalyser()
  analyser.fftSize = 256
  source.connect(analyser)
  const data = new Uint8Array(analyser.frequencyBinCount)
  const loop = () => {
    const c = canvas.value
    if (!c) return
    const g = c.getContext('2d'), w = c.width, h = c.height, bars = 28, gap = 3, bw = (w - gap * (bars - 1)) / bars
    analyser.getByteTimeDomainData(data)
    g.clearRect(0, 0, w, h)
    g.fillStyle = '#1f2a5a'
    for (let i = 0; i < bars; i++) {
      let peak = 0
      const step = Math.floor(data.length / bars)
      for (let j = 0; j < step; j++) peak = Math.max(peak, Math.abs(data[i * step + j] - 128))
      const bh = Math.max(3, Math.min(h, (peak / 128) * h * 1.8))
      g.fillRect(i * (bw + gap), (h - bh) / 2, bw, bh)
    }
    raf = requestAnimationFrame(loop)
  }
  loop()
}

function cleanup() {
  cancelAnimationFrame(raf); clearInterval(timer); clearTimeout(stopTimer)
  if (stream) stream.getTracks().forEach(t => t.stop())
  if (audioCtx) audioCtx.close().catch(() => {})
  stream = null; audioCtx = null
}

async function start() {
  stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } })
  recorder = new MediaRecorder(stream); chunks = []
  const spokenAt = new Date().toISOString()
  recorder.ondataavailable = e => chunks.push(e.data)
  recorder.onstop = async () => {
    cleanup()
    phase.value = 'thinking'
    let wav = null
    try {
      wav = await blobToWav16k(new Blob(chunks))
      const r = await api('/api/transcribe', { audio: wav, languages: ['hi', 'en'] })
      await handleText(r.text)
    } catch (err) {
      // No internet: keep the recording on the phone; Wispr Flow writes it up when the net is back.
      if (wav && isOfflineError(err)) await saveForLater({ wav, spokenAt })
      else show(err.message)
    }
    phase.value = 'idle'
  }
  recorder.start()
  phase.value = 'rec'; seconds.value = 0
  timer = setInterval(() => seconds.value++, 1000)
  stopTimer = setTimeout(() => recorder && recorder.state === 'recording' && recorder.stop(), MAX_MS)
  try {
    audioCtx = new (window.AudioContext || window.webkitAudioContext)()
    drawWave(audioCtx.createMediaStreamSource(stream))
  } catch { /* the waveform is a nicety */ }
}

function browserSpeech() {  // no-key fallback: the browser's own recogniser (may use the browser vendor's service)
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition
  if (!SR) return show('Is browser mein mic se likhna nahi chalta. Neeche type karein ya Chrome kholein.')
  const r = new SR(); r.lang = 'hi-IN'; r.interimResults = false
  r.onresult = e => handleText(e.results[0][0].transcript)
  r.onerror = e => show(e.error === 'network' ? 'Internet nahi hai. Neeche type karein, entry save ho jayegi.'
    : e.error === 'not-allowed' ? 'Mic allow karein (localhost ya https par chalta hai).' : 'Awaaz samajh nahi aayi. Dobara bolein.')
  r.onend = () => { phase.value = 'idle' }
  phase.value = 'rec'; seconds.value = 0
  r.start()
}

async function tap() {
  if (phase.value === 'thinking') return
  if (recorder && recorder.state === 'recording') { recorder.stop(); return }
  if (phase.value === 'rec') return  // browser recogniser stops by itself
  if (!store.status.wispr_configured) return browserSpeech()
  try { await start() } catch { cleanup(); phase.value = 'idle'; show('Mic allow karein (localhost ya https par chalta hai).') }
}

onBeforeUnmount(() => { if (recorder && recorder.state === 'recording') recorder.stop(); cleanup() })
</script>

<template>
  <div class="orb-wrap">
    <button class="orb" :class="phase" @click="tap" :aria-pressed="phase === 'rec'"
            :aria-label="phase === 'rec' ? 'Recording roken' : 'Bolne ke liye tap karein'">
      <Icon :name="phase === 'rec' ? 'stop' : 'mic'" :size="phase === 'rec' ? 30 : 40" />
    </button>
    <div class="under" aria-live="polite">
      <canvas v-show="phase === 'rec' && store.status.wispr_configured" ref="canvas" width="196" height="28" class="wave" aria-hidden="true"></canvas>
      <div class="hint"><span v-if="phase === 'rec'" class="timer num">{{ time }}</span>{{ hint }}</div>
    </div>
  </div>
</template>

<style scoped>
.orb-wrap { display: flex; flex-direction: column; align-items: center; gap: 12px; padding: 6px 0 2px; }
.orb { position: relative; width: 116px; height: 116px; border-radius: 50%; border: 0; display: grid; place-items: center;
  color: var(--ink); background: var(--hue); box-shadow: 0 8px 22px rgba(180, 83, 9, .28), inset 0 -4px 0 rgba(0, 0, 0, .08);
  transition: transform .12s ease, background .2s ease; }
.orb:hover { transform: scale(1.03); }
.orb:active { transform: scale(.97); }
.orb.rec { background: var(--bad); color: #fff; box-shadow: 0 8px 22px rgba(198, 40, 40, .3); }
.orb.rec::before, .orb.rec::after { content: ""; position: absolute; inset: -8px; border-radius: 50%; border: 2px solid var(--bad);
  animation: ring 1.6s ease-out infinite; }
.orb.rec::after { animation-delay: .8s; }
.orb.thinking::after { content: ""; position: absolute; inset: -7px; border-radius: 50%; border: 3px solid transparent;
  border-top-color: var(--ink); animation: spin .9s linear infinite; }
@keyframes ring { from { transform: scale(.95); opacity: .7 } to { transform: scale(1.35); opacity: 0 } }
@keyframes spin { to { transform: rotate(360deg) } }
.under { min-height: 24px; display: flex; flex-direction: column; align-items: center; gap: 6px; }
.wave { width: 196px; height: 28px; }
.hint { font-size: 14px; color: var(--muted); text-align: center; }
.timer { display: inline-block; margin-right: 8px; padding: 1px 7px; border-radius: 6px; background: var(--bad-50); color: var(--bad); font-weight: 700; }
</style>
