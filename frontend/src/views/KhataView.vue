<script setup>
import { computed } from 'vue'
import { store, voidEntry, show } from '../store.js'
import { api, rupee } from '../api.js'
import { tint, initial, kindLabel, ago, customerName, itemName } from '../ui.js'
import { i18n, t, tAround, unitName } from '../i18n.js'
import Icon from '../components/Icon.vue'

const oldest = computed(() => store.data.dues[0] || null)  // dues come sorted oldest first
const ageWidth = d => `${Math.min(100, Math.round((d.oldest_days / 45) * 100))}%`
const ageClass = d => (d.oldest_days > 30 ? 'bad' : d.oldest_days > 14 ? 'hue' : '')

function title(e) {
  if (e.kind === 'udhari' || e.kind === 'payment') return e.customer ? customerName(e.customer_id, e.customer) : '—'
  return `${e.qty ? `${e.qty} ${unitName(e.unit)} ` : ''}${e.item ? itemName(e.item) : t('kh_goods')}`.replace(/\s+/g, ' ')
}
function sub(e) {
  const bits = [ago(e.ts)]
  if (e.kind === 'udhari' && e.item) bits.push(`${e.qty} ${unitName(e.unit)} ${itemName(e.item)}`.replace(/\s+/g, ' '))
  if (e.kind === 'payment') bits.push(e.mode === 'upi' ? t('mode_upi') : t('mode_cash'))
  if (e.raw && e.raw !== 'demo data') bits.push(`“${e.raw}”`)
  return bits.join(' · ')
}

async function remind(d) {
  try { window.open((await api(`/api/reminder/${d.customer_id}?lang=${i18n.lang}`)).wa_link, '_blank', 'noopener') }
  catch (err) { show(err.message) }
}
async function cancel(e) {
  if (!window.confirm(t('kh_cancel_confirm', { kind: kindLabel(e.kind), amt: rupee(e.amount) }))) return
  try { await voidEntry(e.id) } catch (err) { show(err.message) }
}
</script>

<template>
  <section class="card">
    <div class="card-head">
      <h2>{{ t('kh_title') }}</h2>
      <span class="muted">{{ t('kh_sub') }}</span>
    </div>
    <div v-if="oldest" class="finding">
      <p>{{ tAround('kh_finding', { amt: rupee(oldest.due), days: oldest.oldest_days }).before }}<b>{{ customerName(oldest.customer_id, oldest.name) }}</b>{{ tAround('kh_finding', { amt: rupee(oldest.due), days: oldest.oldest_days }).after }}</p>
      <button class="btn wa small" @click="remind(oldest)">{{ t('kh_remind') }}</button>
    </div>
    <ul v-if="store.data.dues.length" class="rows">
      <li v-for="d in store.data.dues" :key="d.customer_id">
        <router-link class="row-link due" :to="{ name: 'customer', params: { id: d.customer_id } }">
          <span class="avatar" :style="{ background: tint(d.name) }" aria-hidden="true">{{ initial(customerName(d.customer_id, d.name)) }}</span>
          <span class="row-main">
            <span class="row-title">{{ customerName(d.customer_id, d.name) }}</span>
            <span class="age"><span class="track" :class="ageClass(d)"><i :style="{ width: ageWidth(d) }"></i></span>
              <span class="row-sub" :class="{ late: d.oldest_days > 30 }">{{ t('kh_days', { n: d.oldest_days }) }}</span></span>
          </span>
          <span class="row-amt">{{ rupee(d.due) }}</span>
        </router-link>
      </li>
    </ul>
    <p v-else class="empty">{{ t('kh_empty') }}</p>
  </section>

  <section class="card">
    <div class="card-head">
      <h2>{{ t('kh_recent') }}</h2>
      <router-link class="muted" :to="{ name: 'audit' }">{{ t('kh_full_audit') }}</router-link>
    </div>
    <ul v-if="store.data.recent.length" class="rows">
      <li v-for="e in store.data.recent.slice(0, 12)" :key="e.id" :class="{ voided: e.voided }">
        <span class="tag" :class="e.kind">{{ kindLabel(e.kind) }}</span>
        <span class="row-main">
          <span class="row-title"><span v-if="e.cust_confirmed" class="ok" :title="t('kh_confirmed')"><Icon name="check" :size="15" :label="t('kh_confirmed')" /></span>{{ title(e) }}</span>
          <span class="row-sub">{{ sub(e) }}</span>
        </span>
        <span class="row-amt" :class="{ in: e.kind === 'payment' }">{{ e.kind === 'payment' ? '+' : '' }}{{ rupee(e.amount) }}</span>
        <span v-if="e.voided" class="tag bad">{{ t('kh_cancelled') }}</span>
        <button v-else class="cancel" @click="cancel(e)" :aria-label="t('kh_cancel_aria', { id: e.id })">{{ t('kh_cancel') }}</button>
      </li>
    </ul>
    <p v-else class="empty">{{ t('kh_empty_recent') }}</p>
  </section>
</template>

<style scoped>
.finding { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 12px 14px; margin-bottom: 6px;
  border-radius: 12px; background: var(--bad-50); color: var(--text); font-size: 15px; }
.finding b { color: var(--ink); }
.due { display: flex; align-items: center; gap: 12px; width: 100%; min-height: 44px; }
.age { display: flex; align-items: center; gap: 8px; margin-top: 5px; }
.age .track { width: 96px; flex: none; }
.age .row-sub { margin: 0; }
.late { color: var(--bad) !important; font-weight: 600; }
.ok { display: inline-flex; vertical-align: -2px; margin-right: 5px; color: var(--good); }
.row-amt.in { color: var(--good); }
.voided .row-title, .voided .row-amt { text-decoration: line-through; color: var(--faint); }
.cancel { min-height: 36px; padding: 0 10px; border: 1px solid var(--line); border-radius: 8px; background: var(--surface);
  color: var(--muted); font-size: 13px; }
.cancel:hover { color: var(--bad); border-color: var(--bad); }
.rows > li .tag { width: 78px; justify-content: center; flex: none; }
@media (max-width: 420px) { .rows > li .tag { width: auto; } .finding { flex-direction: column; align-items: stretch; } }
</style>
