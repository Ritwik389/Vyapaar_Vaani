<script setup>
import { computed } from 'vue'
import { store, confirm, reject, nextSaved } from '../store.js'
import Icon from './Icon.vue'

// Lets the owner hear what they actually said before confirming an entry recorded offline.
const playSaved = () => new Audio('data:audio/wav;base64,' + store.queueItem.audio).play().catch(() => {})
const showNext = computed(() => store.queued && !store.confirming && (store.queueItem || store.hold))
</script>

<template>
  <section class="rb" :class="{ asking: store.confirming, warned: store.warning }" aria-live="polite" aria-atomic="true">
    <template v-if="store.reply">
      <p v-if="store.said" class="said">“{{ store.said }}”</p>
      <p class="reply">{{ store.reply }}</p>
      <p v-if="store.warning" class="caution"><b>Dhyan:</b> {{ store.warning.replace(/^Dhyan:\s*/, '') }}</p>
      <div v-if="store.confirming" class="choice">
        <button class="big yes" @click="confirm"><Icon name="check" :size="26" /> Haan, sahi</button>
        <button class="big no" @click="reject"><Icon name="x" :size="24" /> Nahi</button>
      </div>
      <div v-if="store.after" class="after">
        <a class="btn wa" :href="store.after.wa" target="_blank" rel="noopener"><Icon name="whatsapp" /> Customer ko WhatsApp bhejo</a>
        <a class="link-btn" :href="store.after.url" target="_blank" rel="noopener">Customer ka confirm page dekho</a>
      </div>
      <div v-if="store.queueItem?.audio || showNext" class="saved">
        <button v-if="store.queueItem?.audio" class="btn ghost small" @click="playSaved"><Icon name="play" :size="16" /> Apni awaaz suno</button>
        <button v-if="showNext" class="btn ghost small" @click="nextSaved">Aage badho ({{ store.queued }} baaki)</button>
      </div>
    </template>
    <p v-else class="idle">Entry bolte hi yahan padh kar sunaunga. “Haan” bolne par hi likhunga.</p>
  </section>
</template>

<style scoped>
.rb { border-radius: 14px; padding: 14px 16px; background: var(--hue-50); border: 1px solid var(--hue-200); }
.rb.asking { background: var(--surface); border: 2px solid var(--ink); }
.said { color: var(--muted); font-size: 14px; margin-bottom: 4px; overflow-wrap: anywhere; }
.reply { font-size: 21px; line-height: 1.35; font-weight: 600; color: var(--ink); overflow-wrap: anywhere; }
.idle { font-size: 14px; color: var(--muted); }
.caution { margin-top: 10px; padding: 10px 12px; background: var(--hue-100); border-radius: 10px; font-size: 15px; color: var(--hue-700); }
.choice { display: grid; grid-template-columns: 1.4fr 1fr; gap: 10px; margin-top: 14px; }
.big { min-height: 64px; border: 0; border-radius: 14px; color: #fff; font-size: 21px; font-weight: 800;
  display: inline-flex; align-items: center; justify-content: center; gap: 8px; }
.yes { background: var(--good); } .yes:hover { background: #126b33; }
.no { background: var(--bad); } .no:hover { background: #a92121; }
.after { margin-top: 12px; display: flex; flex-wrap: wrap; align-items: center; gap: 6px 12px; }
.saved { margin-top: 12px; display: flex; flex-wrap: wrap; gap: 8px; }
</style>
