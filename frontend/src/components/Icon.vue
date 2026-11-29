<script setup>
// Outline icons, 1.75px stroke, drawn for this app. Decorative unless a label is passed.
defineProps({ name: String, size: { type: [Number, String], default: 20 }, label: String })
const PATHS = {
  mic: 'M12 3a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3zM5 11a7 7 0 0 0 14 0M12 18v3M8.5 21h7',
  stop: 'M7 7h10v10H7z',
  khata: 'M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3V4zM5 17a3 3 0 0 1 3-3h11M9 8h6',
  stock: 'M3.5 7.5 12 3l8.5 4.5v9L12 21l-8.5-4.5v-9zM3.5 7.5 12 12l8.5-4.5M12 12v9',
  audit: 'M12 7v5l3 2M21 12a9 9 0 1 1-3-6.7M21 4v4h-4',
  report: 'M4 20V10M10 20V4M16 20v-7M22 20H2',
  speaker: 'M4 9h4l5-4v14l-5-4H4V9zM17 9a4 4 0 0 1 0 6M19.5 6.5a8 8 0 0 1 0 11',
  back: 'M15 5l-7 7 7 7',
  check: 'M5 12.5l4.5 4.5L19 7.5',
  x: 'M6 6l12 12M18 6 6 18',
  wifi: 'M2 8.5a15 15 0 0 1 20 0M5.5 12a10 10 0 0 1 13 0M9 15.5a5 5 0 0 1 6 0M12 19h.01',
  offline: 'M2 8.5a15 15 0 0 1 5.6-3.3M22 8.5a15 15 0 0 0-11-3.4M5.5 12a10 10 0 0 1 4-2.2M18.5 12a10 10 0 0 0-2.3-1.6M9 15.5a5 5 0 0 1 6 0M12 19h.01M3 3l18 18',
  clock: 'M12 7v5l3 2M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z',
  play: 'M8 5.5v13l10-6.5-10-6.5z',
  whatsapp: 'M4 20l1.3-3.9A8 8 0 1 1 8 19l-4 1zM9 9.5c.3 2.4 2.3 4.4 5 5l1.2-1.2-1.8-1-1 .7a4 4 0 0 1-2-2l.7-1-1-1.8L9 9.5z',
  doc: 'M7 3h7l5 5v13H7V3zM14 3v5h5M10 13h6M10 17h6',
  refresh: 'M20 11a8 8 0 0 0-14.7-4.3M4 4v4h4M4 13a8 8 0 0 0 14.7 4.3M20 20v-4h-4',
  globe: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM3.5 9h17M3.5 15h17M12 3c-2.5 2.6-3.6 5.6-3.6 9s1.1 6.4 3.6 9M12 3c2.5 2.6 3.6 5.6 3.6 9s-1.1 6.4-3.6 9'
}
</script>

<template>
  <svg :width="size" :height="size" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75"
       stroke-linecap="round" stroke-linejoin="round" :role="label ? 'img' : null" :aria-label="label || null"
       :aria-hidden="label ? null : 'true'" focusable="false">
    <path :d="PATHS[name]" :fill="name === 'stop' || name === 'play' ? 'currentColor' : 'none'" />
  </svg>
</template>
