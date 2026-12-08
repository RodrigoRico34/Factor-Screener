<!--
  Author:      Samuel Theytaz
  Created:     17.11.2026
  Modified:    08.12.2026 (Timmy Marendaz, US-213)
  Description: Page to launch the momentum strategy backtest
               The global loading spinner is displayed while the API request is pending
-->

<script setup>
import { ref } from 'vue'
import { runBacktest } from '@/services/api'
import ErrorMessage from '@/components/ErrorMessage.vue'

const loading = ref(false)
const error = ref(null)
const completed = ref(false)

async function launchBacktest() {
  // Prevent duplicate requests, even if the handler is triggered programmatically
  if (loading.value) return

  loading.value = true
  error.value = null
  completed.value = false

  try {
    await runBacktest()
    completed.value = true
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

    <p v-if="loading" class="loading-message" role="status" aria-live="polite">
      Le backtest est en cours de calcul…
    </p>

    <p v-else-if="completed" class="success-message" role="status" aria-live="polite">
      Le backtest a été exécuté avec succès.
    </p>

    <ErrorMessage v-if="error" :error="error" @retry="launchBacktest" />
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

.loading-message,
.success-message {
  margin: 20px 0 0;
}

.loading-message {
  color: var(--fs-texte-secondaire);
}

.success-message {
  color: var(--fs-signal-positif);
}

@media (max-width: 640px) {
  .backtest-panel {
    align-items: stretch;
    flex-direction: column;
  }
}
</style>
