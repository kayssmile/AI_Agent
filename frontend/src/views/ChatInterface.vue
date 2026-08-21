<script setup>
import { nextTick, ref } from "vue";
import { RouterLink } from "vue-router";

const apiBaseUrl = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8010";
const apiKey = import.meta.env.VITE_API_KEY ?? "change-me";

const input = ref("");
const isRunning = ref(false);
const status = ref("Ready");
const statusState = ref("idle");
const messagesElement = ref(null);
const messages = ref([
  {
    role: "assistant",
    content: "Send a message to test the streaming backend.",
  },
]);

async function sendMessage() {
  const userMessage = input.value.trim();
  if (!userMessage || isRunning.value) return;

  input.value = "";
  isRunning.value = true;
  setStatus("running", "Agent is thinking");

  messages.value.push({ role: "user", content: userMessage });

  const payloadMessages = messages.value
    .filter((message) => message.content.trim())
    .map(({ role, content }) => ({ role, content }));

  messages.value.push({
    role: "assistant",
    content: "",
    status: "Thinking",
  });

  const assistantMessage = messages.value[messages.value.length - 1];

  await scrollToBottom();

  try {
    const response = await fetch(`${apiBaseUrl}/chat/stream`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-API-Key": apiKey,
      },
      body: JSON.stringify({ messages: payloadMessages }),
    });

    if (!response.ok || !response.body) {
      const errorText = await response.text();
      throw new Error(errorText || `Request failed with ${response.status}`);
    }

    await readStream(response.body, async (payload) => {
      if (payload.type === "status") {
        assistantMessage.status = payload.data;
      }

      if (payload.type === "token") {
        assistantMessage.content += payload.data;
      }

      await scrollToBottom();
    });

    setStatus("idle", "Ready");
  } catch (error) {
    assistantMessage.content =
      "The request failed. Check the backend logs and API key.";
    setStatus("error", error.message);
  } finally {
    isRunning.value = false;
    await scrollToBottom();
  }
}

async function readStream(body, onChunk) {
  const reader = body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) {
      break;
    }

    buffer += decoder.decode(value, { stream: true });
    const events = buffer.split("\n\n");
    buffer = events.pop() ?? "";

    for (const event of events) {
      const rawData = event
        .split("\n")
        .filter((line) => line.startsWith("data:"))
        .map((line) => line.slice(5).replace(/^ /, ""))
        .join("\n");

      if (!rawData) {
        continue;
      }

      const payload = JSON.parse(rawData);

      if (payload.type === "token" || payload.type === "status") {
        await onChunk(payload);
      }
    }
  }
}

function setStatus(state, label) {
  statusState.value = state;
  status.value = label;
}

async function scrollToBottom() {
  await nextTick();
  if (messagesElement.value) {
    messagesElement.value.scrollTop = messagesElement.value.scrollHeight;
  }
}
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

    <section class="widget">
      <header class="widget-header">
        <div>
          <strong>Support Agent</strong>
          <small :data-state="statusState">{{ status }}</small>
        </div>
        <button type="button" disabled>Upload</button>
      </header>

      <div ref="messagesElement" class="messages">
        <article
          v-for="(message, index) in messages"
          :key="index"
          class="message"
          :class="`message-${message.role}`"
        >
          <span>{{ message.role }}</span>
          <p
            v-if="message.role === 'assistant' && !message.content && isRunning"
            class="thinking"
          >
            <span class="spinner" aria-hidden="true"></span>
            <span>{{ message.status ?? "Thinking" }}</span>
          </p>
          <p v-else>{{ message.content }}</p>
        </article>
      </div>

      <form class="composer" @submit.prevent="sendMessage">
        <textarea
          v-model="input"
          rows="3"
          placeholder="Ask the agent..."
          :disabled="isRunning"
        />
        <button type="submit" :disabled="isRunning">Send</button>
      </form>
    </section>
  </main>
</template>
