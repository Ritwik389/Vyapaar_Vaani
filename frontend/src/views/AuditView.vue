<script setup>
import { ref, watch } from 'vue'
import { api } from '../api.js'
import { store } from '../store.js'
import { actionLabel, auditDetail, clock } from '../ui.js'

const rows = ref([])
const failed = ref(false)
async function load() {
  try { rows.value = await api('/api/audit'); failed.value = false } catch { failed.value = true }
}
watch(() => store.version, load, { immediate: true })
const tone = a => (a === 'void' ? 'bad' : a === 'offline_entry' ? 'warn' : a === 'customer_confirmed' ? 'good' : '')
</script>

<template>
  <section class="card">
    <div class="card-head">
      <h2>Kisne kya badla</h2>
      <span class="muted">Kuch mitaya nahi jaata, sirf cancel</span>
    </div>
    <p v-if="failed" class="empty">Net aane par audit dikhaunga.</p>
    <p v-else-if="!rows.length" class="empty">Abhi koi badlav nahi. Pehli entry ke baad yahan dikhega.</p>
    <ol v-else class="timeline">
      <li v-for="a in rows" :key="a.id" :class="tone(a.action)">
        <span class="when num">{{ clock(a.ts) }}</span>
        <span class="what">
          <span class="line"><b>{{ actionLabel(a.action) }}</b>
            <span class="tag" :class="a.actor === 'customer' ? 'good' : ''">{{ a.actor === 'customer' ? 'Customer' : 'Dukaan' }}</span>
            <span class="muted ref">#{{ a.ref }}</span></span>
          <span class="detail">{{ auditDetail(a.detail) }}</span>
        </span>
      </li>
    </ol>
  </section>
</template>

<style scoped>
.timeline { list-style: none; margin: 0; padding: 0; }
.timeline li { display: grid; grid-template-columns: 112px 1fr; gap: 12px; padding: 11px 0 11px 12px; border-top: 1px solid var(--rule);
  border-left: 3px solid transparent; }
.timeline li:first-child { border-top: 0; }
.timeline li.bad { border-left-color: var(--bad); background: var(--bad-50); }
.timeline li.warn { border-left-color: var(--hue); background: var(--hue-50); }
.timeline li.good { border-left-color: var(--good); }
.when { font-size: 13px; color: var(--muted); padding-top: 1px; }
.line { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 8px; }
.ref { font-size: 12px; }
.detail { display: block; margin-top: 3px; font-size: 13px; color: var(--muted); overflow-wrap: anywhere; }
@media (max-width: 420px) { .timeline li { grid-template-columns: 1fr; gap: 2px; } }
</style>
