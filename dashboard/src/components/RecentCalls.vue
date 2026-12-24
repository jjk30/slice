<script setup>
import { computed } from 'vue'
import { money, time, monthName, providerOf, providerLabel } from '../format.js'
import Icon from './Icon.vue'

// `rows` are normalized {key, created_at, team, model, routed_from, status, cost,
// cached}; null while loading. Newest first, already capped by the parent. `failed` means
// the load failed and a dash should replace "Loading…". `month` is the current month
// label ("2026-12"): when the newest call is from an earlier one, the heading says so.
const props = defineProps({
  rows: { type: Array, default: null },
  month: { type: String, default: null },
  failed: { type: Boolean, default: false },
})

const heading = computed(() => {
  const newest = props.rows?.[0]?.created_at
  const from = newest ? String(newest).slice(0, 7) : ''
  if (from && props.month && from < props.month) return `Last calls, from ${monthName(from)}`
  return 'Latest calls'
})

// A row that came in over the live stream (its key is the request id) flashes once.
const isLive = (row) => !String(row.key).startsWith('db:')

function result(row) {
  const s = row.status
  if (typeof s !== 'number') return { text: '-', tone: '' }
  if (s >= 400) return { text: `${s} error`, tone: 'bad' }
  if (row.cached) return { text: 'Cached', tone: 'cached' }
  return { text: s === 200 ? 'OK' : String(s), tone: 'ok' }
}
</script>

<template>
  <section class="section">
    <div class="section-head"><h2>{{ heading }}</h2></div>
    <ul v-if="rows && rows.length" class="key" aria-label="What the marks mean">
      <li><s>asked for</s> <b>used</b> slice picked a cheaper model</li>
      <li><span class="tag ok">OK</span> answered</li>
      <li><span class="tag cached">Cached</span> a repeat, free</li>
      <li><span class="tag bad">error</span> it failed, no charge</li>
    </ul>
    <p v-if="rows === null && failed" class="empty">-</p>
    <p v-else-if="rows === null" class="loading">Loading…</p>
    <p v-else-if="rows.length === 0" class="empty">No requests recorded yet.</p>
    <table v-else>
      <thead>
        <tr>
          <th scope="col">Time</th>
          <th scope="col">Team</th>
          <th scope="col">Model</th>
          <th scope="col">Result</th>
          <th scope="col" class="cost">Cost</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="r in rows" :key="r.key" :class="{ fresh: isLive(r) }">
          <td class="when" :title="r.created_at ?? ''">{{ time(r.created_at) }}</td>
          <td class="team">{{ r.team ?? '-' }}</td>
          <td class="model">
            <span :class="providerOf(r.model)" :title="providerLabel(r.model)">
              <template v-if="r.routed_from"><s>{{ r.routed_from }}</s><span class="sr-only"> sent to </span></template>
              <Icon :name="providerOf(r.model)" /><b>{{ r.model ?? '-' }}</b>
            </span>
          </td>
          <td class="result"><span class="tag" :class="result(r).tone">{{ result(r).text }}</span></td>
          <td class="cost">{{ money(r.cost) }}</td>
        </tr>
      </tbody>
    </table>
  </section>
</template>

<style scoped>
/* The key to the marks in the rows. An item never breaks inside: items wrap as whole
   pieces, and the row gap keeps two rows of them from touching. */
.key {
  display: flex;
  flex-wrap: wrap;
  gap: 12px 28px;
  list-style: none;
  padding: 0;
  margin: 0 0 22px;
  color: var(--soft);
  font-size: 14px;
}

.key li {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  white-space: nowrap;
}

/* The marks keep the ink they have in the rows; only the words beside them are soft. */
.key b,
.key .tag.ok,
.key .tag.cached {
  color: var(--ink);
}

table {
  width: 100%;
  border-collapse: collapse;
}

th {
  padding: 0 14px 8px 0;
  text-align: left;
  font-size: 14px;
  font-weight: 600;
  color: var(--soft);
}

td {
  padding: 12px 14px 12px 0;
  border-top: 1px solid var(--hairline);
}

.when {
  white-space: nowrap;
}

.cost {
  padding-right: 0;
  text-align: right;
}

.model > span {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 2px 9px;
  overflow-wrap: anywhere;
}

.model b,
.key b {
  font-weight: 600;
}

s {
  color: var(--soft);
  text-decoration-thickness: 1px;
}

.anthropic .icon { color: #d2622c; }
.openai .icon { color: #000; }
.google .icon { color: #2f6fed; }
.nvidia .icon { color: #76b900; }

.tag {
  display: inline-block;
  padding: 2px 11px;
  border-radius: 99px;
  font-size: 14px;
  font-weight: 600;
  white-space: nowrap;
  background: var(--rose);
}

.tag.ok { background: var(--pistachio); }
.tag.cached { background: var(--custard); }
.tag.bad { background: var(--cherry); color: #fff; }

.fresh td {
  animation: land 1.8s ease-out;
}

@keyframes land {
  from { background: var(--pink); }
}

/* A narrow phone: one item per line, and a long item may wrap its words. */
@media (max-width: 560px) {
  .key {
    flex-direction: column;
    gap: 10px;
  }

  .key li {
    white-space: normal;
    align-items: baseline;
  }

  /* Only the words beside a mark wrap, never the mark itself. */
  .key s,
  .key b {
    flex: none;
  }
}

@media (max-width: 700px) {
  thead {
    display: none;
  }

  tr {
    display: grid;
    grid-template-columns: minmax(0, 1fr) auto;
    gap: 2px 12px;
    padding: 12px 0;
    border-top: 1px solid var(--hairline);
  }

  td {
    padding: 0;
    border: 0;
  }

  .model { order: 1; }
  .cost { order: 2; }
  .when { order: 3; }
  .team { order: 4; text-align: right; }
  .result { order: 5; }

  .when,
  .team {
    font-size: 14px;
    color: var(--soft);
  }
}
</style>
