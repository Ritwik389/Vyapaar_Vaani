<script setup>
// Language chip for the header, and the chooser. The chooser also opens by itself on the first visit.
import { ref, computed, watch, nextTick } from 'vue'
import { i18n, LANGUAGES, meta, setLang, t } from '../i18n.js'
import { voices, pickVoice, speak } from '../speech.js'
import Icon from './Icon.vue'

const open = ref(false)
const showing = computed(() => open.value || !i18n.chosen)
const list = ref(null)
const noVoice = lang => voices.ready && !pickVoice(meta(lang.speakAs || lang.code).tts)

function choose(code) {
  setLang(code)
  open.value = false
  speak(t('ask_title'))  // a first sentence in the new language, in its own voice
}
function close() { if (i18n.chosen) open.value = false }
watch(showing, async v => { if (v) { await nextTick(); list.value?.querySelector('[aria-checked="true"], button')?.focus() } }, { immediate: true })
</script>

<template>
  <button class="chip-lang" type="button" @click="open = true" :aria-label="t('lang_button')" :title="t('lang_button')">
    <Icon name="globe" :size="16" /><span>{{ meta().label }}</span>
  </button>

  <Teleport to="body">
    <div v-if="showing" class="backdrop" @click.self="close" @keydown.esc="close">
      <section class="sheet" role="dialog" aria-modal="true" aria-labelledby="lang-title">
        <div class="head">
          <div>
            <h2 id="lang-title">{{ t('lang_title') }}</h2>
            <p v-if="i18n.lang !== 'en'" class="en" lang="en">Choose your language</p>
            <p class="muted small">{{ t('lang_sub') }}</p>
          </div>
          <button v-if="i18n.chosen" class="x" type="button" @click="close" :aria-label="t('close')"><Icon name="x" :size="20" /></button>
        </div>
        <div ref="list" class="grid" role="radiogroup" :aria-labelledby="'lang-title'">
          <button v-for="l in LANGUAGES" :key="l.code" type="button" role="radio" class="opt"
                  :class="{ on: l.code === i18n.lang && i18n.chosen }" :aria-checked="l.code === i18n.lang && i18n.chosen"
                  :lang="l.stt.split('-')[0]" @click="choose(l.code)">
            <span class="native">{{ l.label }}</span>
            <span class="english" lang="en">{{ l.english }}</span>
            <span class="tags">
              <span v-if="l.beta" class="tag warn">{{ t('beta') }}</span>
              <span v-if="noVoice(l)" class="tag">{{ t('no_voice_short') }}</span>
            </span>
          </button>
        </div>
        <p class="muted small note">{{ t('beta_note') }}</p>
      </section>
    </div>
  </Teleport>
</template>

<style scoped>
.chip-lang { display: inline-flex; align-items: center; gap: 6px; height: 32px; padding: 0 12px; border-radius: 99px; border: 1px solid rgba(255, 255, 255, .35);
  background: rgba(255, 255, 255, .12); color: #fff; font-size: 13.5px; font-weight: 700; white-space: nowrap; }
.chip-lang:hover { background: rgba(255, 255, 255, .22); }
.backdrop { position: fixed; inset: 0; z-index: 50; background: rgba(20, 24, 50, .55); display: grid; place-items: center; padding: 16px; overscroll-behavior: contain; }
.sheet { width: min(640px, 100%); max-height: calc(100vh - 32px); overflow-y: auto; background: var(--surface); border-radius: 20px; padding: 20px; }
.head { display: flex; justify-content: space-between; gap: 12px; margin-bottom: 14px; }
h2 { font-size: 22px; }
.en { margin-top: 2px; color: var(--ink-2); font-weight: 600; }
.small { margin-top: 6px; }
.x { width: 44px; height: 44px; border-radius: 12px; border: 1px solid var(--line); background: var(--surface); display: grid; place-items: center; color: var(--ink); flex: none; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: 8px; }
.opt { display: flex; flex-direction: column; align-items: flex-start; gap: 2px; min-height: 76px; padding: 12px 14px; text-align: left;
  border-radius: 14px; border: 1px solid var(--line); background: var(--surface); }
.opt:hover { background: var(--hue-50); border-color: var(--hue-200); }
.opt.on { border: 2px solid var(--ink); background: var(--hue-50); }
.native { font-size: 20px; font-weight: 800; color: var(--ink); line-height: 1.25; }
.english { font-size: 12.5px; color: var(--muted); }
.tags { display: flex; gap: 4px; margin-top: 4px; min-height: 22px; }
.note { margin-top: 12px; }
@media (max-width: 420px) { .grid { grid-template-columns: 1fr 1fr; } .native { font-size: 18px; } }
</style>
