<!--
  Author:      Samuel Theytaz
  Created:     01.12.2026
  Modified:    15.12.2026
  Description: Error message shown when a call to the backend fails, with a button to try again
               The text depends on the error: backend unreachable, 404 or 500
               A page can give its own text for the 404, for example for an unknown ticker
-->

<script setup>
import { computed } from 'vue'

const props = defineProps({
  // ApiError thrown by the api service
  error: {
    type: Object,
    required: true,
  },
  // Replaces the default text of the 404
  notFoundText: {
    type: String,
    default: "Le serveur n'a pas trouvé les données demandées (erreur 404).",
  },
})

defineEmits(['retry'])

const message = computed(() => {
  switch (props.error.status) {
    case 0:
      return {
        title: 'Le serveur ne répond pas',
        text: "Les données n'ont pas pu être chargées. Réessayez dans quelques instants.",
      }
    case 404:
      return {
        title: 'Données introuvables',
        text: props.notFoundText,
      }
    case 500:
      return {
        title: 'Erreur du serveur',
        text: 'Le serveur a rencontré un problème (erreur 500). Réessayez dans quelques instants.',
      }
    default:
      return {
        title: 'Une erreur est survenue',
        text: "Les données n'ont pas pu être chargées.",
      }
  }
})
</script>

<template>
  <div class="error-card" role="alert">
    <span class="icon" aria-hidden="true">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
        <circle cx="12" cy="12" r="10" />
        <line x1="12" y1="7" x2="12" y2="13" />
        <line x1="12" y1="17" x2="12" y2="17" />
      </svg>
    </span>

    <p class="title">{{ message.title }}</p>
    <p class="text">{{ message.text }}</p>

    <button @click="$emit('retry')">Réessayer</button>
  </div>
</template>

<style scoped>
.error-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 48px 24px;
  border: 1px solid var(--fs-bordure-defaut);
  border-radius: 12px;
  background-color: var(--fs-fond-surface);
  text-align: center;
}

.icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 48px;
  height: 48px;
  margin-bottom: 8px;
  border-radius: 50%;
  background-color: var(--fs-signal-negatif-attenue);
  color: var(--fs-signal-negatif);
}

.title {
  margin: 0;
  color: var(--fs-texte-principal);
  font-weight: 600;
}

.text {
  margin: 0;
  color: var(--fs-texte-secondaire);
  font-size: 14px;
}

button {
  margin-top: 16px;
}
</style>
