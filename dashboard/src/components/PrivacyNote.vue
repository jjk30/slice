<script setup>
import { ref } from 'vue'
import cake from '../assets/cake.svg'

// The question before the first sign-in: what slice keeps, then yes or no. The same words
// as the note on the website. Yes emits 'agree'; No, Escape and a click outside only close
// it, so the reader stays on the page they were on.
const emit = defineEmits(['agree'])
const dialog = ref(null)

function open() {
  dialog.value?.showModal()
}

function close() {
  dialog.value?.close()
}

function agree() {
  close()
  emit('agree')
}

defineExpose({ open })
</script>

<template>
  <dialog ref="dialog" class="privacy" aria-labelledby="privacy-title" tabindex="-1" autofocus @click.self="close">
    <div class="top">
      <img :src="cake" alt="" width="64" height="64" />
      <h2 id="privacy-title">Before you sign in</h2>
    </div>
    <div class="body">
      <ul>
        <li><b>What slice keeps</b>Your GitHub username, your email, and the model, tokens and cost of each request. The text of your prompts is not saved.</li>
        <li><b>What it never keeps</b>Your Anthropic key or your GitHub password.</li>
        <li><b>Cookies</b>One, to keep you signed in. No ads and no tracking.</li>
      </ul>
      <p class="more"><a href="https://sliceapp.dev/privacy" target="_blank" rel="noopener">Read the full privacy page</a></p>
    </div>
    <div class="foot">
      <p class="ask">Is that OK with you?</p>
      <div class="answers">
        <button type="button" class="btn" @click="agree">Yes, I agree</button>
        <button type="button" class="btn line" @click="close">No</button>
      </div>
    </div>
  </dialog>
</template>

<style scoped>
.privacy {
  width: min(480px, calc(100vw - 32px));
  max-height: calc(100svh - 32px);
  margin: auto;
  padding: 0;
  overflow: hidden;
  border: 0;
  border-radius: 26px;
  background: #fff;
  color: var(--ink);
}

.privacy::backdrop {
  background: rgba(51, 7, 27, .72);
}

.privacy:focus {
  outline: none;
}

/* The middle scrolls if it has to; the question and its two answers always stay put. */
.privacy[open] {
  display: flex;
  flex-direction: column;
  animation: serve .45s cubic-bezier(.3, 1.4, .5, 1);
}

@keyframes serve {
  from { transform: translateY(60px) rotate(-3deg); opacity: 0; }
}

.top,
.foot {
  flex: none;
}

.top {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 22px 26px 20px;
  background: var(--pink);
}

h2 {
  font-size: 27px;
}

.body {
  overflow: auto;
  padding: 22px 26px 6px;
}

.foot {
  padding: 14px 26px 22px;
}

ul {
  display: grid;
  gap: 12px;
}

li b {
  display: block;
  font-weight: 600;
}

.more {
  margin-top: 16px;
  font-size: 15px;
}

.ask {
  font-size: 18px;
  font-weight: 600;
}

.answers {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 12px;
}

/* A phone on its side: a wide, low note with the three facts next to each other. */
@media (max-height: 520px) and (min-aspect-ratio: 4/3) {
  .privacy {
    width: min(780px, calc(100vw - 28px));
    max-height: calc(100svh - 16px);
    border-radius: 20px;
  }

  .top {
    gap: 12px;
    padding: 10px 22px;
  }

  .top img {
    width: 36px;
    height: 36px;
  }

  h2 {
    font-size: 20px;
  }

  .body {
    padding: 14px 22px 4px;
    font-size: 14px;
    line-height: 1.45;
  }

  ul {
    grid-template-columns: 1.5fr 1fr 1fr;
    gap: 18px;
  }

  .more {
    margin-top: 10px;
    font-size: 14px;
  }

  .foot {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px 20px;
    padding: 10px 22px 14px;
  }

  .ask {
    font-size: 16px;
  }

  .answers {
    margin-top: 0;
  }

  .answers .btn {
    min-height: 44px;
  }
}
</style>
