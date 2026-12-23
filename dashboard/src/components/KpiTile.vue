<script setup>
// One of the month's numbers: a label, a big figure, a line under it. It is a group in
// the <dl class="numbers"> App.vue lays out. `value` is already formatted by the parent;
// null means still loading, or a dash once the load has failed. `icon` is an optional
// image before the label. `words` is for a value that is a phrase, not a figure, so it
// is set smaller. `alert` colours the figure cherry.
defineProps({
  label: { type: String, required: true },
  value: { type: String, default: null },
  sub: { type: String, default: '' },
  failed: { type: Boolean, default: false },
  words: { type: Boolean, default: false },
  alert: { type: Boolean, default: false },
  icon: { type: String, default: '' },
  iconAlt: { type: String, default: '' },
})
</script>

<template>
  <div class="kpi">
    <dt class="kpi-label"><img v-if="icon" class="kpi-icon" :src="icon" :alt="iconAlt" />{{ label }}</dt>
    <dd v-if="(value === null || value === undefined) && !failed" class="loading">Loading…</dd>
    <dd v-else class="big kpi-value" :class="{ words, alert }" :style="words ? null : { '--chars': (value ?? '-').length }">{{ value ?? '-' }}</dd>
    <dd v-if="sub || $slots.default" class="kpi-sub"><slot>{{ sub }}</slot></dd>
  </div>
</template>

<style scoped>
.kpi {
  container-type: inline-size;
}

.kpi-label {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.kpi-icon {
  height: 20px;
  width: auto;
}

.kpi-value {
  margin-top: 4px;
  /* A figure stays on one line: a long one gets smaller to fit its column instead of
     breaking. .75em is a little more than the display font's average character. */
  font-size: min(var(--size, clamp(28px, 2.7vw, 40px)), 100cqi / (var(--chars) * .75));
  white-space: nowrap;
}

.kpi-value.words {
  font-size: 22px;
  white-space: normal;
  line-height: 1.15;
  margin-top: 8px;
}

.kpi-value.alert {
  color: var(--cherry);
}

.kpi-sub {
  margin-top: 6px;
  color: var(--soft);
}
</style>
