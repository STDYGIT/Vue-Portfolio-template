<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { auth, theme } from './store'
import Hero from './components/Hero.vue'
import About from './components/About.vue'
import Projects from './components/Projects.vue'
import Skills from './components/Skills.vue'
import Experience from './components/Experience.vue'
import Education from './components/Education.vue'
import Showcase from './components/Showcase.vue'
import CodingProfiles from './components/CodingProfiles.vue'
import Contact from './components/Contact.vue'
import LoginModal from './components/LoginModal.vue'

const showLogin = ref(false)
const checkAdminPath = () => {
  const path = window.location.pathname
  return window.location.hash === '#admin' || path.endsWith('/admin') || path.endsWith('/admin/')
}
const isAdminPath = ref(checkAdminPath())

const cursorDot = ref(null)
const cursorRing = ref(null)

let mouseX = 0
let mouseY = 0
let ringX = 0
let ringY = 0
let rafId = null

const onMouseMove = (e) => {
  mouseX = e.clientX
  mouseY = e.clientY
  if (cursorDot.value) {
    cursorDot.value.style.left = mouseX + 'px'
    cursorDot.value.style.top = mouseY + 'px'
  }
}

const animateRing = () => {
  ringX += (mouseX - ringX) * 0.15
  ringY += (mouseY - ringY) * 0.15
  if (cursorRing.value) {
    cursorRing.value.style.left = ringX + 'px'
    cursorRing.value.style.top = ringY + 'px'
  }
  rafId = requestAnimationFrame(animateRing)
}

const onMouseEnterInteractive = () => {
  cursorRing.value?.classList.add('cursor-hover')
  cursorDot.value?.classList.add('cursor-hover')
}
const onMouseLeaveInteractive = () => {
  cursorRing.value?.classList.remove('cursor-hover')
  cursorDot.value?.classList.remove('cursor-hover')
}

const setupInteractiveListeners = () => {
  const interactives = document.querySelectorAll('button, a, input, textarea, [role="button"]')
  interactives.forEach(el => {
    el.addEventListener('mouseenter', onMouseEnterInteractive)
    el.addEventListener('mouseleave', onMouseLeaveInteractive)
  })
}

onMounted(() => {
  theme.init()
  const handleUrlChange = () => {
    isAdminPath.value = checkAdminPath()
  }
  window.addEventListener('hashchange', handleUrlChange)
  window.addEventListener('popstate', handleUrlChange)

  // Custom cursor — only on pointer devices
  const hasPointer = window.matchMedia('(pointer: fine)').matches
  if (hasPointer) {
    document.addEventListener('mousemove', onMouseMove)
    rafId = requestAnimationFrame(animateRing)
    // Re-scan for interactive elements periodically (handles dynamic content)
    setupInteractiveListeners()
    const observer = new MutationObserver(() => setupInteractiveListeners())
    observer.observe(document.body, { childList: true, subtree: true })
  }
})

onUnmounted(() => {
  document.removeEventListener('mousemove', onMouseMove)
  if (rafId) cancelAnimationFrame(rafId)
})
</script>

<template>
  <main class="min-h-screen relative font-mono selection:bg-primary/30" style="isolation: isolate;">
    <!-- Navbar -->
    <nav class="fixed top-0 left-0 right-0 z-50 h-16 pointer-events-none">
      <div class="container h-full flex items-center justify-between">
        <!-- Theme Switcher -->
        <div class="pointer-events-auto flex items-center bg-white/[0.03] border border-white/[0.07] rounded-[6px] backdrop-blur-md px-1 py-1 gap-1">
          <button 
            v-for="t in ['dark', 'monokai', 'slate']" 
            :key="t"
            @click="theme.set(t)"
            class="p-2 cursor-pointer rounded-[4px] group"
            :title="t"
          >
            <span 
              :class="[
                'block w-5 h-5 rounded-[3px] border transition-all duration-300',
                theme.current === t ? 'border-primary scale-110 shadow-sm' : 'border-white/[0.15] hover:border-white/[0.4]'
              ]"
              :style="{ 
                backgroundColor: t === 'dark' ? '#0a0a0a' : t === 'monokai' ? '#1a1a1a' : '#0f172a',
                borderColor: theme.current === t ? 'var(--accent)' : ''
              }"
            ></span>
          </button>
        </div>

        <!-- Admin Controls -->
        <div class="pointer-events-auto flex items-center gap-2">
          <button 
            v-if="!auth.isLoggedIn && isAdminPath"
            @click="showLogin = true"
            class="text-[11px] uppercase tracking-[0.08em] text-muted hover:text-primary transition-colors bg-white/[0.02] hover:bg-white/[0.05] border border-white/[0.1] hover:border-primary/50 rounded-[6px] px-5 py-2.5 flex items-center justify-center font-semibold cursor-pointer"
          >
            Admin
          </button>
          <div v-else-if="auth.isLoggedIn && isAdminPath" class="flex gap-2">
            <span class="text-[11px] uppercase tracking-[0.08em] text-muted px-3 py-1 border border-white/[0.1] rounded-[4px]">
              {{ auth.user }}
            </span>
            <button 
              @click="auth.logout()"
              class="text-[11px] uppercase tracking-[0.08em] text-red-500/60 hover:text-red-500 border border-red-500/10 px-3 py-1 rounded-[4px] transition-all bg-red-500/5 cursor-pointer"
            >
              Logout
            </button>
          </div>
        </div>
      </div>
    </nav>

    <Hero />
    <About />
    <Experience />
    <Skills />
    <CodingProfiles />
    <Projects />
    <Education />
    <Showcase />
    <Contact />

    <LoginModal v-if="showLogin" @close="showLogin = false" />

    <!-- Custom Cursor (inside main for same stacking context) -->
    <div ref="cursorDot" class="custom-cursor-dot"></div>
    <div ref="cursorRing" class="custom-cursor-ring"></div>
  </main>
</template>

<style>
/* Global section overrides to ensure grid texture visibility */
section {
  background-color: transparent !important;
}

:root {
  --primary: var(--accent);
}

/* Global cursor fix for all interactive elements */
button,
a[href],
[role="button"],
input[type="submit"],
input[type="button"],
summary {
  cursor: pointer;
}

/* ═══ Custom Cursor ═══ */
@media (pointer: fine) {
  * {
    cursor: none !important;
  }
}

.custom-cursor-dot {
  position: fixed;
  top: 0;
  left: 0;
  width: 12px;
  height: 12px;
  background: white;
  border-radius: 50%;
  pointer-events: none;
  z-index: 9999;
  transform: translate(-50%, -50%);
  mix-blend-mode: difference;
  transition: width 0.2s ease, height 0.2s ease, background 0.2s ease;
}

.custom-cursor-dot.cursor-hover {
  width: 8px;
  height: 8px;
  background: var(--accent);
}

.custom-cursor-ring {
  position: fixed;
  top: 0;
  left: 0;
  width: 30px;
  height: 30px;
  border: 1.5px solid rgba(255, 255, 255, 0.4);
  border-radius: 50%;
  pointer-events: none;
  z-index: 9998;
  transform: translate(-50%, -50%);
  mix-blend-mode: difference;
  transition: width 0.25s ease, height 0.25s ease, border-color 0.25s ease;
}

.custom-cursor-ring.cursor-hover {
  width: 44px;
  height: 44px;
  border-color: var(--accent);
}

/* Hide custom cursor on touch devices */
@media (pointer: coarse) {
  .custom-cursor-dot,
  .custom-cursor-ring {
    display: none !important;
  }
}
</style>
