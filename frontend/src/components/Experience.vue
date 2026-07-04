<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { gsap } from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { auth } from '../store'

gsap.registerPlugin(ScrollTrigger)

const experiences = ref([])
const isEditing = ref(false)
const editingExpId = ref(null)
const editExpData = ref({})
const newExp = ref({ company: '', role: '', duration: '', description: '', logo: '', skills: '' })

const fetchExperience = async () => {
  try {
    const res = await fetch('/api/experience')
    experiences.value = await res.json()
  } catch (err) {
    console.error('Failed to fetch experience:', err)
  }
}

const handleAddExp = async () => {
  if (!newExp.value.company || !newExp.value.role) return
  try {
    const res = await fetch('/api/experience', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(newExp.value)
    })
    if (res.ok) {
      const added = await res.json()
      experiences.value.push(added)
      newExp.value = { company: '', role: '', duration: '', description: '', logo: '' }
    }
  } catch (err) {
    console.error('Failed to add experience:', err)
  }
}

const handleDeleteExp = async (id) => {
  if (!confirm('Delete experience?')) return
  try {
    const res = await fetch(`/api/experience/${id}`, { method: 'DELETE' })
    if (res.ok) {
      experiences.value = experiences.value.filter(e => e.id !== id)
    }
  } catch (err) {
    console.error('Failed to delete experience:', err)
  }
}

const startEditExp = (exp) => {
  editingExpId.value = exp.id
  editExpData.value = { ...exp, skills: exp.skills.join(', ') }
}

const cancelEditExp = () => {
  editingExpId.value = null
  editExpData.value = {}
}

const handleUpdateExp = async () => {
  try {
    const res = await fetch(`/api/experience/${editingExpId.value}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(editExpData.value)
    })
    if (res.ok) {
      const updated = await res.json()
      const idx = experiences.value.findIndex(e => e.id === updated.id)
      if (idx !== -1) experiences.value[idx] = updated
      editingExpId.value = null
    }
  } catch (err) {
    console.error('Failed to update experience:', err)
  }
}

onMounted(() => {
  fetchExperience().then(async () => {
    await nextTick()
    requestAnimationFrame(() => {
      gsap.from(".exp-item", {
        opacity: 0,
        y: 20,
        duration: 0.8,
        stagger: 0.2,
        ease: "power2.out",
        scrollTrigger: {
          trigger: ".exp-container",
          start: "top 85%",
        }
      })
    })
  })
})
</script>

<template>
  <section id="experience" class="font-mono section-compact relative overflow-hidden py-24">
    <div class="container relative z-10">
      <div class="flex justify-between items-center section-label-gap mb-16">
        <h2 class="text-[11px] uppercase tracking-[0.12em] text-muted font-medium">Experience</h2>
        <button 
          v-if="auth.isLoggedIn"
          @click="isEditing = !isEditing"
          class="flex items-center gap-2 text-[11px] uppercase tracking-widest px-4 py-1.5 border border-theme rounded-[4px] hover:text-primary transition-all text-muted"
        >
          <i :class="isEditing ? 'fa-solid fa-check-double' : 'fa-solid fa-pen-nib'"></i>
          {{ isEditing ? 'Finish' : 'Edit' }}
        </button>
      </div>

      <div class="exp-container relative px-4 lg:px-0">
        <!-- Vertical Line -->
        <div class="absolute left-0 lg:left-1/2 top-0 bottom-0 w-[1px] bg-gradient-to-b from-primary/40 via-primary/10 to-transparent -translate-x-1/2 hidden lg:block"></div>
        
        <div class="space-y-8 lg:space-y-12">
          <div 
            v-for="(exp, idx) in experiences" 
            :key="exp.id"
            class="exp-item relative flex flex-col lg:flex-row items-center justify-between gap-8 lg:gap-0"
          >
            <!-- Timeline Node -->
            <div class="absolute left-0 lg:left-1/2 w-3 h-3 rounded-full bg-primary shadow-[0_0_10px_rgba(29,158,117,0.5)] -translate-x-1/2 z-20 hidden lg:block"></div>

            <!-- Content -->
            <div :class="['w-full lg:w-[45%] group mx-auto lg:mx-0', idx % 2 === 0 ? 'lg:pr-12 lg:text-right' : 'lg:pl-12 lg:ml-auto']">
              <div class="bg-theme-card border border-theme p-6 rounded-[8px] hover:border-primary/40 transition-all duration-500 relative overflow-hidden text-left">
                <div v-if="isEditing && !editingExpId" class="absolute top-2 right-2 z-20 flex gap-2">
                  <button 
                    @click.stop="startEditExp(exp)"
                    class="text-[10px] uppercase font-bold text-muted hover:text-primary transition-colors border border-theme px-3 py-1 rounded"
                  >Edit</button>
                  <button 
                    @click.stop="handleDeleteExp(exp.id)"
                    class="text-[18px] text-muted hover:text-red-500 transition-colors"
                  >×</button>
                </div>

                <template v-if="editingExpId === exp.id">
                  <div class="flex flex-col gap-3">
                    <input v-model="editExpData.role" class="bg-theme/5 border border-theme text-[13px] px-3 py-2 rounded text-primary font-bold outline-none" placeholder="Role" />
                    <input v-model="editExpData.company" class="bg-theme/5 border border-theme text-[12px] px-3 py-2 rounded text-theme outline-none" placeholder="Company" />
                    <input v-model="editExpData.duration" class="bg-theme/5 border border-theme text-[12px] px-3 py-2 rounded text-theme outline-none" placeholder="Duration" />
                    <input v-model="editExpData.logo" class="bg-theme/5 border border-theme text-[12px] px-3 py-2 rounded text-theme outline-none" placeholder="Logo URL" />
                    <input v-model="editExpData.skills" class="bg-theme/5 border border-theme text-[12px] px-3 py-2 rounded text-theme outline-none" placeholder="Skills (comma separated)" />
                    <textarea v-model="editExpData.description" class="bg-theme/5 border border-theme text-[12px] px-3 py-2 rounded text-theme outline-none h-24" placeholder="Description"></textarea>
                    <div class="flex gap-2">
                      <button @click="handleUpdateExp" class="flex-1 bg-primary text-[#0a0a0a] py-2 rounded text-[11px] font-bold uppercase tracking-widest">Save</button>
                      <button @click="cancelEditExp" class="flex-1 bg-theme/10 border border-theme py-2 rounded text-[11px] font-bold text-muted uppercase tracking-widest">Cancel</button>
                    </div>
                  </div>
                </template>

                <template v-else>
                  <!-- Header: Logo and Title -->
                  <div class="flex items-start gap-4 mb-4" :class="[idx % 2 === 0 ? 'lg:flex-row-reverse' : '']">
                    <img 
                      v-if="exp.logo" 
                      :src="exp.logo" 
                      class="w-10 h-10 object-contain rounded-[4px] mt-1" 
                      :alt="exp.company"
                    >
                    <div :class="[idx % 2 === 0 ? 'lg:text-right' : 'text-left']">
                      <h4 class="text-primary text-[15px] font-bold tracking-tight leading-tight mb-1">{{ exp.role }}</h4>
                      <p class="text-theme text-[12px] opacity-80">{{ exp.company }}</p>
                    </div>
                  </div>
                  
                  <div class="flex" :class="[idx % 2 === 0 ? 'lg:justify-end' : 'justify-start']">
                    <span class="inline-block text-[10px] text-muted uppercase tracking-widest mb-4 px-2 py-0.5 border border-theme/30 rounded-full font-mono">
                      {{ exp.duration }}
                    </span>
                  </div>
                  
                  <p class="text-muted text-[13px] leading-relaxed mb-4" :class="[idx % 2 === 0 ? 'lg:text-right' : 'text-left']">
                    {{ exp.description }}
                  </p>

                  <!-- Skills Chips -->
                  <div class="flex flex-wrap gap-1.5" :class="[idx % 2 === 0 ? 'lg:justify-end' : 'justify-start']">
                    <span 
                      v-for="skill in exp.skills" 
                      :key="skill"
                      class="text-[9px] px-2 py-0.5 bg-primary/5 border border-primary/10 text-primary/80 rounded-[3px] uppercase tracking-wider"
                    >
                      {{ skill }}
                    </span>
                  </div>

                  <!-- Subtle Decorative Element -->
                  <div class="absolute top-0 right-0 w-16 h-16 bg-primary/5 rounded-full blur-3xl -z-10 group-hover:bg-primary/10 transition-colors"></div>
                </template>
              </div>
            </div>
          </div>
        </div>

        <!-- Admin Add Form -->
        <div v-if="isEditing" class="mt-12 p-8 border border-dashed border-theme rounded-[8px] bg-theme-card max-w-2xl mx-auto">
          <h3 class="text-[12px] uppercase tracking-widest text-primary mb-6">Add Experience</h3>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <input v-model="newExp.company" placeholder="Company Name" class="bg-theme/5 border border-theme text-[12px] px-4 py-3 rounded-[4px] focus:outline-none focus:border-primary text-theme" />
            <input v-model="newExp.role" placeholder="Role (e.g. Senior Developer)" class="bg-theme/5 border border-theme text-[12px] px-4 py-3 rounded-[4px] focus:outline-none focus:border-primary text-theme" />
            <input v-model="newExp.duration" placeholder="Duration (e.g. 2022 - 2024)" class="bg-theme/5 border border-theme text-[12px] px-4 py-3 rounded-[4px] focus:outline-none focus:border-primary text-theme" />
            <input v-model="newExp.logo" placeholder="Logo URL" class="bg-theme/5 border border-theme text-[12px] px-4 py-3 rounded-[4px] focus:outline-none focus:border-primary text-theme" />
            <input v-model="newExp.skills" placeholder="Skills (e.g. Vue, Python, AWS)" class="md:col-span-2 bg-theme/5 border border-theme text-[12px] px-4 py-3 rounded-[4px] focus:outline-none focus:border-primary text-theme" />
            <textarea v-model="newExp.description" placeholder="Short description of your impact..." class="md:col-span-2 bg-theme/5 border border-theme text-[12px] px-4 py-3 rounded-[4px] focus:outline-none focus:border-primary text-theme h-24"></textarea>
          </div>
          <button @click="handleAddExp" class="mt-6 w-full bg-primary text-[#0a0a0a] py-3 rounded-[4px] text-[11px] font-bold hover:opacity-90 transition-all uppercase tracking-widest">Publish Experience</button>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.exp-item {
  transition: transform 0.3s ease;
}
</style>
