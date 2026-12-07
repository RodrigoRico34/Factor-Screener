<!--
  Author:      Timmy Marendaz
  Created:     01.12.2026
  Modified:    01.12.2026
  Description: The 4 momentum scores of a stock (1m, 3m, 6m, 12m) shown as cards on the detail page (US-211)
               Scores are shown in percent with 2 decimals, green when positive and red when negative
-->

<script setup>
const props = defineProps({
  stock: {
    type: Object,
    required: true,
  },
})

// Field of the API for each horizon
const horizons = [
  { key: 'score_1m', label: '1 mois' },
  { key: 'score_3m', label: '3 mois' },
  { key: 'score_6m', label: '6 mois' },
  { key: 'score_12m', label: '12 mois' },
]

// 0.2741 -> "+27.41 %" and -0.046 -> "−4.60 %", no value -> "—"
function formatPercent(score) {
  if (score === null || score === undefined) {
    return '—'
  }
  const sign = score >= 0 ? '+' : '−'
  return `${sign}${Math.abs(score * 100).toFixed(2)} %`
}

function colorClass(score) {
  if (score === null || score === undefined) {
    return 'neutral'
  }
  return score >= 0 ? 'positive' : 'negative'
}
</script>

<template>
  <section class="momentum">
    <h2>Momentum par horizon</h2>
    <p class="subtitle">Rendement cumulé sur chaque période</p>

    <div class="cards">
      <div v-for="horizon in horizons" :key="horizon.key" class="card">
        <span class="label">{{ horizon.label }}</span>
        <span class="value" :class="colorClass(props.stock[horizon.key])">
          {{ formatPercent(props.stock[horizon.key]) }}
        </span>
      </div>
    </div>
  </section>
</template>

<style scoped>
.momentum {
  margin-top: 48px;
}

.subtitle {
  margin: 4px 0 20px;
  color: var(--fs-texte-secondaire);
  font-size: 13px;
}

.cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.card {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 24px;
  border: 1px solid var(--fs-bordure-defaut);
  border-radius: 12px;
  background-color: var(--fs-fond-surface);
}

.label {
  color: var(--fs-texte-secondaire);
  font-size: 11px;
  font-weight: 500;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.value {
  font-family: var(--fs-font-mono);
  font-size: 30px;
  line-height: 38px;
}

.positive {
  color: var(--fs-signal-positif);
}

.negative {
  color: var(--fs-signal-negatif);
}

.neutral {
  color: var(--fs-texte-discret);
}

/* 2 cards per row on tablets */
@media (max-width: 900px) {
  .cards {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>