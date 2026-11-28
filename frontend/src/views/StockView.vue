<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api.js'
import { store } from '../store.js'

const reorder = ref([])
onMounted(async () => { reorder.value = await api('/api/reorder') })
</script>

<template>
  <div class="card">
    <h3>Stock</h3>
    <table>
      <tr><th>Saaman</th><th>Bacha</th><th>Kam se kam</th><th></th></tr>
      <tr v-for="i in store.data.items" :key="i.id">
        <td>{{ i.name }}</td><td>{{ i.stock }} {{ i.unit }}</td><td>{{ i.min_stock }}</td>
        <td class="warn">{{ i.stock <= i.min_stock ? 'kam hai' : '' }} {{ store.data.expiring.includes(i.name) ? 'jaldi expire' : '' }}</td>
      </tr>
    </table>
  </div>
  <div class="card">
    <h3>Kya mangwana hai</h3>
    <table v-if="reorder.length">
      <tr><th>Saaman</th><th>Mangwao</th><th>Kitne din ka bacha</th></tr>
      <tr v-for="r in reorder" :key="r.item_id">
        <td>{{ r.name }}</td><td>{{ r.suggest_qty }} {{ r.unit }}</td><td>{{ r.days_left ?? '—' }}</td>
      </tr>
    </table>
    <p v-else class="muted">Abhi kuch mangwane ki zaroorat nahi.</p>
    <p class="muted">Pichle 14 din ki bikri ki raftaar se 7 din ka stock, aur kam se kam stock tak.</p>
  </div>
</template>
