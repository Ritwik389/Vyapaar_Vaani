<script setup>
import { ref, computed } from 'vue'
import { store } from '../store.js'
import { mitthu, arm, disarm, run } from '../assistant/mitthu.js'

const typed = ref('')
const name = computed(() => store.status.assistant_name || 'Mitthu')
const label = computed(() => ({ off: `${name.value} so raha hai`, listening: `${name.value} sun raha hai`, awake: 'Boliye…',
  thinking: 'Samajh raha hoon…', speaking: `${name.value} bol raha hai` }[mitthu.phase]))
const firstCustomer = computed(() => store.data.customers[0]?.name || 'Ramesh')
const COMMANDS = computed(() => ['stock kholo', `${firstCustomer.value} ka khata kholo`, 'hisaab sunao', 'kya mangwana hai?', 'report kholo', 'madad'])

const toggle = () => (mitthu.armed ? disarm() : arm())
function send(text = typed.value) { if (String(text).trim()) { run(text); typed.value = '' } }
</script>

<template>
  <section class="mitthu" :class="{ on: mitthu.armed }" aria-labelledby="mitthu-title">
    <div class="top">
      <div class="who">
        <span class="dot" :class="mitthu.phase" aria-hidden="true"></span>
        <div>
          <h2 id="mitthu-title">{{ name }}</h2>
          <p class="state" aria-live="polite">{{ label }}</p>
        </div>
      </div>
      <button class="switch" role="switch" :aria-checked="mitthu.armed" @click="toggle">
        {{ mitthu.armed ? 'Sulao' : 'Jagao' }}
      </button>
    </div>
    <p class="muted small">
      <template v-if="mitthu.armed">Mic chalu hai. Bolein “{{ name }}, stock kholo”. Band: “{{ name }}, so jao”.</template>
      <template v-else>Haath bhare hon to jagao. Tab tak mic band rehta hai. Wahi kaam type karke bhi ho jaata hai.</template>
    </p>
    <p v-if="mitthu.message" class="msg" role="status">{{ mitthu.message }}</p>
    <form class="field cmd" @submit.prevent="send()">
      <label class="sr-only" for="mitthu-cmd">{{ name }} se kahein</label>
      <input id="mitthu-cmd" name="command" type="text" v-model="typed" :placeholder="`${name} se kahein: stock kholo…`" autocomplete="off" enterkeyhint="send">
      <button class="btn ghost" type="submit">Kaho</button>
    </form>
    <div class="chips">
      <button v-for="c in COMMANDS" :key="c" class="chip" type="button" @click="send(c)">{{ c }}</button>
    </div>
  </section>
</template>

<style scoped>
.mitthu { padding: 14px 16px; border-radius: 14px; border: 1px solid var(--line); background: var(--surface); }
.mitthu.on { border-color: var(--good); box-shadow: 0 0 0 3px var(--good-50); }
.top { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 6px; }
.who { display: flex; align-items: center; gap: 10px; }
.state { font-size: 13px; color: var(--muted); }
.dot { width: 14px; height: 14px; border-radius: 50%; background: #b9bccb; flex: none; }
.dot.listening { background: #22c55e; animation: beat 1.6s infinite; }
.dot.awake { background: var(--hue); animation: beat .6s infinite; }
.dot.thinking, .dot.speaking { background: #3b82f6; animation: beat .8s infinite; }
@keyframes beat { 50% { transform: scale(1.45); opacity: .55 } }
.switch { min-height: 44px; min-width: 92px; padding: 0 16px; border-radius: 99px; border: 2px solid var(--ink); background: var(--surface);
  color: var(--ink); font-weight: 700; }
.on .switch { background: var(--ink); color: #fff; }
.msg { margin-top: 8px; padding: 8px 10px; border-radius: 10px; background: var(--hue-50); color: var(--hue-700); font-size: 14px; }
.cmd { margin: 12px 0 10px; }
</style>
