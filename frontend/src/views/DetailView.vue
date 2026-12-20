<!--
  Author:      Samuel Theytaz
  Created:     17.11.2026
  Modified:    15.12.2026
  Description: Stock detail page, shows the ticker, the sector and the name of a stock
               The ticker comes from the URL (/detail/MSFT) and the data from GET /stocks/{ticker}
               An unknown ticker shows a clear error message, with the same error card as the other pages
               A "Retour au ranking" button brings the user back to the ranking page
               The 4 momentum scores are shown under the name (MomentumScores)
-->

<script setup>
import { ref, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { getStock } from '@/services/api'
import MomentumScores from '@/components/MomentumScores.vue'
import ErrorMessage from '@/components/ErrorMessage.vue'

const route = useRoute()

const stock = ref(null)
const error = ref(null)

// The loading spinner is shown by App.vue while the request is running
// Also called by the retry button, the error message stays on screen until the new try is done
async function loadStock(ticker) {
  stock.value = null

  if (!ticker) {
    return
  }

  try {
    stock.value = await getStock(ticker)
    error.value = null
  } catch (e) {
    error.value = e
  }
}

// Load the stock when the page opens and each time the ticker in the URL changes
watch(() => route.params.ticker, loadStock, { immediate: true })
</script>

<template>
  <RouterLink to="/" class="back-button">
    <span aria-hidden="true">←</span>
    Retour au ranking
  </RouterLink>

  <p v-if="!route.params.ticker" class="hint">
    Choisis une action dans le ranking pour voir son détail.
  </p>

  <ErrorMessage
    v-else-if="error"
    :error="error"
    :not-found-text="`Aucune action trouvée pour le ticker « ${route.params.ticker} ».`"
    @retry="loadStock(route.params.ticker)"
  />

  <template v-else-if="stock">
    <div class="badges">
      <span class="ticker-badge">{{ stock.ticker }}</span>
      <span class="sector-badge">{{ stock.sector }}</span>
    </div>
    <h1>{{ stock.name }}</h1>

    <MomentumScores :stock="stock" />
  </template>
</template>

<style scoped>
.back-button {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 32px;
  padding: 8px 16px;
  border: 1px solid var(--fs-bordure-forte);
  border-radius: 8px;
  color: var(--fs-texte-secondaire);
  font-size: 14px;
  font-weight: 500;
}

.back-button:hover {
  border-color: var(--fs-bleu-accent);
  color: var(--fs-texte-principal);
  text-decoration: none;
}

.badges {
  display: flex;
  gap: 12px;
  margin-bottom: 12px;
}

.ticker-badge {
  padding: 2px 10px;
  border: 1px solid var(--fs-bordure-forte);
  border-radius: 6px;
  font-family: var(--fs-font-mono);
  font-size: 13px;
  color: var(--fs-texte-principal);
}

.sector-badge {
  padding: 2px 10px;
  border-radius: 6px;
  background-color: var(--fs-bleu-accent-attenue);
  font-size: 13px;
  color: var(--fs-bleu-clair);
}

.hint {
  margin: 0;
  color: var(--fs-texte-secondaire);
}
</style>
