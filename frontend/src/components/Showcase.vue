<script setup>
import { onMounted } from 'vue'
import { gsap } from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'

gsap.registerPlugin(ScrollTrigger)

onMounted(() => {
  gsap.from(".showcase-content", {
    scrollTrigger: {
      trigger: "#showcase",
      start: "top 85%",
    },
    x: -20,
    opacity: 0,
    duration: 0.8,
    ease: "power3.out"
  })

  gsap.from(".code-block", {
    scrollTrigger: {
      trigger: "#showcase",
      start: "top 85%",
    },
    scale: 0.98,
    opacity: 0,
    duration: 0.8,
    ease: "power3.out"
  })
})
</script>

<template>
  <section id="showcase" class="font-mono section-compact bg-theme">
    <div class="container">
      <div class="grid grid-cols-1 md:grid-cols-2 gap-12 items-center">
        <div class="showcase-content space-y-5 md:pt-4">
          <h2 class="text-[11px] uppercase tracking-[0.12em] text-muted font-medium underline decoration-primary/40 underline-offset-8">Infrastructure</h2>
          <h3 class="text-[1.1rem] font-medium text-theme">Deployment Workflows.</h3>
          <p class="text-[12px] text-theme-dim leading-[1.6] max-w-sm">
            Designing robust CI/CD pipelines using GitHub Actions and Docker. Focus on automated testing, container orchestration, and seamless production deployments.
          </p>
          
          <div class="flex flex-col gap-2.5 pt-2">
            <div class="flex items-center gap-2.5">
              <div class="w-[7px] h-[7px] rounded-full bg-success"></div>
              <span class="text-[11px] uppercase tracking-[0.06em] text-theme">Build passing</span>
            </div>
            <div class="flex items-center gap-2.5">
              <div class="w-[7px] h-[7px] rounded-full bg-primary"></div>
              <span class="text-[11px] uppercase tracking-[0.06em] text-theme">Deploying to prod</span>
            </div>
            <div class="flex items-center gap-2.5">
              <div class="w-[7px] h-[7px] rounded-full bg-muted"></div>
              <span class="text-[11px] uppercase tracking-[0.06em] text-muted">Pending review</span>
            </div>
          </div>
        </div>

        <div class="code-block relative w-full max-w-[480px] mx-auto md:mx-0">
          <div class="bg-theme-card border border-theme rounded-[6px] p-6 min-h-[320px] relative overflow-hidden flex flex-col">
            <div class="flex gap-1.5 mb-5">
              <div class="w-[10px] h-[10px] rounded-full bg-muted"></div>
              <div class="w-[10px] h-[10px] rounded-full bg-muted"></div>
              <div class="w-[10px] h-[10px] rounded-full bg-muted"></div>
            </div>
            <pre class="text-[13px] leading-relaxed overflow-x-auto flex-1">
<span class="text-primary">name:</span> <span class="text-success">CI/CD Pipeline</span>
<span class="text-primary">on:</span>
  <span class="text-primary">push:</span>
    <span class="text-primary">branches:</span> [<span class="text-success">main</span>]

<span class="text-muted"># Automated deployment job</span>
<span class="text-primary">jobs:</span>
  <span class="text-primary">deploy:</span>
    <span class="text-primary">runs-on:</span> <span class="text-success">ubuntu-latest</span>
    <span class="text-primary">steps:</span>
      - <span class="text-primary">uses:</span> <span class="text-success">actions/checkout@v4</span>
      - <span class="text-primary">name:</span> <span class="text-success">Build Docker</span>
        <span class="text-primary">run:</span> <span class="text-success">docker build .</span>
            </pre>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.code-block {
  will-change: transform, opacity;
}
</style>
