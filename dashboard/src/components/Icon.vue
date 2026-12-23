<script setup>
import { MARKS } from '../marks.js'

// A brand mark in the current text colour, one em tall unless the caller sizes it.
// Decorative: the name always sits next to it in words.
defineProps({
  name: { type: String, required: true },
})
</script>

<template>
  <svg v-if="MARKS[name]" class="icon" viewBox="0 0 24 24" aria-hidden="true"><path :d="MARKS[name]" /></svg>
</template>
