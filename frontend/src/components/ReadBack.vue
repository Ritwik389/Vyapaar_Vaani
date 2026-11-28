<script setup>
import { store, confirm, reject, nextSaved } from '../store.js'

// Lets the owner hear what they actually said before confirming an entry recorded offline.
const playSaved = () => new Audio('data:audio/wav;base64,' + store.queueItem.audio).play().catch(() => {})
</script>

<template>
  <Transition name="fade">
    <div v-if="store.reply" class="card rb">
      <div class="said" v-if="store.said">“{{ store.said }}”</div>
      <div class="text">{{ store.reply }}</div>
      <div v-if="store.warning" class="warnbox">{{ store.warning }}</div>
      <div v-if="store.confirming" class="row choice">
        <button class="big yes" @click="confirm">Haan, sahi</button>
        <button class="big no" @click="reject">Nahi</button>
      </div>
      <div v-if="store.after" class="after">
        <a class="btn wa" :href="store.after.wa" target="_blank" rel="noopener">WhatsApp par customer ko bhejo</a>
        <div class="muted">Customer confirm link: {{ store.after.url }}</div>
      </div>
      <div v-if="store.queueItem?.audio || (store.queued && !store.confirming && (store.queueItem || store.hold))" class="row saved">
        <button v-if="store.queueItem?.audio" class="btn ghost" @click="playSaved">▶ Apni awaaz suno</button>
        <button v-if="store.queued && !store.confirming && (store.queueItem || store.hold)" class="btn ghost" @click="nextSaved">Aage badho ({{ store.queued }})</button>
      </div>
    </div>
  </Transition>
</template>

<style scoped>
.rb { border-left: 6px solid var(--saffron); }
.said { color: var(--muted); font-size: 14px; margin-bottom: 4px; }
.text { font-size: 21px; line-height: 1.35; }
.warnbox { margin-top: 10px; padding: 10px 12px; background: var(--saffron-soft); border-radius: 12px; font-size: 15px; }
.choice { margin-top: 14px; }
.big { flex: 1; padding: 20px; font-size: 22px; border: 0; border-radius: 16px; color: #fff; }
.yes { background: var(--green); } .no { background: var(--red); }
.after { margin-top: 12px; }
.saved { margin-top: 12px; flex-wrap: wrap; }
</style>
