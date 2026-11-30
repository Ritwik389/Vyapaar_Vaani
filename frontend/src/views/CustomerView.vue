<script setup>
import { ref, watch, computed } from 'vue'
import { useRouter } from 'vue-router'
import { api, rupee } from '../api.js'
import { store, show } from '../store.js'
import { tint, initial, kindLabel, ago, customerName } from '../ui.js'
import { i18n, t } from '../i18n.js'
import Icon from '../components/Icon.vue'

const props = defineProps({ id: String })
const router = useRouter()
const trust = ref(null)
const cust = computed(() => store.data.customers.find(c => String(c.id) === props.id))
const due = computed(() => store.data.dues.find(d => String(d.customer_id) === props.id))
const entries = computed(() => store.data.recent.filter(t => String(t.customer_id) === props.id))

async function load() {
  try { trust.value = await api(`/api/trust/${props.id}?lang=${i18n.lang}`) } catch { trust.value = null }
}
watch(() => [props.id, store.version, i18n.lang], load, { immediate: true })

const C = 2 * Math.PI * 34  // trust ring circumference
async function remind() {
  try { window.open((await api(`/api/reminder/${props.id}?lang=${i18n.lang}`)).wa_link, '_blank', 'noopener') }
  catch (err) { show(err.message) }
}
</script>

<template>
  <section class="card" v-if="cust">
    <button class="link-btn back" @click="router.back()"><Icon name="back" :size="16" /> {{ t('cu_back') }}</button>
    <div class="head">
      <span class="avatar big" :style="{ background: tint(cust.name) }" aria-hidden="true">{{ initial(customerName(cust.id, cust.name)) }}</span>
      <div>
        <h2 class="name">{{ customerName(cust.id, cust.name) }}</h2>
        <p class="muted">{{ due ? t('cu_since', { n: due.oldest_days }) : t('cu_nothing') }}</p>
      </div>
      <div class="due">
        <span class="label">{{ t('cu_due') }}</span>
        <span class="amt num" :class="{ late: due && due.oldest_days > 30 }">{{ rupee(due ? due.due : 0) }}</span>
      </div>
    </div>

    <div v-if="trust" class="trust">
      <svg viewBox="0 0 80 80" width="88" height="88" role="img" :aria-label="t('cu_trust_aria', { n: trust.score })">
        <circle cx="40" cy="40" r="34" fill="none" stroke="var(--rule)" stroke-width="8" />
        <circle cx="40" cy="40" r="34" fill="none" stroke="var(--hue)" stroke-width="8" stroke-linecap="round"
                :stroke-dasharray="`${(trust.score / 100) * C} ${C}`" transform="rotate(-90 40 40)" />
        <text x="40" y="45" text-anchor="middle" font-size="20" font-weight="800" fill="var(--ink)">{{ trust.score }}</text>
      </svg>
      <div>
        <h3>{{ t('cu_trust') }}</h3>
        <p class="muted small">{{ t('cu_trust_note') }} <b class="num">{{ rupee(trust.limit) }}</b></p>
        <ul class="reasons"><li v-for="x in trust.reasons" :key="x">{{ x }}</li></ul>
      </div>
    </div>

    <div class="actions">
      <button class="btn wa" :disabled="!due" @click="remind"><Icon name="whatsapp" /> {{ t('cu_remind') }}</button>
      <a class="btn ghost" :href="`${cust.statement}?lang=${i18n.lang}`" target="_blank" rel="noopener"><Icon name="doc" /> {{ t('cu_statement') }}</a>
    </div>
  </section>

  <section class="card" v-if="cust">
    <div class="card-head"><h2>{{ t('cu_recent') }}</h2></div>
    <ul v-if="entries.length" class="rows">
      <li v-for="e in entries" :key="e.id">
        <span class="tag" :class="e.kind">{{ kindLabel(e.kind) }}</span>
        <span class="row-main"><span class="row-sub">{{ ago(e.ts) }}{{ e.cust_confirmed ? ` · ${t('cu_agreed')}` : '' }}{{ e.voided ? ` · ${t('cu_cancelled')}` : '' }}</span></span>
        <span class="row-amt">{{ rupee(e.amount) }}</span>
      </li>
    </ul>
    <p v-else class="empty">{{ t('cu_empty') }}</p>
  </section>
  <p v-if="!cust" class="card empty">{{ t('cu_not_found') }}</p>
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
