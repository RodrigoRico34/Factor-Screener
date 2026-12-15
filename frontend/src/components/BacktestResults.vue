<!--
  Author:      Samuel Theytaz
  Created:     15.12.2026
  Modified:    15.12.2026
  Description: Results of the backtest in four cards: annualized return, Sharpe ratio, max drawdown and positive / negative months
               The backend already sends the return, the drawdown and the ratio in percent
-->

<script setup>
defineProps({
  // Answer of POST /backtest
  result: {
    type: Object,
    required: true,
  },
})

// One decimal with the sign and the % symbol, like on the mockup
function formatPercent(value) {
  const sign = value > 0 ? '+' : ''
  return sign + value.toFixed(1) + ' %'
}
</script>

<template>
  <section class="results">
    <h2>Résultats</h2>

    <div class="cards">
      <div class="card">
        <p class="label">Rendement annualisé</p>
        <p class="value number" :class="result.annualized_return >= 0 ? 'positive' : 'negative'">
          {{ formatPercent(result.annualized_return) }}
        </p>
        <p class="caption">Performance moyenne par an</p>
      </div>

      <div class="card">
        <p class="label">Sharpe ratio</p>
        <p class="value number">{{ result.sharpe_ratio.toFixed(2) }}</p>
        <p class="caption">Rendement ajusté au risque</p>
      </div>

      <div class="card">
        <p class="label">Max drawdown</p>
        <p class="value number negative">{{ formatPercent(result.max_drawdown) }}</p>
        <p class="caption">Pire perte depuis un sommet</p>
      </div>

      <div class="card">
        <p class="label">Mois positifs / négatifs</p>
        <p class="value number">
          <span class="positive">{{ result.positive_months }}</span>
          <span class="separator"> / </span>
          <span class="negative">{{ result.negative_months }}</span>
        </p>
        <div class="months-bar">
          <span class="positive-bar" :style="{ flexGrow: result.positive_months }"></span>
          <span class="negative-bar" :style="{ flexGrow: result.negative_months }"></span>
        </div>
        <p class="caption">{{ Math.round(result.positive_months_ratio) }} % de mois positifs</p>
      </div>
    </div>
  </section>
</template>

<style scoped>
.results {
  margin-top: 40px;
}

.results h2 {
  margin-bottom: 16px;
}

.cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.card {
  padding: 24px;
  border: 1px solid var(--fs-bordure-defaut);
  border-radius: 12px;
  background-color: var(--fs-fond-surface);
}

.label {
  margin: 0 0 16px;
  color: var(--fs-texte-secondaire);
  font-size: 11px;
  font-weight: 500;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

.value {
  margin: 0 0 12px;
  color: var(--fs-texte-principal);
  font-size: 28px;
  font-weight: 500;
}

.caption {
  margin: 0;
  color: var(--fs-texte-secondaire);
  font-size: 14px;
}

.positive {
  color: var(--fs-signal-positif);
}

.negative {
  color: var(--fs-signal-negatif);
}

.separator {
  color: var(--fs-texte-discret);
}

.months-bar {
  display: flex;
  gap: 4px;
  margin-bottom: 12px;
}

.months-bar span {
  height: 4px;
  border-radius: 2px;
}

.positive-bar {
  background-color: var(--fs-signal-positif);
}

.negative-bar {
  background-color: var(--fs-signal-negatif);
}

@media (max-width: 1024px) {
  .cards {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 640px) {
  .cards {
    grid-template-columns: 1fr;
  }
}
</style>
