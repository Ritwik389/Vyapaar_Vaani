<script setup>
import { computed } from 'vue'
import { store, voidEntry, show } from '../store.js'
import { api, rupee } from '../api.js'
import { tint, initial, KIND, ago } from '../ui.js'
import Icon from '../components/Icon.vue'

const oldest = computed(() => store.data.dues[0] || null)  // dues come sorted oldest first
const ageWidth = d => `${Math.min(100, Math.round((d.oldest_days / 45) * 100))}%`
const ageClass = d => (d.oldest_days > 30 ? 'bad' : d.oldest_days > 14 ? 'hue' : '')

function title(t) {
  if (t.kind === 'udhari' || t.kind === 'payment') return t.customer || '—'
  return `${t.qty ? `${t.qty} ${t.unit || ''} ` : ''}${t.item || 'saaman'}`.replace(/\s+/g, ' ')
}
function sub(t) {
  const bits = [ago(t.ts)]
  if (t.kind === 'udhari' && t.item) bits.push(`${t.qty} ${t.unit || ''} ${t.item}`.replace(/\s+/g, ' '))
  if (t.kind === 'payment') bits.push(t.mode === 'upi' ? 'UPI' : 'cash')
  if (t.raw && t.raw !== 'demo data') bits.push(`“${t.raw}”`)
  return bits.join(' · ')
}

async function remind(d) {
  try { window.open((await api(`/api/reminder/${d.customer_id}`)).wa_link, '_blank', 'noopener') }
  catch (err) { show(err.message) }
}
async function cancel(t) {
  if (!window.confirm(`Yeh entry cancel karein? (${KIND[t.kind]}, ${rupee(t.amount)}) Audit mein likha rahega.`)) return
  try { await voidEntry(t.id) } catch (err) { show(err.message) }
}
</script>

<template>
  <section class="card">
    <div class="card-head">
      <h2>Kiska kitna baaki</h2>
      <span class="muted">sabse purana upar</span>
    </div>
    <div v-if="oldest" class="finding">
      <p><b>{{ oldest.name }}</b> ka <b class="num">{{ rupee(oldest.due) }}</b> sabse purana baaki hai, {{ oldest.oldest_days }} din se.</p>
      <button class="btn wa small" @click="remind(oldest)">Yaad dilao</button>
    </div>
    <ul v-if="store.data.dues.length" class="rows">
      <li v-for="d in store.data.dues" :key="d.customer_id">
        <router-link class="row-link due" :to="{ name: 'customer', params: { id: d.customer_id } }">
          <span class="avatar" :style="{ background: tint(d.name) }" aria-hidden="true">{{ initial(d.name) }}</span>
          <span class="row-main">
            <span class="row-title">{{ d.name }}</span>
            <span class="age"><span class="track" :class="ageClass(d)"><i :style="{ width: ageWidth(d) }"></i></span>
              <span class="row-sub" :class="{ late: d.oldest_days > 30 }">{{ d.oldest_days }} din</span></span>
          </span>
          <span class="row-amt">{{ rupee(d.due) }}</span>
        </router-link>
      </li>
    </ul>
    <p v-else class="empty">Kisi ka baaki nahi. Udhari bolte hi yahan dikhegi.</p>
  </section>

  <section class="card">
    <div class="card-head">
      <h2>Haal ki entries</h2>
      <router-link class="muted" :to="{ name: 'audit' }">Poora audit</router-link>
    </div>
    <ul v-if="store.data.recent.length" class="rows">
      <li v-for="t in store.data.recent.slice(0, 12)" :key="t.id" :class="{ voided: t.voided }">
        <span class="tag" :class="t.kind">{{ KIND[t.kind] }}</span>
        <span class="row-main">
          <span class="row-title"><span v-if="t.cust_confirmed" class="ok" title="Customer ne confirm kiya"><Icon name="check" :size="15" label="Customer ne confirm kiya" /></span>{{ title(t) }}</span>
          <span class="row-sub">{{ sub(t) }}</span>
        </span>
        <span class="row-amt" :class="{ in: t.kind === 'payment' }">{{ t.kind === 'payment' ? '+' : '' }}{{ rupee(t.amount) }}</span>
        <span v-if="t.voided" class="tag bad">Cancel</span>
        <button v-else class="cancel" @click="cancel(t)" :aria-label="`Entry ${t.id} cancel karein`">Cancel</button>
      </li>
    </ul>
    <p v-else class="empty">Abhi koi entry nahi.</p>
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
