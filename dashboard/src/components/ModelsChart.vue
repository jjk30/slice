<script setup>
import { computed } from 'vue'
import { money, integer, providerOf, providerLabel } from '../format.js'
import Icon from './Icon.vue'
import TeamLabels from './TeamLabels.vue'

// "Where it went": a bar for each model that spent money this month. `data` is the
// /dashboard/models payload, or null while loading; `failed` means the load failed and a
// dash should replace "Loading…". `spend` is the month's recorded total, already
// formatted, and `note` says what that total leaves out. `teams` is the /dashboard/teams
// payload for the per-label line.
const props = defineProps({
  data: { type: Object, default: null },
  teams: { type: Object, default: null },
  spend: { type: String, default: null },
  note: { type: String, default: '' },
  failed: { type: Boolean, default: false },
})

const rows = computed(() => {
  if (!props.data) return null
  const models = props.data.models || []
  const most = Math.max(0, ...models.map((m) => m.spend_usd || 0))
  return models.map((m) => ({
    name: m.model ?? '(no model)',
    provider: providerOf(m.model),
    providerName: providerLabel(m.model),
    requests: `${integer(m.requests)} ${m.requests === 1 ? 'request' : 'requests'}`,
    // Served requests on this model whose price is unknown: their spend is NOT in the
    // figure, so the row says so instead of implying they were free.
    unpriced: m.unpriced_requests > 0 ? `${integer(m.unpriced_requests)} with no known price, not counted` : '',
    spend: money(m.spend_usd),
    width: most > 0 ? `${((m.spend_usd || 0) / most) * 100}%` : '0%',
  }))
})
</script>

<template>
  <section class="section">
    <div class="section-head">
      <h2>Where it went</h2>
      <span v-if="spend && !failed" class="soft"><b>{{ spend }}</b> in all, estimated from token counts at list prices</span>
    </div>
    <p v-if="note" class="soft">{{ note }}</p>
    <p v-if="rows === null && failed" class="empty">-</p>
    <p v-else-if="rows === null" class="loading">Loading…</p>
    <p v-else-if="rows.length === 0" class="empty">No model spend this month yet.</p>
    <ul v-else>
      <li v-for="r in rows" :key="r.name" class="model" :class="r.provider">
        <span class="name" :title="r.providerName">
          <Icon :name="r.provider" />
          <span><b>{{ r.name }}</b><small>{{ r.requests }}</small><small v-if="r.unpriced">{{ r.unpriced }}</small></span>
        </span>
        <span class="bar" aria-hidden="true"><i :style="{ width: r.width }"></i></span>
        <span class="spend">{{ r.spend }}</span>
      </li>
    </ul>
    <TeamLabels :data="teams" />
  </section>
</template>

<style scoped>
.model {
  --mark: var(--soft);
  --bar: var(--soft);
  display: grid;
  grid-template-columns: minmax(0, 17em) minmax(0, 1fr) 5.5em;
  gap: 4px 20px;
  align-items: center;
  padding: 11px 0;
}

.anthropic { --mark: #d2622c; --bar: #f08a5d; }
.openai { --mark: #000; --bar: var(--ink); }
.google { --mark: #2f6fed; --bar: #6f9bff; }
.nvidia { --mark: #76b900; --bar: #8cc63f; }

.name {
  display: flex;
  align-items: center;
  gap: 10px;
  overflow-wrap: anywhere;
}

.name .icon {
  color: var(--mark);
}

.name b {
  font-weight: 600;
}

small {
  display: block;
  font-size: 14px;
  color: var(--soft);
}

.bar {
  height: 30px;
  border-radius: 8px;
  background: var(--rose);
  overflow: hidden;
}

.bar i {
  display: block;
  height: 100%;
  border-radius: 8px;
  background: var(--bar);
  transition: width .6s cubic-bezier(.2, .8, .2, 1);
}

.spend {
  text-align: right;
  font-weight: 600;
}

@media (max-width: 620px) {
  .model {
    grid-template-columns: minmax(0, 1fr) auto;
  }

  .bar {
    grid-column: 1 / -1;
    order: 3;
  }
}
</style>
