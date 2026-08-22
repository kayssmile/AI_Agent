<script setup>
import { nextTick, ref } from "vue";
import { RouterLink } from "vue-router";
import ChatInterface from "./components/ChatInterface.vue";

</script>

<template>
  <main class="page">
    <section class="intro">
      <RouterLink to="/" class="back-link">
        ← Zurück zur Übersicht
      </RouterLink>

      <p class="eyebrow">Hello World</p>
      
    </section>

    <ChatInterface />

   
  </main>
</template>
