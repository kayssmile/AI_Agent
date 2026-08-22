import { createRouter, createWebHistory } from "vue-router";

import HomeView from "../views/HomeView.vue";
import ChatView from "../views/Chat.vue";
import AutomatedOutreachView from "../views/AutomatedOutreach.vue";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: "/",
      name: "home",
      component: HomeView,
    },
    {
      path: "/chat",
      name: "chat",
      component: ChatView,
    },
    {
      path: "/automated-outreach",
      name: "automated-outreach",
      component: AutomatedOutreachView,
    }
  ],
});

export default router;
