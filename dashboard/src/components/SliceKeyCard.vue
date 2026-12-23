<script setup>
import { ref, computed, onMounted } from 'vue'
import { getJson, postJson, AuthError } from '../api.js'

// Phase 22a: the "Your slice key" card. It reads GET /dashboard/key for the masked
// display of the account's live key (`slk_live_••••••••a1b2` plus the date it was
// minted), and "Create new key" POSTs /dashboard/key/rotate, which mints a fresh key
// and revokes the old one. The rotate reply carries the full plain key exactly once,
// we show it with a copy button until the user dismisses it, then only the masked row
// remains. The plain key is never stored and never re-fetched.
// A rotate revokes every live key on the account, the laptop's included, so the button
// asks first and says so.
const emit = defineEmits(['auth-error'])

// The masked key: { prefix, last4, created_at } or null (no key yet). `null` while loading.
const card = ref(null)
const loaded = ref(false)
const loadFailed = ref(false)

// The full plain key from the most recent rotate, shown once. Null the rest of the time.
const revealed = ref(null)
const rotating = ref(false)
const asking = ref(false)
const rotateError = ref('')
const copied = ref(false)

const masked = computed(() => {
  if (!card.value) return ''
  const prefix = card.value.prefix || 'slk_live_'
  const last4 = card.value.last4 || ''
  return `${prefix}${'•'.repeat(8)}${last4}`
})

// The key's name (e.g. `cli:my-laptop` or `dashboard`), shown beside the masked key.
const keyName = computed(() => card.value?.name || '')

const createdLabel = computed(() => {
  const iso = card.value?.created_at
  if (!iso) return ''
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) return ''
  return d.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' })
})

async function load() {
  try {
    const body = await getJson('/dashboard/key')
    card.value = body.key ?? null
    loadFailed.value = false
  } catch (e) {
    if (e instanceof AuthError) { emit('auth-error', e); return }
    loadFailed.value = true
  } finally {
    loaded.value = true
  }
}

// With no live key there is nothing to turn off, so there is nothing to ask.
function startRotate() {
  if (card.value) asking.value = true
  else rotate()
}

async function rotate() {
  if (rotating.value) return
  rotating.value = true
  rotateError.value = ''
  copied.value = false
  try {
    const body = await postJson('/dashboard/key/rotate')
    revealed.value = body.slice_key
    card.value = body.key ?? card.value
  } catch (e) {
    if (e instanceof AuthError) { emit('auth-error', e); return }
    rotateError.value = e.message || 'Could not create a new key.'
  } finally {
    rotating.value = false
    asking.value = false
  }
}

async function copyKey() {
  if (!revealed.value) return
  try {
    await navigator.clipboard.writeText(revealed.value)
    copied.value = true
  } catch (e) {
    // Clipboard blocked (insecure origin, denied permission): leave the key selectable.
    copied.value = false
  }
}

// Drop the one-time plain key from memory once the user is done with it.
function dismiss() {
  revealed.value = null
  copied.value = false
}

onMounted(load)
</script>

<template>
  <section class="section split">
    <div>
      <h2>Your slice key</h2>
      <p v-if="card && !revealed" class="soft">
        <template v-if="keyName">Named {{ keyName }}. </template><template v-if="createdLabel">Made on {{ createdLabel }}.</template>
      </p>
    </div>

    <!-- The full key, shown once right after a rotate. -->
    <div v-if="revealed">
      <code class="key">{{ revealed }}</code>
      <p class="once">Copy it now. You won't see it again.</p>
      <div class="actions">
        <button type="button" class="btn" @click="copyKey">{{ copied ? 'Copied' : 'Copy' }}</button>
        <button type="button" class="link" @click="dismiss">Done</button>
      </div>
    </div>

    <!-- Otherwise the masked key (or empty / loading / failed states). -->
    <div v-else>
      <p v-if="!loaded" class="loading">Loading…</p>
      <p v-else-if="loadFailed" class="empty">-</p>
      <code v-else-if="card" class="key">{{ masked }}</code>
      <p v-else class="empty">No active key.</p>

      <div v-if="asking" class="ask" role="group" aria-label="Create a new key">
        <p>
          <b>This turns off every key you have now,</b> including the one on your laptop.
          You'll need to run <code>slice login</code> again there.
        </p>
        <div class="actions">
          <button type="button" class="btn" :disabled="rotating" @click="rotate">
            {{ rotating ? 'Creating…' : 'Turn off old keys and create' }}
          </button>
          <button type="button" class="link" :disabled="rotating" @click="asking = false">Keep my key</button>
        </div>
      </div>
      <div v-else class="actions">
        <button type="button" class="btn line" :disabled="rotating || !loaded" @click="startRotate">
          {{ rotating ? 'Creating…' : 'Create new key' }}
        </button>
      </div>
      <p v-if="rotateError" class="error" role="alert">{{ rotateError }}</p>
    </div>
  </section>
</template>

<style scoped>
.key {
  font-size: clamp(17px, 2.1vw, 26px);
  font-weight: 600;
  overflow-wrap: anywhere;
}

.once {
  margin-top: 8px;
}

.actions {
  margin-top: 18px;
}

.ask {
  margin-top: 18px;
  padding: 18px 20px;
  border-radius: 16px;
  background: var(--rose);
}

.error {
  margin-top: 12px;
}
</style>
