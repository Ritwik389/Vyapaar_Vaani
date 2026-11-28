<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api.js'

const rows = ref([])
onMounted(async () => { rows.value = await api('/api/audit') })
</script>

<template>
  <div class="card">
    <h3>Kisne kya badla</h3>
    <table>
      <tr v-for="a in rows" :key="a.id">
        <td class="muted">{{ a.ts.replace('T', ' ') }}</td><td>{{ a.actor }}</td><td>{{ a.action }}</td><td>{{ a.detail }}</td>
      </tr>
    </table>
  </div>
</template>
