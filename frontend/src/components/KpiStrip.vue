<script setup>
// The shop's headline numbers as type. Each one opens the screen that explains it.
import { computed } from 'vue'
import { store } from '../store.js'
import { rupee } from '../api.js'

const total = computed(() => store.data.dues.reduce((s, d) => s + d.due, 0))
const old = computed(() => store.data.dues.filter(d => d.oldest_days > 30).length)
const kpis = computed(() => [
  { to: 'khata', label: 'Kul baaki', value: rupee(total.value),
    sub: `${store.data.dues.length} customer` + (old.value ? ` · ${old.value} purane` : ''), bad: old.value > 0 },
  { to: 'stock', label: 'Kam stock', value: store.data.low.length,
    sub: store.data.low.slice(0, 2).join(', ') || 'Sab theek', bad: store.data.low.length > 0 },
  { to: 'stock', label: 'Jaldi expire', value: store.data.expiring.length,
    sub: store.data.expiring.slice(0, 2).join(', ') || '7 din mein kuch nahi', bad: store.data.expiring.length > 0 },
  { to: 'audit', label: 'Saved awaaz', value: store.queued,
    sub: store.queued ? 'Net aane par likhunga' : 'Sab likha gaya', bad: false, warn: store.queued > 0 }
])
</script>

<template>
  <nav class="kpis" aria-label="Dukaan ke number">
    <router-link v-for="k in kpis" :key="k.label" :to="{ name: k.to }" class="kpi" :class="{ bad: k.bad, warn: k.warn }">
      <span class="label">{{ k.label }}</span>
      <span class="value num">{{ k.value }}</span>
      <span class="sub">{{ k.sub }}</span>
    </router-link>
  </nav>
</template>

<style scoped>
.kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); background: var(--surface); border: 1px solid var(--line);
  border-radius: var(--radius); overflow: hidden; }
.kpi { display: flex; flex-direction: column; gap: 2px; padding: 12px 14px; text-decoration: none; color: inherit;
  border-left: 1px solid var(--rule); min-width: 0; }
.kpi:first-child { border-left: 0; }
.kpi:hover { background: var(--hue-50); }
.label { font-size: 12.5px; color: var(--muted); font-weight: 600; }
.value { font-size: 24px; font-weight: 800; color: var(--ink); line-height: 1.15; }
.sub { font-size: 12.5px; color: var(--muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.kpi.bad .sub { color: var(--bad); }
.kpi.warn .value { color: var(--hue-700); }
@media (max-width: 560px) {
  .kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .kpi:nth-child(3) { border-left: 0; }
  .kpi:nth-child(n+3) { border-top: 1px solid var(--rule); }
  .value { font-size: 21px; }
}
</style>
