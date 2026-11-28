<script setup>
import { ref, watch, computed } from 'vue'
import { api, rupee } from '../api.js'
import { store, show } from '../store.js'

const props = defineProps({ id: String })
const trust = ref(null)
const cust = computed(() => store.data.customers.find(c => String(c.id) === props.id))
const due = computed(() => store.data.dues.find(d => String(d.customer_id) === props.id))

watch(() => props.id, async id => { trust.value = await api(`/api/trust/${id}`) }, { immediate: true })

async function remind() {
  try { window.open((await api(`/api/reminder/${props.id}`)).wa_link, '_blank', 'noopener') }
  catch (err) { show(err.message) }
}
</script>

<template>
  <div class="card" v-if="cust">
    <h3>{{ cust.name }}</h3>
    <p>Abhi baaki: <b>{{ rupee(due ? due.due : 0) }}</b>
      <span v-if="due" :class="{ warn: due.oldest_days > 30 }"> ({{ due.oldest_days }} din se)</span></p>
    <template v-if="trust">
      <div class="muted">Bharosa score (andaza, faisla aapka): {{ trust.score }}/100, suggested limit {{ rupee(trust.limit) }}</div>
      <div class="bar"><i :style="{ width: trust.score + '%' }"></i></div>
      <ul class="muted"><li v-for="r in trust.reasons" :key="r">{{ r }}</li></ul>
    </template>
    <div class="row">
      <button class="btn wa" :disabled="!due" @click="remind">Yaad dilao (WhatsApp)</button>
      <a class="btn ghost" :href="`/statement/${props.id}`" target="_blank" rel="noopener">Statement</a>
    </div>
  </div>
</template>
