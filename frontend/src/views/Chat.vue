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

      <p class="eyebrow">Chat-Interface</p>
      <h1>Chat Agent</h1>
      <p>Chat Interface für das Streaming-FastAPI-Backend.</p>
    </section>

 
    <ChatInterface
      api-endpoint="/chat/stream"
      title="General Chat"
      initial-message="Wie kann ich dir helfen?"
    />
   
  </main>
</template>
