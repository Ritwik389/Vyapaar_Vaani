<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { store, EXAMPLES, loadStatus, refresh, startQueue, handleText } from './store.js'
import { initMitthu } from './assistant/mitthu.js'
import MicOrb from './components/MicOrb.vue'
import ReadBack from './components/ReadBack.vue'
import MitthuBar from './components/MitthuBar.vue'

const router = useRouter()
initMitthu(router)
const typed = ref('')
const TABS = [['khata', 'Khata'], ['stock', 'Stock'], ['audit', 'Audit'], ['report', 'Report']]
const send = () => { handleText(typed.value); typed.value = '' }

onMounted(async () => { await loadStatus(); await refresh(); startQueue() })
</script>

<template>
  <header class="top">
    <h1>VyapaarVaani</h1>
    <div class="pills">
      <span v-if="store.queued" class="pill queued">{{ store.queued }} saved, net ka intezaar</span>
      <span class="pill">{{ store.status.wispr_configured ? 'Wispr Flow voice ON' : 'Voice key not set (type or browser mic)' }}</span>
    </div>
  </header>
  <main class="shell">
    <MitthuBar />
    <div class="card">
      <MicOrb />
      <div class="row" style="margin-top: 10px">
        <input type="text" v-model="typed" placeholder="Ya yahan type karein..." @keydown.enter="send">
        <button class="btn" @click="send">Bhejo</button>
      </div>
      <div class="chips"><span class="chip" v-for="e in EXAMPLES" :key="e" @click="handleText(e)">{{ e }}</span></div>
    </div>
    <ReadBack />
    <router-view v-slot="{ Component }"><Transition name="fade" mode="out-in"><component :is="Component" /></Transition></router-view>
  </main>
  <nav class="tabs">
    <router-link v-for="[n, label] in TABS" :key="n" :to="{ name: n }">{{ label }}</router-link>
  </nav>
</template>

<style scoped>
.top { background: var(--ink); color: #fff; padding: 12px 16px; display: flex; justify-content: space-between; align-items: center; position: sticky; top: 0; z-index: 5; }
h1 { font-size: 20px; margin: 0; letter-spacing: .02em; }
.pills { display: flex; gap: 6px; flex-wrap: wrap; justify-content: flex-end; }
.pill { font-size: 12px; background: #ffffff33; padding: 4px 10px; border-radius: 99px; }
.pill.queued { background: var(--saffron); color: var(--ink); font-weight: 700; }
.tabs { position: fixed; bottom: 0; left: 0; right: 0; display: flex; background: #fff; border-top: 1px solid var(--line); padding-bottom: env(safe-area-inset-bottom); z-index: 5; }
.tabs a { flex: 1; text-align: center; padding: 15px 4px; text-decoration: none; color: var(--muted); font-size: 16px; }
.tabs a.router-link-exact-active { color: var(--ink); font-weight: 700; box-shadow: inset 0 3px 0 var(--saffron); }
</style>
