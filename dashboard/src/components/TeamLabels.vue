<script setup>
import { computed } from 'vue'
import { integer, money, percent } from '../format.js'

// Spend by team label, under "Where it went": each label's spend and its share of the
// account total, from the /dashboard/teams payload. Nothing shows until there is a label.
const props = defineProps({
  data: { type: Object, default: null },
})

const teams = computed(() => props.data?.teams || [])
const unattributed = computed(() => {
  const u = props.data?.unattributed
  if (!u || !(u.requests > 0)) return ''
  return `${integer(u.requests)} ${u.requests === 1 ? 'request' : 'requests'} (${money(u.spend_usd)}) predate team tracking`
})
const share = (t) => (typeof t.share === 'number' ? percent(t.share) : '')
</script>

<template>
  <div v-if="teams.length || unattributed" class="labels">
    <template v-if="teams.length">
      <h3>By team</h3>
      <ul>
        <li v-for="t in teams" :key="t.team">
          <span>{{ t.team ?? '-' }}</span> <b>{{ money(t.spend_usd) }}</b> <span class="soft">{{ share(t) }}</span>
        </li>
      </ul>
    </template>
    <p v-if="unattributed" class="soft">{{ unattributed }}</p>
  </div>
</template>

<style scoped>
.labels {
  margin-top: 24px;
}

h3 {
  font: 600 16px/1.5 var(--body);
}

ul {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 32px;
}
</style>
