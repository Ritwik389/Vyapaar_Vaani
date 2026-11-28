<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { api } from './api.js'
import { store, EXAMPLES, loadStatus, refresh, startQueue, handleText } from './store.js'
import { initMitthu } from './assistant/mitthu.js'
import { net, saveSnapshot, loadSnapshot } from './ui.js'
import MicOrb from './components/MicOrb.vue'
import ReadBack from './components/ReadBack.vue'
import MitthuBar from './components/MitthuBar.vue'
import KpiStrip from './components/KpiStrip.vue'
import Icon from './components/Icon.vue'

const router = useRouter()
initMitthu(router)
// On a phone the screens sit below the voice panel: bring the chosen screen into view.
router.afterEach((to, from) => {
  if (from.matched.length && window.innerWidth < 960) {
    requestAnimationFrame(() => document.getElementById('screen')?.scrollIntoView({ behavior: 'smooth', block: 'start' }))
  }
})
const typed = ref('')
const stale = ref(false)  // showing the last saved copy because the server could not be reached
const TABS = [['khata', 'Khata', 'khata'], ['stock', 'Stock', 'stock'], ['audit', 'Audit', 'audit'], ['report', 'Report', 'report']]
const send = () => { if (typed.value.trim()) { handleText(typed.value); typed.value = '' } }

async function load() {
  try {
    await loadStatus(); await refresh()
    stale.value = false
  } catch {
    const snap = loadSnapshot()  // opened with no connection: show the last copy instead of an empty shop
    if (snap) { store.status = snap.status || {}; store.data = snap.data; store.version++ }
    stale.value = true
  }
}
watch(() => store.version, () => { if (!stale.value) saveSnapshot(store.status, store.data) })
// Coming back to the tab (for example after the customer confirmed on WhatsApp) shows fresh numbers.
const onVisible = () => { if (!document.hidden) load() }

async function resetDemo() {
  if (!window.confirm('Demo dukaan ko shuru se load karein? Abhi ki saari entries hat jayengi.')) return
  await api('/api/demo/reset', {}); await load()
}

onMounted(async () => {
  await load()
  startQueue()
  document.addEventListener('visibilitychange', onVisible)
  window.addEventListener('online', load)
})
</script>

<template>
  <a class="skip" href="#screen">Seedha screen par jaayein</a>
  <header class="top">
    <div class="brand">
      <svg class="mark" viewBox="0 0 32 32" width="32" height="32" aria-hidden="true">
        <path d="M6 5h20a3 3 0 0 1 3 3v12a3 3 0 0 1-3 3H14l-6 5v-5H6a3 3 0 0 1-3-3V8a3 3 0 0 1 3-3z" fill="#f59e0b" />
        <path d="M11 10h10M11 14h10M17 10c0 4-2.5 5.5-5.5 5.5L18 21" stroke="#1f2a5a" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round" />
      </svg>
      <div>
        <p class="name" translate="no">VyapaarVaani</p>
        <p class="shop">{{ store.status.shop || 'Dukaan' }}</p>
      </div>
    </div>
    <div class="status">
      <span class="pill" :class="{ off: !net.online || stale }">
        <Icon :name="net.online && !stale ? 'wifi' : 'offline'" :size="14" />{{ net.online && !stale ? 'Online' : 'Offline' }}
      </span>
      <span class="pill" :title="store.status.wispr_configured ? 'Awaaz Wispr Flow se likhi jaati hai' : 'Wispr Flow key set nahi; browser ka mic chalega'">
        <Icon name="mic" :size="14" />{{ store.status.wispr_configured ? 'Wispr Flow' : 'Browser mic' }}
      </span>
      <span v-if="store.queued" class="pill queued">{{ store.queued }} saved</span>
    </div>
  </header>

  <p v-if="stale" class="banner" role="status">Server se jud nahi paaya. Pichla data dikh raha hai. Jo bolenge, save ho jayega.</p>

  <div class="layout">
    <aside class="voice" aria-label="Bolo aur likho">
      <section class="card speak">
        <h1 class="ask">Bolo, main likh lunga</h1>
        <MicOrb />
        <form class="field" @submit.prevent="send">
          <label class="sr-only" for="entry">Entry type karein</label>
          <input id="entry" name="entry" type="text" v-model="typed" placeholder="Ya type karein: Sharma ji ka 500 udhari…" autocomplete="off" enterkeyhint="send">
          <button class="btn" type="submit">Bhejo</button>
        </form>
        <div class="chips try">
          <button v-for="e in EXAMPLES" :key="e" class="chip" type="button" @click="handleText(e)">{{ e }}</button>
        </div>
        <ReadBack />
      </section>
      <MitthuBar />
    </aside>

    <main id="screen" class="screens" tabindex="-1">
      <KpiStrip />
      <nav class="tabs" aria-label="Screens">
        <router-link v-for="[n, label, icon] in TABS" :key="n" :to="{ name: n }" class="tab">
          <Icon :name="icon" :size="20" /><span>{{ label }}</span>
        </router-link>
      </nav>
      <router-view v-slot="{ Component }">
        <Transition name="fade" mode="out-in"><div :key="$route.fullPath"><component :is="Component" /></div></Transition>
      </router-view>
      <footer class="foot">
        <span>Har number dukaan ke apne hisaab se. Koi entry “haan” ke bina nahi likhi jaati.</span>
        <button v-if="store.status.demo_mode" class="link-btn" @click="resetDemo"><Icon name="refresh" :size="14" /> Demo data reset</button>
      </footer>
    </main>
  </div>
</template>

<style scoped>
.skip { position: absolute; left: -999px; top: 8px; z-index: 20; padding: 10px 14px; background: var(--surface); border-radius: 10px; }
.skip:focus { left: 12px; }
.top { position: sticky; top: 0; z-index: 10; display: flex; align-items: center; justify-content: space-between; gap: 12px;
  min-height: 60px; padding: 10px 20px; background: var(--ink); color: #fff; padding-top: max(10px, env(safe-area-inset-top)); }
.brand { display: flex; align-items: center; gap: 10px; min-width: 0; }
.mark { flex: none; }
.name { font-weight: 800; font-size: 18px; letter-spacing: .01em; }
.shop { font-size: 12.5px; opacity: .75; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.status { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 6px; }
.pill { display: inline-flex; align-items: center; gap: 5px; height: 26px; padding: 0 10px; border-radius: 99px; font-size: 12.5px;
  font-weight: 600; background: rgba(255, 255, 255, .12); color: #fff; white-space: nowrap; }
.pill.off { background: #fff; color: var(--bad); }
.pill.queued { background: var(--hue); color: var(--ink); }
.banner { margin: 0; padding: 10px 20px; background: var(--hue-100); color: var(--hue-700); font-size: 14px; font-weight: 600; }

.layout { max-width: 1240px; margin: 0 auto; padding: 16px 16px 96px; display: grid; gap: 16px; }
.voice { display: flex; flex-direction: column; gap: 12px; min-width: 0; }
.speak { display: flex; flex-direction: column; gap: 14px; }
.ask { font-size: 20px; font-weight: 800; text-align: center; }
.try { justify-content: center; }
.screens { display: flex; flex-direction: column; gap: 12px; min-width: 0; outline: none; scroll-margin-top: 72px; }

/* Phone: tabs pinned to the bottom, thumb reach */
.tabs { position: fixed; z-index: 10; left: 0; right: 0; bottom: 0; display: flex; background: var(--surface);
  border-top: 1px solid var(--line); padding-bottom: env(safe-area-inset-bottom); }
.tab { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px; min-height: 60px;
  text-decoration: none; color: var(--muted); font-size: 12.5px; font-weight: 600; }
.tab:hover { color: var(--ink); }
.tab.router-link-active { color: var(--ink); }
.tab.router-link-active::before { content: ""; position: absolute; top: 0; width: 36px; height: 3px; border-radius: 0 0 3px 3px; background: var(--hue); }
.tab { position: relative; }
.foot { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; padding: 6px 2px; font-size: 12.5px; color: var(--muted); }

/* Desktop: voice panel on the left stays in view, screens on the right, tabs move to the top */
@media (min-width: 960px) {
  .layout { grid-template-columns: 400px minmax(0, 1fr); align-items: start; padding: 20px 24px 40px; gap: 20px; }
  .voice { position: sticky; top: 80px; max-height: calc(100vh - 96px); overflow-y: auto; padding-bottom: 4px; }
  .tabs { position: static; border: 1px solid var(--line); border-radius: var(--radius); padding: 4px; gap: 4px; }
  .tab { flex-direction: row; gap: 8px; min-height: 44px; border-radius: 12px; font-size: 15px; }
  .tab.router-link-active { background: var(--hue-100); color: var(--ink); }
  .tab.router-link-active::before { display: none; }
}
@media (max-width: 480px) { .top { padding-left: 16px; padding-right: 16px; } .status .pill:nth-child(2) { display: none; } }
</style>
