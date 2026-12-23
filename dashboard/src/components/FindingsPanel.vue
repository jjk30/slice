<script setup>
import { computed, reactive, ref, watch } from 'vue'
import { setExpected, AuthError } from '../api.js'
import { session } from '../auth.js'
import awsMark from '../assets/aws-mark.svg'

// Phase 24b: the newest scan run's findings, with a switch per row to mark one as
// expected ("this is on purpose, stop emailing me"). `data` is the /scanner/findings
// payload, or null while loading; `failed` means the load failed and a dash replaces
// "Loading…". The switch calls the gateway and flips the row in place on success; a
// failure leaves the row as it was and says so under the table.
const props = defineProps({
  data: { type: Object, default: null },
  failed: { type: Boolean, default: false },
})

const rows = ref(null)
const error = ref('')
// Rows with a request in flight, keyed like the rows, so a double click cannot race.
const busy = reactive({})

watch(
  () => props.data,
  (d) => {
    rows.value = d
      ? (d.findings || []).map((f) => ({ ...f, key: `${f.check}:${f.resource_id}` }))
      : null
  },
  { immediate: true },
)

const expectedCount = computed(() => (rows.value || []).filter((r) => r.expected).length)
const meta = computed(() => {
  if (!rows.value || rows.value.length === 0) return ''
  const n = rows.value.length
  const count = `${n} ${n === 1 ? 'finding' : 'findings'}`
  return expectedCount.value > 0 ? `${count}, ${expectedCount.value} expected` : count
})

const SEVERITY = { high: 'High', med: 'Medium', low: 'Low' }

async function toggle(row) {
  if (busy[row.key]) return
  const next = !row.expected
  busy[row.key] = true
  error.value = ''
  try {
    await setExpected(row.check, row.resource_id, next)
    row.expected = next
  } catch (e) {
    if (e instanceof AuthError) {
      session.value = null
    } else {
      error.value = e && e.message ? e.message : 'Could not update the finding.'
    }
  } finally {
    busy[row.key] = false
  }
}
</script>

<template>
  <section class="custard" aria-labelledby="findings-title">
    <div class="wrap">
      <div class="section-head">
        <h2 id="findings-title"><img :src="awsMark" alt="" /><span>AWS findings</span></h2>
        <span v-if="meta">{{ meta }}</span>
      </div>
      <p v-if="rows === null && failed">-</p>
      <p v-else-if="rows === null">Loading…</p>
      <p v-else-if="rows.length === 0">
        No findings yet. The first scan runs within an hour of connecting AWS.
      </p>
      <ul v-else>
        <li v-for="row in rows" :key="row.key" :class="{ expected: row.expected }">
          <span class="severity" :class="row.severity">{{ SEVERITY[row.severity] || row.severity }}</span>
          <span class="what"><b>{{ row.title || row.summary }}</b><code>{{ row.resource_id }}</code></span>
          <label class="switch" :class="{ busy: busy[row.key] }">
            <input
              type="checkbox"
              :checked="row.expected"
              :disabled="busy[row.key]"
              :aria-label="`I expect this: ${row.resource_id}`"
              @change="toggle(row)"
            />
            <span class="track" aria-hidden="true"></span>
            <span aria-hidden="true">I expect this</span>
          </label>
        </li>
      </ul>
      <p v-if="error" class="error" role="alert">{{ error }}</p>
    </div>
  </section>
</template>

<style scoped>
h2 {
  display: flex;
  align-items: center;
  gap: 12px;
}

h2 img {
  height: .95em;
  width: auto;
  transform: translateY(.1em);
}

li {
  display: grid;
  grid-template-columns: 5.5em minmax(0, 1fr) auto;
  gap: 4px 20px;
  align-items: center;
  padding: 14px 0;
  border-top: 2px solid var(--ink);
}

.severity {
  font: 400 17px/1 var(--display);
}

.severity.high {
  color: var(--cherry);
}

.what b {
  display: block;
  font-weight: 600;
}

.what code {
  font-size: 14px;
  overflow-wrap: anywhere;
}

/* An expected finding stays in the list but reads as settled. */
.expected .severity,
.expected .what {
  opacity: .6;
}

.switch {
  position: relative;
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 44px;
  font-weight: 500;
  cursor: pointer;
}

.switch.busy {
  opacity: .6;
  cursor: progress;
}

.switch input {
  position: absolute;
  opacity: 0;
}

.track {
  position: relative;
  width: 46px;
  height: 27px;
  border-radius: 99px;
  box-shadow: inset 0 0 0 2px var(--ink);
  transition: background .2s;
}

.track::after {
  content: '';
  position: absolute;
  top: 5px;
  left: 5px;
  width: 17px;
  height: 17px;
  border-radius: 50%;
  background: var(--ink);
  transition: transform .25s cubic-bezier(.3, 1.5, .5, 1), background .2s;
}

.switch input:checked + .track {
  background: var(--ink);
}

.switch input:checked + .track::after {
  background: #fff;
  transform: translateX(19px);
}

.switch input:focus-visible + .track {
  outline: 3px solid var(--cherry);
  outline-offset: 3px;
}

@media (max-width: 620px) {
  li {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
