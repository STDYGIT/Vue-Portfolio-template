<script setup>
import { onMounted } from 'vue'
import { gsap } from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'

gsap.registerPlugin(ScrollTrigger)

onMounted(() => {
  gsap.from(".about-content", {
    opacity: 0,
    y: 20,
    duration: 1,
    ease: "power2.out",
    scrollTrigger: {
      trigger: "#about",
      start: "top 80%",
    }
  })
})
</script>

<template>
  <section id="about" class="font-mono section-compact relative overflow-hidden bg-theme py-8">
    <div class="container relative z-10">
      <div class="flex items-center gap-3 mb-6">
        <h2 class="text-[10px] uppercase tracking-[0.15em] text-muted font-bold opacity-50">About Me</h2>
        <div class="h-[1px] bg-theme/5 flex-1"></div>
      </div>
      
      <div class="max-w-4xl about-content">
        <p class="text-[14px] md:text-[17px] text-theme leading-relaxed font-normal tracking-tight">
          <span class="text-primary font-bold">Dual Degree student</span> specializing in <span class="text-primary">Software Development</span> and <span class="text-primary">Data Science</span>. 
          Successfully completed one core program while advancing in the second, with hands-on experience building production systems at <span class="text-theme border-b border-primary/20">IIT Delhi (FSM)</span>.
        </p>
      </div>
    </div>
    
    <!-- Subtle Background Decoration -->
    <div class="absolute top-1/2 right-0 -translate-y-1/2 w-[300px] h-[300px] bg-primary/5 rounded-full blur-[120px] -z-10 pointer-events-none"></div>
  </section>
</template>

<style scoped>
.about-content {
  will-change: transform, opacity;
}
</style>
