<script setup>
import { computed } from 'vue'
import { integer } from '../format.js'
import KpiTile from './KpiTile.vue'

// `guardrails` is summary.guardrails, or null while loading; `failed` means the load
// failed and a dash should replace "Loading…". Blocks read in cherry once there are any
// (a block is a warning), ink at zero.
const props = defineProps({
  guardrails: { type: Object, default: null },
  failed: { type: Boolean, default: false },
})

const blockedCount = computed(() => {
  const n = props.guardrails?.blocked
  return typeof n === 'number' ? n : null
})
const blocked = computed(() => (props.guardrails ? integer(props.guardrails.blocked) : null))

// "{email} email, {gateway} gateway": who blocked (the email assistant's rails or the
// gateway's), from summary.guardrails.blocked_by_source. "none yet" when both are 0.
// Empty (no line) until the summary has loaded a block count at all.
const bySource = computed(() => {
  if (blockedCount.value === null) return ''
  const split = props.guardrails?.blocked_by_source || {}
  const email = typeof split.email === 'number' ? split.email : 0
  const gateway = typeof split.gateway === 'number' ? split.gateway : 0
  if (email === 0 && gateway === 0) return 'none yet'
  return `${integer(email)} email, ${integer(gateway)} gateway`
})

// "2 on prompts, 1 on answers", omitted entirely when blocked_by_rail is empty.
const RAILS = { input: 'on prompts', output: 'on answers' }
const byRail = computed(() => {
  const rows = props.guardrails?.blocked_by_rail
  if (!Array.isArray(rows) || rows.length === 0) return ''
  return rows.map((r) => `${integer(r.count)} ${RAILS[r.rail] || r.rail}`).join(', ')
})

const errors = computed(() => {
  const n = props.guardrails?.errors
  if (typeof n !== 'number' || n <= 0) return ''
  return `${integer(n)} ${n === 1 ? 'check' : 'checks'} failed and let the request through`
})
</script>

<template>
  <KpiTile label="Stopped by guardrails" :value="blocked" :alert="blockedCount > 0" :failed="failed">
    <template v-if="bySource" #default>
      <span class="by-source">{{ bySource }}</span>
      <span v-if="byRail">{{ byRail }}</span>
      <span v-if="errors">{{ errors }}</span>
    </template>
  </KpiTile>
</template>

<style scoped>
span {
  display: block;
}
</style>
