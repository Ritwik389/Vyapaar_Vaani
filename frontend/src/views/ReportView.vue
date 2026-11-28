<script setup>
import { ref, onMounted } from 'vue'
import { api, rupee } from '../api.js'
import { speak } from '../speech.js'

const r = ref(null)
const diff = v => (v > 0 ? '+' : '') + v
onMounted(async () => { r.value = await api('/api/report') })
</script>

<template>
  <div class="card" v-if="r">
    <h3>Hisaab report</h3>
    <button class="btn" @click="speak(r.speak)">Hisaab sunao 🔊</button>
    <table>
      <tr><td>Kul baaki</td><td>{{ rupee(r.outstanding) }}</td><td class="muted">baseline se {{ diff(r.change.outstanding) }}</td></tr>
      <tr><td>30+ din purana</td><td>{{ rupee(r.aged_30_plus) }}</td><td class="muted">baseline se {{ diff(r.change.aged_30_plus) }}</td></tr>
      <tr><td>Wasooli mein average din</td><td>{{ r.avg_days_to_collect ?? 'n/a' }}</td><td></td></tr>
      <tr><td>Customer ne confirm kiya</td><td>{{ r.udhari_confirmed_pct ?? 'n/a' }}%</td><td></td></tr>
      <tr><td>UPI se aaye paise</td><td>{{ r.upi_payment_pct ?? 'n/a' }}%</td><td></td></tr>
      <tr><td>Kam stock</td><td colspan="2">{{ r.low_stock.join(', ') || 'koi nahi' }}</td></tr>
      <tr><td>Jaldi expire</td><td colspan="2">{{ r.expiring.join(', ') || 'koi nahi' }}</td></tr>
      <tr><td>Cancelled entries (30 din)</td><td>{{ r.voided_30d }}</td><td></td></tr>
    </table>
  </div>
</template>
