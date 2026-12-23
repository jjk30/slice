<script setup>
import { computed } from 'vue'
import { money, compactInt, percent, monthName, nextMonthStart } from '../format.js'
import BudgetCake from './BudgetCake.vue'

// The account budget, at the top of the dashboard and of Settings: what is left to
// spend, said big, and the cake with the spent share cut out.
//
// `data` is the /dashboard/teams payload, or null while loading; `failed` means the load
// failed and a dash should replace "Loading…". The cap is per account, so there is one
// budget (`data.budget`); the per-label breakdown is TeamLabels.vue. `previewCap` is a
// cap being tried out in Settings but not saved yet: the cake and the figures follow it.
const props = defineProps({
  data: { type: Object, default: null },
  failed: { type: Boolean, default: false },
  previewCap: { type: Number, default: null },
})

const budget = computed(() => (props.data ? props.data.budget || null : null))
const num = (v) => (typeof v === 'number' ? v : NaN)

const cap = computed(() => props.previewCap ?? num(budget.value?.budget_usd))
// "Used" is budget_used_usd, the live gate counter the cap is enforced against, or the
// recorded spend when Redis is down (budget_source says which).
const used = computed(() => num(budget.value?.budget_used_usd))
const left = computed(() => {
  if (props.previewCap === null) return num(budget.value?.remaining_usd)
  return Math.max(0, props.previewCap - used.value)
})
const known = computed(() => Number.isFinite(cap.value) && cap.value > 0 && Number.isFinite(used.value))
const share = computed(() => (known.value ? Math.max(0, Math.min(used.value / cap.value, 1)) : 0))
const shareWords = computed(() => {
  if (share.value > 0 && share.value < 0.01) return 'less than 1%'
  return percent(share.value).replace(/\.0%$/, '%')
})

const bigLeft = computed(() => {
  if (budget.value) return money(left.value)
  return props.failed ? '-' : ''
})
const heading = computed(() => {
  if (!budget.value) return props.failed ? 'Budget unavailable' : 'Loading…'
  const month = monthName(props.data.month)
  return month ? `left to spend in ${month}` : 'left to spend this month'
})

const warnAt = computed(() => {
  const r = Number(props.data?.warn_ratio)
  return Number.isFinite(r) && r > 0 ? `slice emails you at ${Math.round(r * 100)}% and stops at 100%.` : 'slice stops at 100%.'
})
const say = computed(() => {
  if (!known.value) return ''
  if (used.value >= cap.value) {
    const back = nextMonthStart(props.data.month)
    return `The plate is empty. slice is blocking new requests until the cake comes back${back ? ` on ${back}` : ' next month'}. Raise the cap in Settings to keep going now.`
  }
  if (used.value > 0) return `You have eaten ${money(used.value)} of a ${money(cap.value)} cake, ${shareWords.value} of it. ${warnAt.value}`
  return `Nobody has touched the cake yet. Each cherry is a tenth of your ${money(cap.value)} cap. ${warnAt.value}`
})
const defaultNote = computed(() =>
  props.previewCap === null && props.data?.budget_default ? 'This is the starting cap. You can change it in Settings.' : '',
)

const sourceNote = computed(() =>
  budget.value?.budget_source === 'postgres' ? 'The live counter is unavailable, so this uses recorded spend.' : '',
)

// The gate counter also carries the routing judge's own calls, which never become a
// request row, so it can sit a little above the recorded spend. Said once, in plain
// words, only when the budget is on the counter and the two figures differ.
const judgeNote = computed(() => {
  const b = budget.value
  if (!b || b.budget_source !== 'redis') return ''
  const spend = num(b.spend_usd)
  if (!Number.isFinite(used.value) || !Number.isFinite(spend) || used.value === spend) return ''
  return "Budget also counts the routing judge's own calls, so it can sit a little above real spend."
})

// One figure per Anthropic family in the gateway's pricing table: about how many tokens
// the dollars left would buy on that model alone. The gateway works them out; while a cap
// is only being tried out they are worked out here from the same blended price.
// Mythos is in the price table but only open to a few organisations, so it is left out.
const NOT_PUBLIC = ['Mythos']
const blend = computed(() => props.data?.token_blend || { input: 3, output: 1 })
const tokens = computed(() => {
  const rows = props.data?.token_estimates
  if (!Array.isArray(rows)) return []
  return rows.filter((row) => !NOT_PUBLIC.includes(row.family)).map((row) => {
    const price = num(row.blended_usd_per_million)
    const count = props.previewCap === null ? row.tokens : price > 0 ? (left.value / price) * 1e6 : null
    return {
      family: row.family,
      count: compactInt(count),
      title:
        `Assumes ${blend.value.input} input tokens for every ${blend.value.output} output token ` +
        `at ${row.model}'s list price: $${row.input_usd_per_million} in and ` +
        `$${row.output_usd_per_million} out per million tokens. An estimate, not a promise.`,
    }
  })
})
</script>

<template>
  <section class="budget" aria-labelledby="budget-title">
    <div>
      <h1 id="budget-title"><span v-if="bigLeft" class="left" :style="{ '--chars': bigLeft.length }">{{ bigLeft }}</span> {{ heading }}</h1>
      <p v-if="say" class="say">{{ defaultNote ? `${say} ${defaultNote}` : say }}</p>
      <p v-if="judgeNote" class="note judge-note">{{ judgeNote }}</p>
      <p v-if="sourceNote" class="note">{{ sourceNote }}</p>
      <template v-if="tokens.length">
        <p id="token-title" class="token-title">Enough for about this many tokens on one model</p>
        <ul class="tokens" aria-labelledby="token-title">
          <li v-for="t in tokens" :key="t.family" :title="t.title"><b>{{ t.count }}</b> {{ t.family }}</li>
        </ul>
      </template>
    </div>
    <div
      class="cake-box"
      role="progressbar"
      aria-label="Monthly budget used"
      aria-valuemin="0"
      :aria-valuenow="known ? Math.round(share * 100) : undefined"
      aria-valuemax="100"
      :aria-valuetext="known ? `${money(used)} of ${money(cap)}` : undefined"
    >
      <BudgetCake :eaten="share" />
    </div>
  </section>
</template>

<style scoped>
.budget {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1.05fr);
  gap: 20px 4vw;
  align-items: center;
  padding-block: 16px 44px;
}

h1 {
  container-type: inline-size;
  font-size: clamp(24px, 2.5vw, 34px);
}

.left {
  display: block;
  margin-bottom: 12px;
  /* One line whatever the amount: a long one gets smaller to fit beside the cake. */
  font-size: min(clamp(56px, 8.2vw, 124px), 100cqi / (var(--chars) * .75));
  white-space: nowrap;
  line-height: .95;
  letter-spacing: -.055em;
}

.say {
  margin-top: 14px;
  max-width: 34em;
  font-size: 17px;
}

.note {
  margin-top: 8px;
  max-width: 38em;
  font-size: 15px;
}

.token-title {
  margin-top: 22px;
  padding-top: 16px;
  border-top: 2px solid var(--ink);
  font-size: 15px;
}

.tokens {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 10px 20px;
  margin-top: 8px;
  font-size: 15px;
}

.tokens b {
  display: block;
  font: 400 20px/1.15 var(--display);
  letter-spacing: -.02em;
}

.cake-box {
  width: 100%;
  max-width: 600px;
  justify-self: center;
}

@media (max-width: 820px) and (max-aspect-ratio: 1/1) {
  .budget {
    grid-template-columns: minmax(0, 1fr);
  }

  .cake-box {
    max-width: 400px;
    order: -1;
  }

  .tokens {
    justify-content: flex-start;
    gap: 10px 28px;
  }
}

/* A phone on its side: words and cake side by side, both inside one screen. */
@media (max-height: 520px) and (min-aspect-ratio: 4/3) {
  .budget {
    gap: 10px 4vw;
    padding-block: 4px 22px;
  }

  h1 {
    font-size: clamp(19px, 2.5vw, 26px);
  }

  .left {
    margin-bottom: 6px;
    font-size: min(clamp(44px, 8.2vw, 76px), 100cqi / (var(--chars) * .75));
  }

  .say {
    margin-top: 8px;
    font-size: 15px;
    line-height: 1.4;
  }

  .note {
    margin-top: 5px;
    font-size: 13px;
    line-height: 1.4;
  }

  .token-title {
    margin-top: 10px;
    padding-top: 8px;
    font-size: 13px;
  }

  .tokens {
    margin-top: 4px;
    gap: 6px 14px;
    font-size: 13px;
  }

  .tokens b {
    font-size: 16px;
  }

  .cake-box {
    max-width: calc((100svh - 80px) * 1.35);
  }
}
</style>
