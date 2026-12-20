<!--
  Author:      Samuel Theytaz
  Created:     17.11.2026
  Modified:    15.12.2026
  Description: Page to launch the momentum strategy backtest
               The global loading spinner is displayed while the API request is pending
               The results are shown under the button once the backtest is done
-->

<script setup>
import { ref } from 'vue'
import { runBacktest } from '@/services/api'
import ErrorMessage from '@/components/ErrorMessage.vue'
import BacktestResults from '@/components/BacktestResults.vue'

const loading = ref(false)
const error = ref(null)
const result = ref(null)

async function launchBacktest() {
  // Prevent duplicate requests, even if the handler is triggered programmatically
  if (loading.value) return

  loading.value = true
  result.value = null

  try {
    result.value = await runBacktest()
    // The error message stays on screen until the new try is done
    error.value = null
  } catch (requestError) {
    error.value = requestError
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <section class="backtest-page" aria-labelledby="backtest-title">
    <h1 id="backtest-title">Backtester</h1>
    <p class="subtitle">
      Lance un backtest pour évaluer les performances de la stratégie momentum.
    </p>

    <div class="backtest-panel">
      <div class="panel-copy">
        <h2>Stratégie momentum</h2>
        <p>Exécute le backtest avec les paramètres configurés côté serveur.</p>
      </div>

      <button
        type="button"
        class="launch-button"
        :disabled="loading"
        :aria-busy="loading"
        @click="launchBacktest"
      >
        {{ loading ? 'Backtest en cours…' : 'Lancer le backtest' }}
      </button>
    </div>

    <ErrorMessage v-if="error" :error="error" @retry="launchBacktest" />

    <p v-else-if="loading" class="loading-message" role="status" aria-live="polite">
      Le backtest est en cours de calcul…
    </p>

    <BacktestResults v-else-if="result" :result="result" />
  </section>
</template>

<style scoped>
.subtitle {
  margin: 8px 0 32px;
  color: var(--fs-texte-secondaire);
  font-size: 14px;
}

.backtest-panel {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  padding: 24px;
  border: 1px solid var(--fs-bordure-defaut);
  border-radius: 12px;
  background-color: var(--fs-fond-surface);
}

.panel-copy h2 {
  margin-bottom: 8px;
}

.panel-copy p {
  margin: 0;
  color: var(--fs-texte-secondaire);
}

.launch-button {
  flex-shrink: 0;
}

.loading-message {
  margin: 20px 0 0;
  color: var(--fs-texte-secondaire);
}

@media (max-width: 640px) {
  .backtest-panel {
    align-items: stretch;
    flex-direction: column;
  }
}
</style>
