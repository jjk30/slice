<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { CHERRIES, cakeShapes, cherryEaten } from '../cake.js'

// The monthly budget as a cake: `eaten` (0 to 1) is the share of the cap already spent,
// and there is one cherry for each tenth. The cut opens to its new size whenever the
// share changes. The caller says the numbers in words, so the drawing itself is hidden
// from screen readers.
const props = defineProps({
  eaten: { type: Number, default: 0 },
})

const DURATION_MS = 900
const shown = ref(props.eaten)
const shapes = computed(() => cakeShapes(shown.value))
let frame = 0

function moveTo(target) {
  cancelAnimationFrame(frame)
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    shown.value = target
    return
  }
  const from = shown.value
  const began = performance.now()
  const step = (now) => {
    const t = Math.min(1, Math.max(0, (now - began) / DURATION_MS))
    shown.value = from + (target - from) * (1 - (1 - t) ** 3)
    if (t < 1) frame = requestAnimationFrame(step)
  }
  frame = requestAnimationFrame(step)
}

onMounted(() => {
  if (props.eaten > 0) {
    shown.value = 0
    moveTo(props.eaten)
  }
})
watch(() => props.eaten, moveTo)
onBeforeUnmount(() => cancelAnimationFrame(frame))
</script>

<template>
  <svg class="cake" viewBox="0 0 600 430" aria-hidden="true">
    <g stroke="#33071b" stroke-width="5" stroke-linejoin="round">
      <ellipse cx="300" cy="328" rx="290" ry="104" fill="#fff" />
      <path d="M10 328A290 104 0 0 0 590 328v14A290 104 0 0 1 10 342Z" fill="#f8d5f1" />
    </g>
    <ellipse cx="300" cy="322" rx="226" ry="80" fill="#f8d5f1" />
    <path
      v-for="(shape, i) in shapes"
      :key="i"
      :d="shape.d"
      :fill="shape.fill"
      :stroke="shape.stroke"
      stroke-width="5"
      stroke-linejoin="round"
      stroke-linecap="round"
    />
    <g
      v-for="c in CHERRIES"
      :key="`c${c.index}`"
      class="cherry"
      :class="{ gone: cherryEaten(c.index, shown) }"
    >
      <g :transform="`translate(${c.x.toFixed(1)} ${c.y.toFixed(1)})`" stroke="#33071b" stroke-width="4" stroke-linejoin="round" stroke-linecap="round">
        <path d="M-22 8Q-28 -6 -12 -6Q0 -14 12 -6Q28 -6 22 8Q0 17 -22 8Z" fill="#fff" />
        <path d="M0 -24Q1 -42 -13 -50" fill="none" stroke-width="8" />
        <path d="M0 -28Q0 -42 -13 -50" fill="none" stroke="#48cf3c" stroke-width="3" />
        <circle cy="-17" r="15.5" fill="#ff3f64" />
        <ellipse cx="-6" cy="-23" rx="3.6" ry="5" fill="#ff8ea8" stroke="none" transform="rotate(35 -6 -23)" />
      </g>
    </g>
  </svg>
</template>

<style scoped>
.cake {
  display: block;
  width: 100%;
  overflow: visible;
}

.cherry {
  transform-box: fill-box;
  transform-origin: 50% 100%;
  transition: transform .45s cubic-bezier(.5, -.4, .7, 1), opacity .3s .15s;
}

.cherry.gone {
  transform: scale(0) rotate(40deg);
  opacity: 0;
}
</style>
