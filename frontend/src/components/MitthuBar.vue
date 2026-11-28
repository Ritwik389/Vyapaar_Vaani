<script setup>
import { ref, computed } from 'vue'
import { store } from '../store.js'
import { mitthu, arm, disarm, run } from '../assistant/mitthu.js'

const typed = ref('')
const name = computed(() => store.status.assistant_name || 'Mitthu')
const label = computed(() => ({ off: `${name.value} so raha hai`, listening: `${name.value} sun raha hai`, awake: 'Boliye...',
  thinking: 'Samajh raha hoon...', speaking: `${name.value} bol raha hai` }[mitthu.phase]))

const toggle = () => (mitthu.armed ? disarm() : arm())
function send() { if (typed.value.trim()) { run(typed.value); typed.value = '' } }
</script>

<template>
  <div class="card mitthu">
    <div class="row top">
      <button class="switch" :class="{ on: mitthu.armed }" role="switch" :aria-checked="mitthu.armed" @click="toggle">
        <span class="dot" :class="mitthu.phase"></span>
        <b>{{ mitthu.armed ? `${name} ko sulao` : `${name} ko jagao` }}</b>
      </button>
      <span class="muted state">{{ label }}</span>
    </div>
    <div v-if="mitthu.armed" class="muted">Mic chalu hai. Bolein: “{{ name }}, stock kholo”. Band karne ke liye: “{{ name }}, so jao”.</div>
    <div v-else class="muted">Ye tabhi sunta hai jab aap jagate hain. Tab tak mic band rehta hai.</div>
    <div v-if="mitthu.message" class="warn msg">{{ mitthu.message }}</div>
    <div class="row cmd">
      <input type="text" v-model="typed" :placeholder="`${name} se type karke kahein: stock kholo`" @keydown.enter="send">
      <button class="btn ghost" @click="send">Kaho</button>
    </div>
  </div>
</template>

<style scoped>
.mitthu { background: linear-gradient(135deg, #fff, var(--saffron-soft)); }
.top { justify-content: space-between; flex-wrap: wrap; margin-bottom: 6px; }
.switch { display: flex; align-items: center; gap: 10px; padding: 10px 16px; border-radius: 99px; border: 2px solid var(--ink); background: #fff; color: var(--ink); font-size: 16px; }
.switch.on { background: var(--ink); color: #fff; }
.dot { width: 12px; height: 12px; border-radius: 50%; background: #9ca3af; }
.dot.listening { background: #22c55e; animation: beat 1.6s infinite; }
.dot.awake { background: var(--saffron); animation: beat .6s infinite; }
.dot.thinking, .dot.speaking { background: #60a5fa; animation: beat .8s infinite; }
@keyframes beat { 50% { transform: scale(1.5); opacity: .6 } }
.state { font-size: 14px; } .msg { margin-top: 8px; font-size: 14px; } .cmd { margin-top: 12px; }
</style>
