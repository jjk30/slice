<script setup>
import { computed } from 'vue'

// SSE connection status: 'live' | 'reconnecting' | 'offline'. A green dot when connected,
// a hollow one otherwise; the word is always there, never colour alone.
const props = defineProps({
  status: { type: String, required: true },
})

const WORDS = { live: 'Live', reconnecting: 'Reconnecting', offline: 'Offline' }
const word = computed(() => WORDS[props.status] || props.status)
</script>

<template>
  <span class="live" role="status" aria-live="polite">
    <span class="dot" :class="{ on: status === 'live' }" aria-hidden="true"></span><span class="word">{{ word }}</span>
  </span>
</template>

<style scoped>
.live {
  display: inline-flex;
  align-items: center;
  gap: 7px;
}

.dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  box-shadow: inset 0 0 0 2px var(--ink);
}

.dot.on {
  background: #1d7a36;
  box-shadow: none;
}

/* On a phone the dot is enough when all is well; screen readers still get the word. */
@media (max-width: 560px) {
  .dot.on + .word {
    position: absolute;
    clip-path: inset(50%);
    width: 1px;
    height: 1px;
    overflow: hidden;
  }
}
</style>
