<!--
  Author:      Samuel Theytaz
  Created:     17.11.2026
  Modified:    01.12.2026 (Timmy Marendaz, US-210, US-211, US-212)
  Description: Stock detail page, shows the ticker, the sector and the name of a stock
               The ticker comes from the URL (/detail/MSFT) and the data from GET /stocks/{ticker}
               An unknown ticker shows a clear error message
               A "Retour au ranking" button brings the user back to the ranking page
               The 4 momentum scores are shown under the name (MomentumScores)
-->

<script setup>
import { ref, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { getStock } from '@/services/api'
import MomentumScores from '@/components/MomentumScores.vue'

const route = useRoute()

const stock = ref(null)
const error = ref(null)

// Title and message shown to the user depending on the error
function errorMessage(e, ticker) {
  if (e.status === 404) {
    return {
      title: 'Action introuvable',
      text: `Aucune action trouvée pour le ticker « ${ticker} ».`,
    }
  }
  if (e.status === 0) {
    return {
      title: 'Serveur indisponible',
      text: 'Le serveur ne répond pas. Vérifie que le backend est lancé.',
    }
  }
  return {
    title: 'Erreur de chargement',
    text: `Impossible de charger l'action : ${e.message}`,
  }
}

// The loading spinner is shown by App.vue while the request is running
async function loadStock(ticker) {
  stock.value = null
  error.value = null

  if (!ticker) {
    return
  }

  try {
    stock.value = await getStock(ticker)
  } catch (e) {
    error.value = errorMessage(e, ticker)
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

  <div v-else-if="error" class="error-box" role="alert">
    <p class="error-title">{{ error.title }}</p>
    <p>{{ error.text }}</p>
  </div>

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

.error-box {
  max-width: 560px;
  padding: 16px 20px;
  border: 1px solid var(--fs-signal-negatif);
  border-radius: 12px;
  background-color: var(--fs-signal-negatif-attenue);
}

.error-box p {
  margin: 0;
}

.error-title {
  margin-bottom: 4px !important;
  font-weight: 600;
  color: var(--fs-signal-negatif);
}
</style>
