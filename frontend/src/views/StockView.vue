<script setup>
import { ref, watch } from 'vue'
import { api, rupee } from '../api.js'
import { store } from '../store.js'

const reorder = ref([])
const failed = ref(false)
async function load() {
  try { reorder.value = await api('/api/reorder'); failed.value = false } catch { failed.value = true }
}
watch(() => store.version, load, { immediate: true })  // refresh after every saved entry

const low = i => i.stock <= i.min_stock
const expiring = i => store.data.expiring.includes(i.name)
// The bar shows stock against twice the minimum, with the minimum marked.
const pct = i => `${Math.max(0, Math.min(100, (i.stock / Math.max(1, i.min_stock * 2)) * 100))}%`
const fmtDate = d => new Date(d + 'T00:00').toLocaleDateString('en-IN', { day: 'numeric', month: 'short' })
</script>

<template>
  <section class="card">
    <div class="card-head">
      <h2>Kya mangwana hai</h2>
      <span class="muted">7 din ki bikri ke hisaab se</span>
    </div>
    <ul v-if="reorder.length" class="rows">
      <li v-for="r in reorder" :key="r.item_id">
        <span class="row-main">
          <span class="row-title">{{ r.name }}</span>
          <span class="row-sub">Bacha {{ r.stock }} {{ r.unit }} · {{ r.days_left != null ? `${r.days_left} din ka` : 'bikri nahi hui' }}</span>
        </span>
        <span class="row-amt">{{ r.suggest_qty }} {{ r.unit }}</span>
      </li>
    </ul>
    <p v-else-if="failed" class="empty">Net aane par dikhaunga.</p>
    <p v-else class="empty">Abhi kuch mangwane ki zaroorat nahi.</p>
  </section>

  <section class="card">
    <div class="card-head">
      <h2>Stock</h2>
      <span class="muted">{{ store.data.items.length }} saaman</span>
    </div>
    <ul class="rows">
      <li v-for="i in store.data.items" :key="i.id">
        <span class="row-main">
          <span class="row-title">{{ i.name }} <span class="muted price">{{ rupee(i.price) }}/{{ i.unit }}</span></span>
          <span class="bar-line">
            <span class="track meter" :class="{ bad: low(i) }"><i :style="{ width: pct(i) }"></i><b class="min" aria-hidden="true"></b></span>
            <span class="row-sub num">{{ i.stock }} / kam se kam {{ i.min_stock }} {{ i.unit }}</span>
          </span>
        </span>
        <span class="flags">
          <span v-if="i.stock <= 0" class="tag bad">Khatam</span>
          <span v-else-if="low(i)" class="tag bad">Kam hai</span>
          <span v-if="expiring(i)" class="tag warn">Expiry {{ fmtDate(i.expiry) }}</span>
        </span>
      </li>
    </ul>
  </section>
</template>

<style scoped>
.price { font-weight: 400; font-size: 13px; }
.bar-line { display: flex; align-items: center; gap: 10px; margin-top: 6px; }
.meter { width: 120px; flex: none; height: 8px; overflow: visible; }
.meter > i { border-radius: 99px; }
.min { position: absolute; left: 50%; top: -3px; width: 2px; height: 14px; background: var(--muted); border-radius: 1px; }
.bar-line .row-sub { margin: 0; }
.flags { display: flex; flex-direction: column; align-items: flex-end; gap: 4px; }
@media (max-width: 420px) { .meter { width: 84px; } }
</style>
