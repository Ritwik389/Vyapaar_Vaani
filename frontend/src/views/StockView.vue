<script setup>
import { ref, watch } from 'vue'
import { api, rupee } from '../api.js'
import { store } from '../store.js'
import { i18n, meta, t, unitName } from '../i18n.js'
import { itemName } from '../ui.js'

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
const fmtDate = d => new Date(d + 'T00:00').toLocaleDateString(meta().intl, { day: 'numeric', month: 'short' })
</script>

<template>
  <section class="card">
    <div class="card-head">
      <h2>{{ t('sk_reorder_title') }}</h2>
      <span class="muted">{{ t('sk_reorder_sub') }}</span>
    </div>
    <ul v-if="reorder.length" class="rows">
      <li v-for="r in reorder" :key="r.item_id">
        <span class="row-main">
          <span class="row-title">{{ itemName(r.name) }}</span>
          <span class="row-sub">{{ t('sk_left', { n: r.stock, unit: unitName(r.unit) }) }} · {{ r.days_left != null ? t('sk_days', { n: r.days_left }) : t('sk_no_sales') }}</span>
        </span>
        <span class="row-amt">{{ r.suggest_qty }} {{ unitName(r.unit) }}</span>
      </li>
    </ul>
    <p v-else-if="failed" class="empty">{{ t('sk_offline') }}</p>
    <p v-else class="empty">{{ t('sk_no_reorder') }}</p>
  </section>

  <section class="card">
    <div class="card-head">
      <h2>{{ t('sk_title') }}</h2>
      <span class="muted">{{ t('sk_count', { n: store.data.items.length }) }}</span>
    </div>
    <ul class="rows">
      <li v-for="i in store.data.items" :key="i.id">
        <span class="row-main">
          <span class="row-title">{{ itemName(i.name) }} <span class="muted price">{{ rupee(i.price) }}/{{ unitName(i.unit) }}</span></span>
          <span class="bar-line">
            <span class="track meter" :class="{ bad: low(i) }"><i :style="{ width: pct(i) }"></i><b class="min" aria-hidden="true"></b></span>
            <span class="row-sub num">{{ t('sk_min', { n: i.stock, min: i.min_stock, unit: unitName(i.unit) }) }}</span>
          </span>
        </span>
        <span class="flags">
          <span v-if="i.stock <= 0" class="tag bad">{{ t('sk_out') }}</span>
          <span v-else-if="low(i)" class="tag bad">{{ t('sk_low') }}</span>
          <span v-if="expiring(i)" class="tag warn">{{ t('sk_expiry', { date: fmtDate(i.expiry) }) }}</span>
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
