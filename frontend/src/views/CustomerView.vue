<script setup>
import { ref, watch, computed } from 'vue'
import { useRouter } from 'vue-router'
import { api, rupee } from '../api.js'
import { store, show } from '../store.js'
import { tint, initial, KIND, ago } from '../ui.js'
import Icon from '../components/Icon.vue'

const props = defineProps({ id: String })
const router = useRouter()
const trust = ref(null)
const cust = computed(() => store.data.customers.find(c => String(c.id) === props.id))
const due = computed(() => store.data.dues.find(d => String(d.customer_id) === props.id))
const entries = computed(() => store.data.recent.filter(t => String(t.customer_id) === props.id))

async function load() {
  try { trust.value = await api(`/api/trust/${props.id}`) } catch { trust.value = null }
}
watch(() => [props.id, store.version], load, { immediate: true })

const C = 2 * Math.PI * 34  // trust ring circumference
async function remind() {
  try { window.open((await api(`/api/reminder/${props.id}`)).wa_link, '_blank', 'noopener') }
  catch (err) { show(err.message) }
}
</script>

<template>
  <section class="card" v-if="cust">
    <button class="link-btn back" @click="router.back()"><Icon name="back" :size="16" /> Wapas</button>
    <div class="head">
      <span class="avatar big" :style="{ background: tint(cust.name) }" aria-hidden="true">{{ initial(cust.name) }}</span>
      <div>
        <h2 class="name">{{ cust.name }}</h2>
        <p class="muted">{{ due ? `${due.oldest_days} din se baaki` : 'Kuch baaki nahi' }}</p>
      </div>
      <div class="due">
        <span class="label">Baaki</span>
        <span class="amt num" :class="{ late: due && due.oldest_days > 30 }">{{ rupee(due ? due.due : 0) }}</span>
      </div>
    </div>

    <div v-if="trust" class="trust">
      <svg viewBox="0 0 80 80" width="88" height="88" role="img" :aria-label="`Bharosa score ${trust.score} mein se 100`">
        <circle cx="40" cy="40" r="34" fill="none" stroke="var(--rule)" stroke-width="8" />
        <circle cx="40" cy="40" r="34" fill="none" stroke="var(--hue)" stroke-width="8" stroke-linecap="round"
                :stroke-dasharray="`${(trust.score / 100) * C} ${C}`" transform="rotate(-90 40 40)" />
        <text x="40" y="45" text-anchor="middle" font-size="20" font-weight="800" fill="var(--ink)">{{ trust.score }}</text>
      </svg>
      <div>
        <h3>Bharosa score</h3>
        <p class="muted small">Andaza hai, faisla aapka. Suggested limit <b class="num">{{ rupee(trust.limit) }}</b></p>
        <ul class="reasons"><li v-for="x in trust.reasons" :key="x">{{ x }}</li></ul>
      </div>
    </div>

    <div class="actions">
      <button class="btn wa" :disabled="!due" @click="remind"><Icon name="whatsapp" /> Yaad dilao</button>
      <a class="btn ghost" :href="`/statement/${props.id}`" target="_blank" rel="noopener"><Icon name="doc" /> Statement</a>
    </div>
  </section>

  <section class="card" v-if="cust">
    <div class="card-head"><h2>Haal ki entries</h2></div>
    <ul v-if="entries.length" class="rows">
      <li v-for="t in entries" :key="t.id">
        <span class="tag" :class="t.kind">{{ KIND[t.kind] }}</span>
        <span class="row-main"><span class="row-sub">{{ ago(t.ts) }}{{ t.cust_confirmed ? ' · customer ne maana' : '' }}{{ t.voided ? ' · cancel' : '' }}</span></span>
        <span class="row-amt">{{ rupee(t.amount) }}</span>
      </li>
    </ul>
    <p v-else class="empty">Haal mein koi entry nahi. Poora hisaab statement mein hai.</p>
  </section>
  <p v-if="!cust" class="card empty">Yeh customer nahi mila.</p>
</template>

<style scoped>
.back { display: inline-flex; align-items: center; gap: 4px; margin: -6px 0 6px -4px; }
.head { display: flex; align-items: center; gap: 14px; }
.avatar.big { width: 56px; height: 56px; font-size: 22px; }
.name { font-size: 22px; }
.due { margin-left: auto; text-align: right; display: flex; flex-direction: column; }
.label { font-size: 13px; color: var(--muted); font-weight: 600; }
.amt { font-size: 28px; font-weight: 800; color: var(--ink); }
.amt.late { color: var(--bad); }
.trust { display: flex; gap: 14px; align-items: center; margin: 16px 0; padding: 12px; border: 1px solid var(--rule); border-radius: 12px; }
.reasons { margin: 6px 0 0; padding-left: 18px; font-size: 14px; color: var(--text); }
.actions { display: flex; flex-wrap: wrap; gap: 10px; }
@media (max-width: 420px) { .head { flex-wrap: wrap; } .due { margin-left: 0; text-align: left; width: 100%; } }
</style>
