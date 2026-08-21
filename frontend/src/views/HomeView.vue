<script setup>
import { RouterLink } from "vue-router";
</script>

<template>
  <main class="home-page">
    <section class="home-header">
      <p class="eyebrow">AI Engineering</p>
      <h1>Agent Management</h1>
      <p>Wähle eine Anwendung aus.</p>
    </section>

    <section class="application-grid">
      <RouterLink to="/chat-interface" class="application-card">
        <div class="application-card-icon" aria-hidden="true">💬</div>

        <div>
          <h2>Chat-Interface</h2>
          <p>Öffne das Interface für die Kommunikation mit dem Agenten.</p>
        </div>

        <span class="application-card-arrow" aria-hidden="true">→</span>
      </RouterLink>
    </section>
  </main>
</template>