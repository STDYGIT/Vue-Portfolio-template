<script setup>
import { onMounted, ref, computed } from 'vue'
import { gsap } from 'gsap'
import { auth } from '../store'

const name = "Jatin Gera".split('')
const tagline = "Full Stack Developer & DevOps Enthusiast"
const displayedTagline = ref('')
const showCursor = ref(false)
const stats = ["Vue.js · Flask", "Open to work", "Remote / Onsite"]

const resumes = ref([])
const activeResume = computed(() => resumes.value.find(r => r.is_active))
const showAdminModal = ref(false)
const newResumeName = ref('')
const newResumeUrl = ref('')

const fetchResumes = async () => {
  try {
    const res = await fetch('/api/resumes')
    if (res.ok) resumes.value = await res.json()
  } catch (e) {
    console.error(e)
  }
}

const credentials = ref([])
const fetchCredentials = async () => {
  try {
    const res = await fetch('/api/webauthn/credentials')
    if (res.ok) credentials.value = await res.json()
  } catch (e) {
    console.error(e)
  }
}

const deleteCredential = async (id) => {
  if (!confirm("Remove this passkey? You won't be able to login with this device anymore.")) return
  try {
    const res = await fetch(`/api/webauthn/credentials/${id}`, { method: 'DELETE' })
    if (res.ok) fetchCredentials()
  } catch (e) {
    console.error(e)
  }
}

const handleAddResume = async () => {
  if (!newResumeName.value || !newResumeUrl.value) return
  try {
    const res = await fetch('/api/resumes', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name: newResumeName.value, url: newResumeUrl.value })
    })
    if (res.ok) {
      newResumeName.value = ''
      newResumeUrl.value = ''
      fetchResumes()
    }
  } catch (e) {
    console.error(e)
  }
}

const handleActivate = async (id) => {
  try {
    const res = await fetch(`/api/resumes/${id}/activate`, { method: 'PUT' })
    if (res.ok) fetchResumes()
  } catch (e) {
    console.error(e)
  }
}

const handleDelete = async (id) => {
  if (!confirm("Delete this resume?")) return
  try {
    const res = await fetch(`/api/resumes/${id}`, { method: 'DELETE' })
    if (res.ok) fetchResumes()
  } catch (e) {
    console.error(e)
  }
}

const registerPasskey = async () => {
  try {
    const optionsRes = await fetch('/api/webauthn/register/options', { method: 'POST' })
    const options = await optionsRes.json()
    
    // Base64URL to ArrayBuffer
    const buffer = (s) => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0))
    
    options.challenge = buffer(options.challenge)
    options.user.id = buffer(options.user.id)
    if (options.excludeCredentials) {
      options.excludeCredentials.forEach(c => c.id = buffer(c.id))
    }

    const credential = await navigator.credentials.create({ publicKey: options })
    
    // ArrayBuffer to Base64URL
    const b64 = (ab) => btoa(String.fromCharCode(...new Uint8Array(ab))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=/g, '')

    const credentialJson = {
      id: credential.id,
      rawId: b64(credential.rawId),
      type: credential.type,
      response: {
        attestationObject: b64(credential.response.attestationObject),
        clientDataJSON: b64(credential.response.clientDataJSON),
        transports: credential.response.getTransports ? credential.response.getTransports() : []
      }
    }

    const verifyRes = await fetch('/api/webauthn/register/verify', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(credentialJson)
    })
    
    if (verifyRes.ok) {
      alert("Fingerprint/Passkey registered successfully!")
      fetchCredentials()
    } else {
      const err = await verifyRes.json()
      alert("Registration failed: " + err.error)
    }
  } catch (err) {
    console.error(err)
    alert("Error: " + err.message)
  }
}

const scrollToProjects = () => {
  document.getElementById('projects')?.scrollIntoView({ behavior: 'smooth' })
}

onMounted(() => {
  fetchResumes()
  fetchCredentials()

  // Name animation
  gsap.from(".name-letter", {
    y: -80,
    opacity: 0,
    duration: 1.2,
    stagger: 0.04,
    ease: "elastic.out(1, 0.5)",
  })

  // Tagline animation
  setTimeout(() => {
    let charIndex = 0
    const typeInterval = setInterval(() => {
      if (charIndex < tagline.length) {
        displayedTagline.value += tagline[charIndex]
        charIndex++
      } else {
        clearInterval(typeInterval)
        setTimeout(() => {
          showCursor.value = true
        }, 1000)
      }
    }, 40)
  }, 600)

  // Stat chips animation
  gsap.from(".stat-chip", {
    opacity: 0,
    y: 10,
    duration: 0.6,
    stagger: 0.1,
    delay: 0.8,
    ease: "power2.out"
  })

  // Resume btn animation
  gsap.from(".resume-wrapper", {
    opacity: 0,
    y: 10,
    duration: 0.8,
    delay: 1.2,
    ease: "power2.out"
  })

  // Chevron animation
  gsap.to(".chevron-down", {
    y: 6,
    duration: 1,
    repeat: -1,
    yoyo: true,
    ease: "sine.inOut"
  })
})

const onNameHover = () => {
  gsap.to(".name-letter", {
    y: -4,
    stagger: 0.03,
    duration: 0.15,
    ease: "power2.out",
    overwrite: true
  })
}

const onNameLeave = () => {
  gsap.to(".name-letter", {
    y: 0,
    stagger: 0.03,
    duration: 0.2,
    ease: "power2.in",
    overwrite: true
  })
}
</script>

<template>
  <section class="min-h-screen flex flex-col justify-center bg-theme overflow-hidden relative font-mono">
    <!-- Radial Glow -->
    <div class="absolute inset-0 pointer-events-none overflow-hidden">
      <div 
        class="absolute top-[40%] left-1/2 -translate-x-1/2 -translate-y-1/2 w-[700px] h-[350px] opacity-20"
        style="background: radial-gradient(ellipse at center, var(--accent), transparent 70%);"
      ></div>
    </div>

    <div class="container text-center z-10 animate-in fade-in duration-1000">
      <h1 
        class="text-[clamp(3rem,8vw,7rem)] font-bold tracking-[-0.02em] text-theme mb-8 flex flex-wrap justify-center cursor-default"
        @mouseenter="onNameHover"
        @mouseleave="onNameLeave"
      >
        <span 
          v-for="(char, index) in name" 
          :key="index"
          class="name-letter inline-block whitespace-pre"
        >
          {{ char }}
        </span>
      </h1>
      
      <p class="text-[1rem] text-theme-dim mb-12 h-6 tracking-tight">
        {{ displayedTagline }}<span v-if="showCursor" class="text-primary font-bold ml-1 animate-[cursor-blink_1s_steps(2)_infinite]">|</span>
      </p>

      <div class="flex flex-wrap justify-center gap-3">
        <span 
          v-for="chip in stats" 
          :key="chip" 
          :class="[
            'stat-chip bg-theme-card border border-theme rounded-[4px] px-3 py-1 text-[12px] font-medium transition-colors',
            chip === 'Open to work' ? 'border-l-2 border-l-[#1D9E75] text-theme-dim' : 'text-muted'
          ]"
        >
          {{ chip }}
        </span>
      </div>

      <div class="resume-wrapper mt-10 flex items-center justify-center gap-3">
        <a 
          v-if="activeResume"
          :href="activeResume.url" 
          target="_blank" 
          class="group relative overflow-hidden inline-flex items-center justify-center bg-primary/10 border border-primary/20 text-primary px-5 py-2.5 rounded-[4px] hover:bg-white/5 hover:backdrop-blur-md hover:text-primary hover:border-primary/40 transition-all duration-300 font-bold text-[12px] tracking-widest uppercase w-[140px] h-[42px]"
        >
          <div class="absolute inset-0 -translate-x-full bg-gradient-to-r from-transparent via-white/10 to-transparent group-hover:animate-shimmer z-0"></div>
          
          <div class="absolute flex items-center gap-2 transition-all duration-300 group-hover:-translate-y-8 group-hover:opacity-0 z-10">
            <i class="fa-solid fa-file-pdf"></i>
            <span>&lt;Resume /&gt;</span>
          </div>
          
          <div class="absolute flex items-center justify-center transition-all duration-300 translate-y-8 opacity-0 group-hover:translate-y-0 group-hover:opacity-100 z-10 tracking-[0.15em]">
            <span>DOWNLOAD</span>
          </div>
        </a>
        
        <button 
          v-if="auth.isLoggedIn"
          @click="showAdminModal = true"
          class="w-[42px] h-[42px] rounded-[4px] bg-theme-card border border-theme flex items-center justify-center text-muted hover:text-primary transition-colors"
        >
          <i class="fa-solid fa-gear"></i>
        </button>
      </div>
    </div>

    <div class="absolute bottom-10 left-1/2 -translate-x-1/2 text-primary opacity-40 hover:opacity-100 transition-opacity">
      <svg @click="scrollToProjects" class="chevron-down w-6 h-6 cursor-pointer" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
      </svg>
    </div>

    <!-- Admin Resume Modal -->
    <div v-if="showAdminModal" class="fixed inset-0 z-[100] flex items-center justify-center p-4">
      <div class="absolute inset-0 bg-black/90 backdrop-blur-lg" @click="showAdminModal = false"></div>
      
      <div class="relative bg-[#0a0a0a] border border-white/10 rounded-[12px] p-8 w-full max-w-2xl shadow-[0_0_50px_rgba(0,0,0,0.5)] flex flex-col gap-8 max-h-[85vh] overflow-y-auto text-left scrollbar-hide">
        <div class="flex justify-between items-center border-b border-white/5 pb-6">
          <h3 class="text-[14px] font-bold text-white tracking-[0.2em] uppercase">Control Center</h3>
          <button @click="showAdminModal = false" class="text-zinc-500 hover:text-white transition-colors"><i class="fa-solid fa-xmark text-xl"></i></button>
        </div>
        
        <!-- Security Section -->
        <div class="bg-primary/5 border border-primary/20 rounded-[8px] p-4 flex flex-col gap-3">
          <div class="flex items-center gap-3">
            <div class="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center text-primary">
              <i class="fa-solid fa-fingerprint"></i>
            </div>
            <div>
              <h4 class="text-[12px] font-bold text-theme">Security & Passkeys</h4>
              <p class="text-[10px] text-muted">Register your device's fingerprint or face scan for one-tap login.</p>
            </div>
          </div>
          <button 
            @click="registerPasskey"
            class="bg-primary/10 border border-primary/20 text-primary px-4 py-2 rounded-[4px] text-[11px] font-bold uppercase tracking-widest hover:bg-primary hover:text-black transition-all"
          >
            Register Current Device
          </button>
          
          <!-- Registered Devices List -->
          <div v-if="credentials.length > 0" class="mt-2 space-y-2">
            <p class="text-[9px] text-zinc-500 uppercase tracking-widest ml-1">Registered Devices</p>
            <div v-for="cred in credentials" :key="cred.id" class="flex items-center justify-between bg-white/[0.03] border border-white/5 rounded-[6px] px-3 py-2">
              <div class="flex items-center gap-3">
                <i class="fa-solid fa-mobile-screen text-[10px] text-primary/60"></i>
                <div>
                  <p class="text-[11px] text-zinc-300 font-medium">{{ cred.name }}</p>
                  <p class="text-[9px] text-zinc-500">Sign Count: {{ cred.sign_count }}</p>
                </div>
              </div>
              <button @click="deleteCredential(cred.id)" class="text-zinc-600 hover:text-red-400 transition-colors">
                <i class="fa-solid fa-trash-can text-[10px]"></i>
              </button>
            </div>
          </div>
        </div>

        <div class="h-[1px] bg-white/5"></div>
        
        <!-- Add New -->
        <div class="flex flex-col md:flex-row gap-4 items-end">
          <div class="flex-1 space-y-2 w-full">
            <label class="text-[10px] text-zinc-500 uppercase tracking-widest ml-1">Label (e.g. Frontend 2026)</label>
            <input v-model="newResumeName" class="w-full bg-white/[0.03] border border-white/10 rounded-[6px] px-4 py-2.5 text-[12px] text-white outline-none focus:border-primary/50 transition-all" />
          </div>
          <div class="flex-[2] space-y-2 w-full">
            <label class="text-[10px] text-zinc-500 uppercase tracking-widest ml-1">Drive/PDF URL</label>
            <input v-model="newResumeUrl" class="w-full bg-white/[0.03] border border-white/10 rounded-[6px] px-4 py-2.5 text-[12px] text-white outline-none focus:border-primary/50 transition-all" />
          </div>
          <button @click="handleAddResume" class="bg-primary text-black px-6 py-2.5 rounded-[6px] text-[11px] font-bold uppercase tracking-widest h-[42px] hover:brightness-110 transition-all">Add</button>
        </div>
        
        <!-- List -->
        <div class="flex flex-col gap-2">
          <div v-for="r in resumes" :key="r.id" class="flex items-center justify-between bg-theme/5 border border-theme/10 rounded p-3">
            <div class="flex flex-col gap-1 w-2/3">
              <span class="text-[13px] text-theme font-bold flex items-center gap-2">
                {{ r.name }}
                <span v-if="r.is_active" class="bg-primary/20 text-primary text-[9px] px-2 py-0.5 rounded uppercase tracking-widest">Active</span>
              </span>
              <a :href="r.url" target="_blank" class="text-[11px] text-muted hover:text-primary truncate max-w-full">{{ r.url }}</a>
            </div>
            
            <div class="flex items-center gap-2">
              <button 
                v-if="!r.is_active"
                @click="handleActivate(r.id)"
                class="text-[10px] uppercase font-bold text-muted hover:text-primary tracking-widest border border-theme/20 px-3 py-1.5 rounded"
              >Set Active</button>
              <button @click="handleDelete(r.id)" class="text-red-400 hover:text-red-300 p-2"><i class="fa-solid fa-trash"></i></button>
            </div>
          </div>
          <div v-if="resumes.length === 0" class="text-center text-muted text-[12px] py-8">No resumes added yet. Add a URL above.</div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
@keyframes shimmer {
  100% {
    transform: translateX(100%);
  }
}

.animate-shimmer {
  animation: shimmer 1.5s infinite;
}

@keyframes cursor-blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}

.name-letter {
  will-change: transform;
}
</style>
