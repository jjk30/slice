<script setup>
import cake from '../assets/cake.svg'

// The one screen the in-between moments share (signing out, saving settings): the same
// pink as LoginScreen, the cake, a heading and one sentence. The cake rocks while there is
// something to wait for; `failed` swaps the sentence for `failedNote` and stops it. The
// caller only supplies the words.
defineProps({
  title: { type: String, required: true },
  note: { type: String, required: true },
  failedNote: { type: String, required: true },
  failed: { type: Boolean, default: false },
})
</script>

<template>
  <main class="status" role="status" aria-live="polite">
    <img class="cake" :class="{ still: failed }" :src="cake" alt="" width="180" height="180" />
    <h1>{{ title }}</h1>
    <p>{{ failed ? failedNote : note }}</p>
  </main>
</template>

<style scoped>
.status {
  min-height: 100vh;
  min-height: 100svh;
  display: grid;
  place-content: center;
  justify-items: center;
  padding: 24px;
  background: var(--pink);
  text-align: center;
}

.cake {
  animation: rock 1.1s ease-in-out infinite alternate;
  transform-origin: 50% 90%;
}

.cake.still {
  animation: none;
}

@keyframes rock {
  from { transform: rotate(-7deg); }
  to { transform: rotate(7deg); }
}

h1 {
  margin-top: 26px;
  font-size: clamp(30px, 4vw, 52px);
}

p {
  margin-top: 14px;
  max-width: 30em;
  font-size: 17px;
}

@media (max-height: 520px) and (min-aspect-ratio: 4/3) {
  .cake {
    width: 110px;
    height: 110px;
  }

  h1 {
    margin-top: 14px;
  }

  p {
    margin-top: 8px;
  }
}
</style>
