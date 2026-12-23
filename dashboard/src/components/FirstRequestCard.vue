<script setup>
import { ref } from 'vue'

// Shown under the budget when the account has never sent anything through slice. App.vue
// decides that (a month at zero is not enough: every month starts at zero) and takes the
// band away the moment the first request lands.
const LINES = [
  'export ANTHROPIC_BASE_URL=https://api.sliceapp.dev',
  'export ANTHROPIC_API_KEY=(your own Anthropic key)',
  'export ANTHROPIC_AUTH_TOKEN=(your slice key)',
]

const copied = ref(false)
let timer = null

async function copy() {
  try {
    await navigator.clipboard.writeText(LINES.join('\n'))
    copied.value = true
  } catch (e) {
    // Clipboard blocked (insecure origin, denied permission): the lines stay selectable.
    copied.value = false
  }
  if (timer) clearTimeout(timer)
  timer = setTimeout(() => { copied.value = false }, 1600)
}
</script>

<template>
  <section class="custard" aria-labelledby="first-title">
    <div class="wrap split">
      <div>
        <h2 id="first-title">Send your first request</h2>
        <p>
          Paste these three lines in the terminal where you run Claude Code, then send any
          prompt. This page updates the moment it lands.
        </p>
        <p>Or run <code>slice use claude-code</code> and it fills your slice key in for you.</p>
        <p><a href="https://sliceapp.dev/how-to" target="_blank" rel="noopener">Full setup, step by step</a></p>
      </div>
      <div class="term">
        <pre tabindex="0">export ANTHROPIC_BASE_URL=https://api.sliceapp.dev
export ANTHROPIC_API_KEY=<b>(your own Anthropic key)</b>
export ANTHROPIC_AUTH_TOKEN=<b>(your slice key)</b></pre>
        <button type="button" @click="copy">{{ copied ? 'Copied' : 'Copy' }}</button>
      </div>
    </div>
  </section>
</template>

<style scoped>
.split {
  align-items: center;
}

.term {
  display: flex;
  align-items: flex-start;
  border-radius: 16px;
  background: var(--ink);
  color: #fff;
}

pre {
  flex: 1;
  overflow-x: auto;
  padding: 20px 10px 20px 22px;
  font-size: 14px;
  line-height: 1.75;
}

pre b {
  font-weight: 400;
  color: var(--custard);
}

button {
  flex: none;
  margin: 10px;
  min-height: 44px;
  padding: 0 16px;
  border: 0;
  border-radius: 10px;
  background: var(--pink);
  color: var(--ink);
  font-weight: 600;
}

/* On a phone the button sits above the lines, so it never covers them. */
@media (max-width: 560px) {
  .term {
    flex-direction: column-reverse;
    align-items: stretch;
  }

  button {
    align-self: flex-end;
    margin-bottom: 0;
  }

  pre {
    padding-top: 6px;
    font-size: 13px;
  }
}
</style>
