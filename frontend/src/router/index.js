import { createRouter, createWebHistory } from "vue-router";

import HomeView from "../views/HomeView.vue";
import ChatInterfaceView from "../views/ChatInterface.vue";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: "/",
      name: "home",
      component: HomeView,
    },
    {
      path: "/chat-interface",
      name: "chat-interface",
      component: ChatInterfaceView,
    },
  ],
});

export default router;
