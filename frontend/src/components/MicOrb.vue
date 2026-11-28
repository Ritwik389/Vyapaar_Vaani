<script setup>
import { ref } from 'vue'
import { api } from '../api.js'
import { blobToWav16k } from '../audio.js'
import { store, show, handleText, saveForLater } from '../store.js'
import { isOfflineError } from '../offline.js'

const rec = ref(false), hint = ref('Tap karke bolein')
let recorder = null, chunks = []

async function start() {
  const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
  recorder = new MediaRecorder(stream); chunks = []
  const spokenAt = new Date().toISOString()
  recorder.ondataavailable = e => chunks.push(e.data)
  recorder.onstop = async () => {
    stream.getTracks().forEach(t => t.stop())
    hint.value = 'Samajh raha hoon...'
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
    hint.value = 'Tap karke bolein'
  }
  recorder.start()
}

function browserSpeech() {  // no-key fallback: the browser's own recogniser (may use the browser vendor's service)
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition
  if (!SR) return show('Voice key set nahi hai. Neeche type karein.')
  const r = new SR(); r.lang = 'hi-IN'
  r.onresult = e => handleText(e.results[0][0].transcript)
  r.onerror = e => e.error === 'network' && show('Internet nahi hai. Neeche type karein, entry save ho jayegi.')
  r.onend = () => (rec.value = false)
  rec.value = true; r.start()
}

async function tap() {
  if (recorder && recorder.state === 'recording') { recorder.stop(); rec.value = false; return }
  if (!store.status.wispr_configured) return browserSpeech()
  try { await start(); rec.value = true; hint.value = 'Boliye... (dobara tap karke roken)' }
  catch { show('Mic allow karein (localhost ya https par chalta hai).') }
}
</script>

<template>
  <div class="orb-wrap">
    <button class="orb" :class="{ rec }" @click="tap" aria-label="Bolne ke liye tap karein">
      <svg viewBox="0 0 24 24" width="40" height="40" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="9" y="3" width="6" height="12" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg>
    </button>
    <div class="muted">{{ hint }}</div>
  </div>
</template>

<style scoped>
.orb-wrap { text-align: center; }
.orb { width: 104px; height: 104px; border-radius: 50%; border: 0; color: #fff; background: radial-gradient(circle at 30% 25%, var(--ink-2), var(--ink)); box-shadow: 0 10px 28px rgba(31,42,90,.35); position: relative; margin: 4px auto 8px; display: block; }
.orb.rec { background: radial-gradient(circle at 30% 25%, #ef4444, var(--red)); }
.orb.rec::after { content: ""; position: absolute; inset: -10px; border-radius: 50%; border: 3px solid var(--red); animation: ripple 1.2s infinite; }
@keyframes ripple { from { transform: scale(.9); opacity: .8 } to { transform: scale(1.25); opacity: 0 } }
</style>
