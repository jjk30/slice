<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { getJson, getBudget, putBudget, AuthError } from '../api.js'
import { apiBase } from '../api.js'
import { session } from '../auth.js'
import awsMark from '../assets/aws-mark.svg'
import cake from '../assets/cake.svg'

// Phase 21: the first-time setup screen, shown once after sign-in while the account's
// profile_confirmed is still false. Two things: an email slice can reach the user on
// (required, saving it is what marks the profile confirmed), and an optional read-only
// AWS role so the scanner can scan the user's account. No WhatsApp field: the API still
// accepts whatsapp_number, this screen just does not ask.
// Phase 23: the same screen serves first-time onboarding and later editing. In
// 'settings' mode the copy changes and the one Save writes the email and the budget
// cap together, then emits 'done' so the dashboard comes back on its own; the fields,
// validation, and connect calls stay identical.
// Phase 29: the AWS block shows for every account. A connected account (the operator
// scanning slice's own account included) sees the status, what is being scanned, and a
// Disconnect button behind a one-line confirm. A not-connected account sees the connect
// flow; for the operator that is a single Reconnect button, no role needed.
// `connectInfo` is an optional GET /scanner/connect payload applied before the mount
// fetch (the server renderer never mounts), so the block can be rendered from a known
// state; the fetch on mount still refreshes it.
// In settings mode App.vue shows the header and the budget cake above this screen.
const props = defineProps({
  mode: {
    type: String,
    default: 'onboarding',
  },
  connectInfo: {
    type: Object,
    default: null,
  },
})
// Phase 25: 'budget-saved' carries the PUT /account/budget reply so the dashboard's
// Account budget panel can update its cap, used, left and bar without a reload.
// 'aws-changed' fires after a connect, reconnect or disconnect went through, so the
// dashboard can refetch its AWS tile, status and findings in place.
// 'cap-preview' carries the cap being typed or dragged (null when it is the saved one or
// not valid), so the cake above can show what it would look like. Nothing is saved by it.
const emit = defineEmits(['done', 'budget-saved', 'aws-changed', 'cap-preview'])

const isSettings = computed(() => props.mode === 'settings')

// A loose email check, just to enable the button; the gateway validates for real.
const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]+$/

const email = ref('')
const saving = ref(false)
const saveError = ref('')

// AWS connect state. `awsMode` is 'connect' for a normal account, 'operator' for the one
// that scans slice's own infrastructure, null until GET /scanner/connect has answered
// (or when it could not be read, in which case the block stays hidden).
const awsMode = ref(null)
const quickCreateUrl = ref('')
const roleArn = ref('')
const connecting = ref(false)
const connectError = ref('')
const connected = ref(false)
// Phase 29: the Disconnect flow. The confirm is one inline line, then the DELETE.
const confirmDisconnect = ref(false)
const disconnecting = ref(false)

const emailValid = computed(() => EMAIL_RE.test(email.value.trim()))
const showAws = computed(() => awsMode.value !== null)
const isOperator = computed(() => awsMode.value === 'operator')
// What a connected account is scanning: slice's own account, or the user's role.
const scanningLine = computed(() =>
  isOperator.value
    ? "Scanning slice's own AWS account once a day."
    : `Scanning ${roleArn.value || 'your AWS account'} once a day.`,
)

function applyConnect(info) {
  awsMode.value = info.mode === 'operator' ? 'operator' : 'connect'
  quickCreateUrl.value = info.quick_create_url || ''
  if (info.role_arn) roleArn.value = info.role_arn
  connected.value = info.status === 'connected'
  confirmDisconnect.value = false
}

if (props.connectInfo) applyConnect(props.connectInfo)

// Phase 25: the monthly budget cap, Settings only. The field holds the current cap
// (the config default until the user sets one). The screen's one Save PUTs it along
// with the email when it has changed; `capLoadedValue` is what the field held on load.
const capInput = ref('')
const capIsDefault = ref(false)
const capLoaded = ref(false)
const capLoadedValue = ref('')
const capError = ref('')

const capNumber = computed(() => {
  const raw = String(capInput.value).trim()
  if (raw === '') return NaN
  return Number(raw)
})
// Mirrors the gateway's rule so the button only enables for a value it will accept.
const capValid = computed(() => {
  const n = capNumber.value
  if (!Number.isFinite(n) || n < 1 || n > 10000) return false
  return Math.round(n * 100) === n * 100
})
// The cap only takes part in Save once it has loaded; until then (or if the read
// failed) Save writes the email alone rather than blocking on a field it cannot check.
const capChanged = computed(() => capLoaded.value && String(capInput.value).trim() !== capLoadedValue.value)
const canSave = computed(() => emailValid.value && !saving.value && !(capChanged.value && !capValid.value))

// The slider covers everyday caps and stretches when the saved one is bigger; the field
// beside it takes any allowed amount.
const sliderMax = computed(() => {
  const saved = Number(capLoadedValue.value)
  return saved > 100 ? Math.min(10000, Math.ceil(saved / 50) * 100) : 200
})
const sliderValue = computed(() =>
  Number.isFinite(capNumber.value) ? Math.min(sliderMax.value, Math.max(1, Math.round(capNumber.value))) : 1,
)

function onSlide(event) {
  capInput.value = Number(event.target.value).toFixed(2)
}

watch([capNumber, capValid, capChanged], () => {
  emit('cap-preview', capChanged.value && capValid.value ? capNumber.value : null)
})

async function loadBudget() {
  try {
    const b = await getBudget()
    capInput.value = typeof b.cap_usd === 'number' ? b.cap_usd.toFixed(2) : ''
    capLoadedValue.value = String(capInput.value).trim()
    capIsDefault.value = Boolean(b.is_default)
    capLoaded.value = true
  } catch (e) {
    if (e instanceof AuthError) session.value = null
    capError.value = 'Could not read the current cap.'
  }
}

// PUT the cap when it changed. True when there was nothing to do or it saved; false
// (with the error shown) when the write failed, so Save stays on this screen.
async function saveBudgetIfChanged() {
  if (!capChanged.value) return true
  capError.value = ''
  try {
    const reply = await putBudget(Number(capNumber.value.toFixed(2)))
    capInput.value = typeof reply.cap_usd === 'number' ? reply.cap_usd.toFixed(2) : capInput.value
    capLoadedValue.value = String(capInput.value).trim()
    capIsDefault.value = Boolean(reply.is_default)
    emit('budget-saved', reply)
    return true
  } catch (e) {
    if (e instanceof AuthError) return false
    capError.value = e && e.message ? e.message : 'Could not save the cap. Try again.'
    return false
  }
}

// Read GET /scanner/connect and reflect it into the AWS block. Used on mount and
// again right after a successful connect so the status shows what the backend now sees.
async function loadConnect() {
  try {
    applyConnect(await getJson('/scanner/connect'))
  } catch (e) {
    // Treat an unreadable scanner as "no AWS block" rather than blocking setup.
    if (e instanceof AuthError) session.value = null
    awsMode.value = null
  }
}

// One call shape for the three AWS actions: connect a role (POST {role_arn}), the
// operator's reconnect (POST with an empty body), and disconnect (DELETE). Every one
// re-reads GET /scanner/connect afterwards rather than assuming, so the block shows what
// the scanner now sees.
async function awsCall(method, body) {
  const res = await fetch(apiBase() + '/scanner/connect', {
    method,
    headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
    body: body === undefined ? undefined : JSON.stringify(body),
  })
  if (res.status === 401) {
    session.value = null
    return false
  }
  if (!res.ok) {
    const reply = await res.json().catch(() => null)
    throw new Error((reply && reply.error && reply.error.message) || 'Could not update the AWS connection.')
  }
  await loadConnect()
  emit('aws-changed')
  return true
}

async function reconnectOperator() {
  if (connecting.value) return
  connecting.value = true
  connectError.value = ''
  try {
    await awsCall('POST', {})
  } catch (e) {
    connectError.value = e && e.message ? e.message : 'Could not reach the gateway. Try again.'
  } finally {
    connecting.value = false
  }
}

async function disconnectAws() {
  if (disconnecting.value) return
  disconnecting.value = true
  connectError.value = ''
  try {
    await awsCall('DELETE')
  } catch (e) {
    connectError.value = e && e.message ? e.message : 'Could not reach the gateway. Try again.'
  } finally {
    disconnecting.value = false
    confirmDisconnect.value = false
  }
}

onMounted(async () => {
  try {
    const profile = await getJson('/account/profile')
    if (profile.email) email.value = profile.email
  } catch (e) {
    // A load failure just leaves the email blank; the user can type one.
    if (e instanceof AuthError) session.value = null
  }
  await loadConnect()
  if (isSettings.value) await loadBudget()
})

// The one Save: the email (which is what confirms the profile on first-time setup),
// then in Settings the cap when it changed, then 'done' so the caller moves on. A
// failed cap write leaves the screen up with the error under the cap field.
async function saveAndContinue() {
  if (!canSave.value) return
  saving.value = true
  saveError.value = ''
  try {
    const res = await fetch(apiBase() + '/account/profile', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ email: email.value.trim() }),
    })
    if (res.status === 401) {
      session.value = null
      return
    }
    if (!res.ok) {
      const body = await res.json().catch(() => null)
      saveError.value = (body && body.error && body.error.message) || 'Could not save. Try again.'
      return
    }
    if (isSettings.value && !(await saveBudgetIfChanged())) return
    emit('done')
  } catch (e) {
    saveError.value = 'Could not reach the gateway. Try again.'
  } finally {
    saving.value = false
  }
}

async function connectAws() {
  const arn = roleArn.value.trim()
  if (!arn || connecting.value) return
  connecting.value = true
  connectError.value = ''
  try {
    const res = await fetch(apiBase() + '/scanner/connect', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ role_arn: arn }),
    })
    if (res.status === 401) {
      session.value = null
      return
    }
    const body = await res.json().catch(() => null)
    if (!res.ok) {
      connectError.value = (body && body.error && body.error.message) || 'Could not verify the role. Check the ARN.'
      return
    }
    // Re-read the status from the backend rather than assuming success, so the
    // status line reflects what the scanner actually sees after the assume-role.
    await loadConnect()
    emit('aws-changed')
  } catch (e) {
    connectError.value = 'Could not reach the gateway. Try again.'
  } finally {
    connecting.value = false
  }
}
</script>

<template>
  <main class="setup">
    <div v-if="!isSettings" class="welcome">
      <div class="wrap">
        <span class="brand"><img class="brand-logo" :src="cake" alt="" />slice</span>
        <h1>Two quick things</h1>
        <p>So slice can reach you when it matters.</p>
      </div>
    </div>
    <div class="wrap">
      <h2 v-if="isSettings" class="sr-only">Settings</h2>

      <section class="section split">
        <div>
          <h2>Email</h2>
          <p class="soft">For budget warnings and AWS alerts.<template v-if="isSettings"> If your GitHub profile shows a public email, your next login switches back to that one.</template></p>
        </div>
        <div>
          <input
            v-model="email"
            type="email"
            class="input"
            placeholder="you@example.com"
            autocomplete="email"
            spellcheck="false"
            aria-label="Email"
          />
        </div>
      </section>

      <section v-if="isSettings" class="section split">
        <div>
          <h2>Monthly budget cap<span v-if="capLoaded && capIsDefault"> (default)</span></h2>
          <p class="soft">slice blocks your requests when spend reaches this. It warns you by email at 80%.</p>
        </div>
        <div>
          <div class="cap">
            <input
              type="range"
              min="1"
              :max="sliderMax"
              step="1"
              :value="sliderValue"
              :disabled="!capLoaded"
              aria-label="Monthly budget cap slider"
              @input="onSlide"
            />
            <label class="cap-field">
              <span aria-hidden="true">$</span>
              <input
                v-model="capInput"
                type="number"
                inputmode="decimal"
                min="1"
                max="10000"
                step="0.01"
                class="input"
                placeholder="25.00"
                aria-label="Monthly budget cap in dollars"
              />
            </label>
          </div>
          <p v-if="capChanged && !capValid" class="error" role="alert">Enter an amount from 1.00 to 10000.00, in dollars and cents.</p>
          <p v-if="capError" class="error" role="alert">{{ capError }}</p>
        </div>
      </section>

      <section v-if="showAws" class="section split aws">
        <div>
          <h2>AWS bill</h2>
          <p class="soft">Optional. See your cloud bill next to your AI spend. slice can only read.</p>
        </div>
        <div class="aws-side">
          <p class="aws-status">
            <img class="aws-mark" :src="awsMark" alt="AWS" />
            <b>{{ connected ? 'connected' : 'not connected' }}</b>
          </p>

          <!-- Connected: what is being scanned, and Disconnect behind a one-line confirm. -->
          <template v-if="connected">
            <p class="scanning">{{ scanningLine }}</p>
            <div v-if="confirmDisconnect" class="confirm" role="group" aria-label="Confirm disconnect">
              <p>Stop scanning AWS? Your AI spend data stays.</p>
              <div class="actions">
                <button type="button" class="btn" :disabled="disconnecting" @click="disconnectAws">
                  {{ disconnecting ? 'Disconnecting' : 'Yes, disconnect' }}
                </button>
                <button type="button" class="link" :disabled="disconnecting" @click="confirmDisconnect = false">Keep it</button>
              </div>
            </div>
            <button v-else type="button" class="btn line" @click="confirmDisconnect = true">Disconnect</button>
          </template>

          <!-- The operator, switched off: one Reconnect, no role needed. -->
          <template v-else-if="isOperator">
            <p>slice scans its own AWS account. No role needed.</p>
            <button type="button" class="btn line" :disabled="connecting" @click="reconnectOperator">
              {{ connecting ? 'Reconnecting' : 'Reconnect' }}
            </button>
          </template>

          <!-- Everyone else, not connected: the role flow as before. -->
          <template v-else>
            <p>
              Create a read-only role in your AWS account, then paste its ARN here. It reads
              your account name, your costs and the setup mistakes slice checks for. It cannot
              open your files or change anything.
            </p>
            <a v-if="quickCreateUrl" class="btn line" :href="quickCreateUrl" target="_blank" rel="noopener">Create the read-only role in AWS</a>
            <div class="role">
              <input
                v-model="roleArn"
                class="input"
                placeholder="arn:aws:iam::123456789012:role/slice-scanner"
                spellcheck="false"
                aria-label="Role ARN"
              />
              <button type="button" class="btn" :disabled="!roleArn.trim() || connecting" @click="connectAws">
                {{ connecting ? 'Connecting…' : 'Connect' }}
              </button>
            </div>
          </template>
          <p v-if="connectError" class="error" role="alert">{{ connectError }}</p>
        </div>
      </section>

      <section v-if="isSettings" class="section split">
        <div>
          <h2>Your data</h2>
          <p class="soft">See what slice keeps, or ask for it to be deleted.</p>
        </div>
        <div class="actions">
          <a class="btn line" href="https://sliceapp.dev/privacy" target="_blank" rel="noopener">Read the privacy page</a>
          <a class="ask-link" href="https://github.com/jjk30/slice/issues" target="_blank" rel="noopener">Ask for deletion on GitHub</a>
        </div>
      </section>

      <section class="section split">
        <div></div>
        <div>
          <p v-if="saveError" class="error" role="alert">{{ saveError }}</p>
          <div class="actions">
            <button type="button" class="btn submit" :disabled="!canSave" @click="saveAndContinue">
              {{ saving ? 'Saving…' : (isSettings ? 'Save' : 'Save and continue') }}
            </button>
            <button v-if="showAws && !connected && !isOperator && !isSettings" type="button" class="link" :disabled="!canSave" @click="saveAndContinue">Connect AWS later</button>
          </div>
        </div>
      </section>
    </div>
  </main>
</template>

<style scoped>
.welcome {
  padding-block: 24px 56px;
  background: var(--pink);
}

.welcome h1 {
  margin-top: 48px;
  font-size: clamp(38px, 6vw, 88px);
}

.welcome p {
  margin-top: 14px;
  font-size: 18px;
}

/* The first section sits right under the pink band, so it needs no rule. */
.section:first-of-type {
  border-top: 0;
}

.input {
  width: 100%;
  max-width: 440px;
  min-height: 52px;
  padding: 0 16px;
  border: 2px solid var(--ink);
  border-radius: 14px;
  background: #fff;
  font-size: 17px;
}

.cap {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px 18px;
  max-width: 560px;
}

.cap input[type='range'] {
  flex: 1 1 200px;
  min-height: 44px;
  accent-color: var(--cherry);
}

.cap-field {
  display: flex;
  align-items: center;
  gap: 8px;
  font: 400 24px/1 var(--display);
}

.cap-field .input {
  width: 170px;
  font: 400 21px/1 var(--display);
}

.aws-side {
  display: grid;
  gap: 14px;
  justify-items: start;
}

.aws-side > p {
  max-width: 36em;
}

.aws-status {
  display: flex;
  align-items: center;
  gap: 12px;
}

.aws-mark {
  height: 32px;
  width: auto;
}

.scanning {
  overflow-wrap: anywhere;
}

.confirm {
  padding: 18px 20px;
  border-radius: 16px;
  background: var(--rose);
}

.confirm .actions {
  margin-top: 14px;
}

.role {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  width: 100%;
}

.role .input {
  flex: 1 1 260px;
}

.error {
  margin-block: 10px;
}

.ask-link {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
}

@media (max-height: 520px) and (min-aspect-ratio: 4/3) {
  .welcome {
    padding-block: 12px 26px;
  }

  .welcome h1 {
    margin-top: 16px;
    font-size: clamp(30px, 6vw, 48px);
  }

  .welcome p {
    margin-top: 6px;
    font-size: 16px;
  }
}
</style>
