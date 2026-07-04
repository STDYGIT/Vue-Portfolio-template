<script setup>
import { ref } from "vue";

const form = ref({
  name: "",
  email: "",
  message: "",
});

const status = ref("Submit");
const isSubmitting = ref(false);

const handleSubmit = async () => {
  isSubmitting.value = true;
  status.value = "Sending...";

  try {
    const res = await fetch("/api/contact", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(form.value),
    });

    if (res.ok) {
      status.value = "Success";
      form.value = { name: "", email: "", message: "" };
    } else {
      status.value = "Error";
    }
  } catch (err) {
    status.value = "Error";
  } finally {
    isSubmitting.value = false;
    setTimeout(() => {
      if (status.value !== "Submit") status.value = "Submit";
    }, 3000);
  }
};
</script>

<template>
  <section id="contact" class="font-mono bg-theme">
    <div class="container">
      <div class="text-center mb-10">
        <h2
          class="text-[11px] uppercase tracking-[0.12em] text-muted font-medium mb-3"
        >
          Connection
        </h2>
        <h3 class="text-[1.1rem] font-medium text-theme">
          Let's build something.
        </h3>
      </div>

      <form @submit.prevent="handleSubmit" class="space-y-4 max-w-xl mx-auto">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div class="space-y-1.5">
            <label
              class="text-[11px] uppercase tracking-[0.08em] text-muted ml-1"
              >Name</label
            >
            <input
              v-model="form.name"
              type="text"
              required
              class="w-full bg-theme/5 border border-theme rounded-[4px] px-3 py-2.5 text-[13px] text-theme focus:outline-none focus:border-primary transition-all"
            />
          </div>
          <div class="space-y-1.5">
            <label
              class="text-[11px] uppercase tracking-[0.08em] text-muted ml-1"
              >Email</label
            >
            <input
              v-model="form.email"
              type="email"
              required
              class="w-full bg-theme/5 border border-theme rounded-[4px] px-3 py-2.5 text-[13px] text-theme focus:outline-none focus:border-primary transition-all"
            />
          </div>
        </div>

        <div class="space-y-1.5">
          <label class="text-[11px] uppercase tracking-[0.08em] text-muted ml-1"
            >Message</label
          >
          <textarea
            v-model="form.message"
            rows="5"
            required
            class="w-full bg-theme/5 border border-theme rounded-[4px] px-3 py-2.5 text-[13px] text-theme focus:outline-none focus:border-primary transition-all resize-none"
          ></textarea>
        </div>

        <button
          type="submit"
          :disabled="isSubmitting"
          class="w-full bg-primary text-theme-inverted font-bold py-3 rounded-[4px] mt-2 hover:opacity-90 transition-all active:scale-[0.98] disabled:opacity-50 text-[13px]"
        >
          {{ status }}
        </button>
      </form>

      <div
        class="pt-10 flex flex-col md:flex-row justify-between items-center gap-8"
      >
        <span class="text-muted text-[11px] uppercase tracking-wider"
          >© 2026 Portfolio</span
        >

        <!-- Font Awesome Socials -->
        <div class="flex gap-8 items-center text-muted">
          <a
            href="https://github.com/stdygit"
            target="_blank"
            class="hover:text-primary hover:scale-125 transition-all duration-300"
            title="GitHub"
          >
            <i class="fa-brands fa-github text-[20px]"></i>
          </a>
          <a
            href="https://linkedin.com/in/jatingera"
            target="_blank"
            class="hover:text-primary hover:scale-125 transition-all duration-300"
            title="LinkedIn"
          >
            <i class="fa-brands fa-linkedin text-[20px]"></i>
          </a>
          <a
            href="https://codolio.com/profile/g_2005"
            target="_blank"
            class="hover:text-primary hover:scale-125 transition-all duration-300"
            title="Codolio"
          >
            <i class="fa-solid fa-code text-[20px]"></i>
          </a>
          <a
            href="mailto:jatingerag5@gmail.com"
            class="hover:text-primary hover:scale-125 transition-all duration-300"
            title="Email"
          >
            <i class="fa-solid fa-envelope text-[20px]"></i>
          </a>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.text-theme-inverted {
  color: var(--bg);
}
[data-theme="light"] .text-theme-inverted {
  color: #ffffff;
}
</style>
