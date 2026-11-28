<script setup>
import { ref, watch, computed } from 'vue'
import { api, rupee } from '../api.js'
import { store } from '../store.js'
import { speak } from '../speech.js'
import Icon from '../components/Icon.vue'

const r = ref(null)
const failed = ref(false)
async function load() {
  try { r.value = await api('/api/report'); failed.value = false } catch { failed.value = true }
}
watch(() => store.version, load, { immediate: true })

// A change is good when dues go down. Colour says good or bad, the sign says up or down.
const change = (v, money = true) => (v === 0 ? 'baseline jaisa' : `${v > 0 ? '+' : '−'}${money ? rupee(Math.abs(v)) : Math.abs(v)} baseline se`)
const tone = v => (v < 0 ? 'good' : v > 0 ? 'bad' : '')
const pct = v => (v == null ? '—' : `${v}%`)
const topMax = computed(() => Math.max(1, ...(r.value?.top_selling || []).map(t => t.qty)))
</script>

<template>
  <section v-if="r" class="card">
    <div class="card-head">
      <h2>Hisaab</h2>
      <button class="btn small" @click="speak(r.speak)"><Icon name="speaker" :size="18" /> Hisaab sunao</button>
    </div>
    <p class="lead">{{ r.speak }}</p>
    <div class="hero">
      <div>
        <span class="label">Kul baaki</span>
        <span class="big num">{{ rupee(r.outstanding) }}</span>
        <span class="delta" :class="tone(r.change.outstanding)">{{ change(r.change.outstanding) }}</span>
      </div>
      <div>
        <span class="label">30 din se purana</span>
        <span class="big num">{{ rupee(r.aged_30_plus) }}</span>
        <span class="delta" :class="tone(r.change.aged_30_plus)">{{ change(r.change.aged_30_plus) }}</span>
      </div>
    </div>
    <dl class="grid">
      <div><dt>Baaki wale customer</dt><dd class="num">{{ r.customers_owing }}</dd></div>
      <div><dt>Wasooli mein average</dt><dd class="num">{{ r.avg_days_to_collect == null ? '—' : `${r.avg_days_to_collect} din` }}</dd></div>
      <div><dt>Customer ne confirm kiya</dt><dd class="num">{{ pct(r.udhari_confirmed_pct) }}</dd></div>
      <div><dt>UPI se aaye paise</dt><dd class="num">{{ pct(r.upi_payment_pct) }}</dd></div>
      <div><dt>Cancel (30 din)</dt><dd class="num">{{ r.voided_30d }}</dd></div>
      <div><dt>Kam stock</dt><dd class="num">{{ r.low_stock.length }}</dd></div>
    </dl>
  </section>
  <section v-if="r" class="card">
    <div class="card-head"><h2>Is hafte sabse zyada bika</h2><span class="muted">bikri + udhari</span></div>
    <ul v-if="r.top_selling.length" class="rows">
      <li v-for="t in r.top_selling" :key="t.name">
        <span class="row-main">
          <span class="row-title">{{ t.name }}</span>
          <span class="track hue sell"><i :style="{ width: `${(t.qty / topMax) * 100}%` }"></i></span>
        </span>
        <span class="row-amt">{{ t.qty }} {{ t.unit }}</span>
      </li>
    </ul>
    <p v-else class="empty">Is hafte koi bikri nahi.</p>
  </section>
  <section v-if="r" class="card">
    <div class="card-head"><h2>Dhyan dena hai</h2></div>
    <ul class="rows">
      <li><span class="row-main"><span class="row-title">Kam stock</span><span class="row-sub">{{ r.low_stock.join(', ') || 'koi nahi' }}</span></span></li>
      <li><span class="row-main"><span class="row-title">Khatam</span><span class="row-sub">{{ r.out_of_stock.join(', ') || 'koi nahi' }}</span></span></li>
      <li><span class="row-main"><span class="row-title">7 din mein expire</span><span class="row-sub">{{ r.expiring.join(', ') || 'koi nahi' }}</span></span></li>
    </ul>
  </section>
  <p v-if="!r && failed" class="card empty">Net aane par report dikhaunga.</p>
  <p v-if="!r && !failed" class="card empty">Report ban rahi hai…</p>
</template>

<style scoped>
.lead { font-size: 15px; color: var(--muted); margin-bottom: 14px; }
.hero { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 14px; }
.hero > div { display: flex; flex-direction: column; gap: 2px; padding: 14px; border: 1px solid var(--rule); border-radius: 12px; }
.label, dt { font-size: 13px; color: var(--muted); font-weight: 600; }
.big { font-size: 30px; font-weight: 800; color: var(--ink); line-height: 1.15; }
.delta { font-size: 13px; color: var(--muted); }
.delta.good { color: var(--good); } .delta.bad { color: var(--bad); }
.grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0; margin: 0; border-top: 1px solid var(--rule); }
.grid > div { padding: 12px 0; border-bottom: 1px solid var(--rule); }
dd { margin: 2px 0 0; font-size: 20px; font-weight: 700; color: var(--ink); }
.sell { margin-top: 7px; max-width: 260px; }
@media (max-width: 520px) { .grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } .big { font-size: 25px; } .hero { grid-template-columns: 1fr; } }
</style>
