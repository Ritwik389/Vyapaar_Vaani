<script setup>
import { store, voidEntry } from '../store.js'
import { rupee } from '../api.js'
</script>

<template>
  <div class="card">
    <h3>Kiska kitna baaki</h3>
    <table v-if="store.data.dues.length">
      <tr><th>Customer</th><th>Baaki</th><th>Kitne din se</th></tr>
      <tr v-for="d in store.data.dues" :key="d.customer_id">
        <td><router-link :to="{ name: 'customer', params: { id: d.customer_id } }">{{ d.name }}</router-link></td>
        <td>{{ rupee(d.due) }}</td>
        <td :class="{ warn: d.oldest_days > 30 }">{{ d.oldest_days }}</td>
      </tr>
    </table>
    <p v-else class="muted">Kisi ka baaki nahi.</p>
  </div>
  <div class="card">
    <h3>Recent entries</h3>
    <table>
      <tr v-for="t in store.data.recent.slice(0, 10)" :key="t.id">
        <td>{{ t.kind }}</td><td>{{ t.customer || t.item || '' }}</td><td>{{ rupee(t.amount) }}</td>
        <td>{{ t.cust_confirmed ? '✔ customer' : '' }}</td>
        <td><span v-if="t.voided" class="muted">cancelled</span><a v-else href="#" @click.prevent="voidEntry(t.id)">cancel</a></td>
      </tr>
    </table>
  </div>
</template>
