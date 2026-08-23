<script setup>
import { nextTick, ref } from "vue";
import { RouterLink } from "vue-router";

const props = defineProps({
  apiEndpoint: {
    type: String,
    required: true,
  },
  title: {
    type: String,
    default: "Agent",
  },
  initialMessage: {
    type: String,
    default: "",
  },
});


const apiBaseUrl = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8010";
const apiKey = import.meta.env.VITE_API_KEY ?? "change-me";

const input = ref("");
const isRunning = ref(false);
const status = ref("Ready");
const statusState = ref("idle");
const messagesElement = ref(null);
const messages = ref(
  props.initialMessage
    ? [
        {
          role: "assistant",
          content: props.initialMessage,
        },
      ]
    : [],
);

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
  const requestUrl = `${apiBaseUrl}${props.apiEndpoint}`;

  try {
    const response = await fetch(requestUrl, {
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
    assistantMessage.content = error.message || "The request failed.";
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

      if (payload.type === "error") {
        throw new Error(payload.data);
      }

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
    <section class="widget">
      <header class="widget-header">
        <div>
          <strong>{{ props.title ?? "Agent" }}</strong>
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
          @keydown.enter.exact.prevent="sendMessage"
        />
        <button type="submit" :disabled="isRunning">Send</button>
      </form>
    </section>

</template>
