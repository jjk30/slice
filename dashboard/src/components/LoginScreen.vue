<script setup>
import { computed, ref } from 'vue'
import { apiBase } from '../api.js'
import { lastLogin, forgetLogin, hasAgreed, rememberAgreed } from '../auth.js'
import cake from '../assets/cake.svg'
import Icon from './Icon.vue'
import PrivacyNote from './PrivacyNote.vue'

// Phase 21: GitHub sign-in for the dashboard. The button is a full-page redirect to the
// gateway's /auth/github/login, which sends the browser to GitHub and back and sets the
// session cookie. If the browser came back from a cancelled or failed sign-in, the URL
// carries ?login=denied or ?login=failed and we show one plain line about it.
// Phase 22a: `signedOut` is set by App.vue right after a Log out, so this screen shows a
// one-line "Signed out" note instead of looking like a fresh, never-signed-in visit.
// Returning mode: when a previous sign-in left its GitHub username in localStorage (see
// rememberLogin in auth.js, written only from the gateway's own session), the heading
// says "Welcome back, {name}." It is the same GitHub sign-in either way; the name is only
// wording. "Use a different account" forgets the name and drops the screen back to the
// plain mode without a reload.
// Nobody is sent to GitHub before they have said yes to the privacy note. A yes is
// remembered in this browser (auth.js); a no just closes the note, and the next click on
// the button asks again.
const props = defineProps({
  signedOut: { type: Boolean, default: false },
})

const remembered = ref(lastLogin())

function useDifferentAccount() {
  forgetLogin()
  remembered.value = null
}

const loginError = computed(() => {
  const reason = new URLSearchParams(window.location.search).get('login')
  if (reason === 'denied') return 'Sign-in was cancelled on GitHub.'
  if (reason === 'failed') return 'Sign-in did not complete. Try again.'
  return ''
})

const note = ref(null)

function goToGitHub() {
  window.location.href = apiBase() + '/auth/github/login'
}

function signIn() {
  if (hasAgreed()) goToGitHub()
  else note.value.open()
}

function onAgree() {
  rememberAgreed()
  goToGitHub()
}
</script>

<template>
  <main class="login">
    <div class="wrap">
      <div>
        <a class="brand" href="https://sliceapp.dev/"><img class="brand-logo" :src="cake" alt="" />slice</a>
        <h1>{{ remembered ? `Welcome back, ${remembered}.` : 'See where your AI money goes.' }}</h1>
        <p v-if="signedOut && !loginError && !remembered" class="signed-out" role="status">Signed out</p>
        <p v-if="loginError" class="login-error" role="alert">{{ loginError }}</p>
        <div class="actions">
          <button type="button" class="btn" @click="signIn"><Icon name="github" />Log in with GitHub</button>
          <button v-if="remembered" type="button" class="link" @click="useDifferentAccount">Use a different account</button>
        </div>
        <div class="small-print">
          <p class="cookie-note">
            slice keeps your GitHub username, your email, and the model, tokens and cost of
            each request. Never your Anthropic key. One cookie keeps you signed in.
            <a href="https://sliceapp.dev/privacy" target="_blank" rel="noopener">Read the privacy page</a>
          </p>
          <p class="new-here">
            New here? Install the CLI first, about three minutes.
            <a href="https://sliceapp.dev/how-to">Set up slice</a>
          </p>
        </div>
      </div>
      <img class="cake" :src="cake" alt="" />
    </div>
    <PrivacyNote ref="note" @agree="onAgree" />
  </main>
</template>

<style scoped>
.login {
  min-height: 100vh;
  min-height: 100svh;
  display: grid;
  align-items: center;
  overflow: hidden;
  background: var(--pink);
}

.wrap {
  width: 100%;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 40px 6vw;
  align-items: center;
  padding-block: 40px;
}

.brand {
  width: fit-content;
}

h1 {
  margin-top: 34px;
  font-size: clamp(38px, 5vw, 76px);
  overflow-wrap: anywhere;
}

.signed-out,
.login-error {
  margin-top: 16px;
  font-size: 18px;
  font-weight: 600;
}

/* Cherry text is too faint on pink, so the error sits on white. */
.login-error {
  width: fit-content;
  padding: 8px 16px;
  border-radius: 12px;
  background: #fff;
  color: var(--cherry);
}

.actions {
  margin-top: 30px;
}

.actions .btn {
  min-height: 56px;
  padding: 0 28px;
  font-size: 17px;
}

.small-print {
  display: grid;
  gap: 10px;
  max-width: 34em;
  margin-top: 32px;
  padding-top: 18px;
  border-top: 2px solid var(--ink);
}

.cake {
  width: min(100%, 520px);
  height: auto;
  justify-self: center;
  animation: land .8s cubic-bezier(.3, 1.35, .5, 1);
}

@keyframes land {
  from { transform: translateY(-70vh) rotate(-24deg); }
}

/* A phone held upright: logo, cake, then the words. */
@media (max-width: 820px) and (max-aspect-ratio: 1/1) {
  .wrap {
    grid-template-columns: minmax(0, 1fr);
    gap: 0;
    padding-block: 24px 32px;
  }

  .wrap > div {
    display: contents;
  }

  .brand {
    order: -2;
  }

  .cake {
    order: -1;
    width: min(56vw, 30svh);
    margin-top: 28px;
    justify-self: start;
  }

  h1 {
    margin-top: 24px;
  }

  .actions {
    margin-top: 22px;
  }

  .small-print {
    margin-top: 24px;
  }
}

/* On its side: everything fits one screen, cake on the right. */
@media (max-height: 520px) and (min-aspect-ratio: 4/3) {
  .wrap {
    grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr);
    gap: 0 5vw;
    padding-block: 14px;
  }

  h1 {
    margin-top: 12px;
    font-size: clamp(26px, 4.6vw, 42px);
  }

  .signed-out,
  .login-error {
    margin-top: 8px;
    font-size: 15px;
  }

  .actions {
    margin-top: 14px;
  }

  .actions .btn {
    min-height: 46px;
    padding: 0 22px;
    font-size: 16px;
  }

  .small-print {
    gap: 6px;
    max-width: none;
    margin-top: 14px;
    padding-top: 10px;
    font-size: 13px;
    line-height: 1.4;
  }

  .cake {
    width: min(100%, 72svh);
  }
}
</style>
