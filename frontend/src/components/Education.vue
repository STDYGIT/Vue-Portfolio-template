<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { gsap } from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { auth } from '../store'

gsap.registerPlugin(ScrollTrigger)

const education = ref([])
const isEditing = ref(false)
const editingEduId = ref(null)
const editEduData = ref({})
const newEdu = ref({ institute: '', degree: '', description: '', logo: '', status: 'Ongoing', profile_link: '' })
const newEduDates = ref({ start_date: '', end_date: '' })

const fetchEducation = async () => {
  try {
    const res = await fetch('/api/education')
    const data = await res.json()
    // Sort by start_date descending (latest first)
    education.value = data.sort((a, b) => {
      const aDate = parseInt(a.start_date) || 0
      const bDate = parseInt(b.start_date) || 0
      return bDate - aDate
    })
  } catch (err) {
    console.error('Failed to fetch education:', err)
  }
}

const handleAddEdu = async () => {
  if (!newEdu.value.institute || !newEdu.value.degree) return
  try {
    const payload = {
      ...newEdu.value,
      start_date: newEduDates.value.start_date,
      end_date: newEduDates.value.end_date || 'Present'
    }
    const res = await fetch('/api/education', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })
    if (res.ok) {
      await fetchEducation()
      newEdu.value = { institute: '', degree: '', description: '', logo: '', status: 'Ongoing', profile_link: '' }
      newEduDates.value = { start_date: '', end_date: '' }
    }
  } catch (err) {
    console.error('Failed to add education:', err)
  }
}

const handleDeleteEdu = async (id) => {
  if (!confirm('Delete education?')) return
  try {
    const res = await fetch(`/api/education/${id}`, { method: 'DELETE' })
    if (res.ok) {
      education.value = education.value.filter(e => e.id !== id)
    }
  } catch (err) {
    console.error('Failed to delete education:', err)
  }
}

const startEditEdu = (edu) => {
  editingEduId.value = edu.id
  editEduData.value = { ...edu }
}

const cancelEditEdu = () => {
  editingEduId.value = null
  editEduData.value = {}
}

const handleUpdateEdu = async () => {
  try {
    const res = await fetch(`/api/education/${editingEduId.value}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(editEduData.value)
    })
    if (res.ok) {
      await fetchEducation()
      editingEduId.value = null
    }
  } catch (err) {
    console.error('Failed to update education:', err)
  }
}

onMounted(() => {
  fetchEducation().then(async () => {
    await nextTick()
    requestAnimationFrame(() => {
      const tl = gsap.timeline({
        scrollTrigger: {
          trigger: ".edu-vertical-tree",
          start: "top 70%",
        }
      })

      // Animate Trunk
      tl.from(".trunk-line", { scaleY: 0, transformOrigin: "top", duration: 1.5, ease: "none" })
      
      // Animate Branches and Cards
      education.value.forEach((_, idx) => {
        tl.from(`.branch-${idx}`, { scaleX: 0, transformOrigin: idx % 2 === 0 ? "right" : "left", duration: 0.5 }, "-=0.5")
        tl.from(`.edu-card-${idx}`, { opacity: 0, y: 30, duration: 0.6 }, "-=0.3")
      })
    })
  })
})
</script>

<template>
  <section id="education" class="font-mono section-compact relative overflow-hidden py-24 bg-theme/5">
    <div class="container relative z-10">
      <div class="flex justify-between items-center section-label-gap mb-24">
        <h2 class="text-[11px] uppercase tracking-[0.12em] text-muted font-medium">Academics</h2>
        <button 
          v-if="auth.isLoggedIn"
          @click="isEditing = !isEditing"
          class="flex items-center gap-2 text-[11px] uppercase tracking-widest px-4 py-1.5 border border-theme rounded-[4px] hover:text-primary transition-all text-muted"
        >
          <i :class="isEditing ? 'fa-solid fa-check-double' : 'fa-solid fa-pen-nib'"></i>
          {{ isEditing ? 'Finish' : 'Edit' }}
        </button>
      </div>

      <div class="edu-vertical-tree relative max-w-4xl mx-auto min-h-[600px] px-4 lg:px-0">
        <!-- Central Trunk -->
        <div class="trunk-line absolute left-1/2 top-0 bottom-0 w-[2px] bg-gradient-to-b from-primary/40 via-primary/20 to-transparent -translate-x-1/2 hidden lg:block"></div>
        
        <div class="space-y-12 lg:space-y-32">
          <div 
            v-for="(edu, idx) in education" 
            :key="edu.id"
            class="relative flex flex-col lg:flex-row items-center justify-between"
          >
            <!-- Branch Line -->
            <div 
              :class="[
                'branch-' + idx, 
                'absolute top-1/2 h-[1px] bg-primary/30 hidden lg:block',
                idx % 2 === 0 ? 'right-1/2 w-16' : 'left-1/2 w-16'
              ]"
            ></div>

            <!-- Card -->
            <div :class="[
              'edu-card-' + idx,
              'w-full lg:w-[42%] group mx-auto lg:mx-0',
              idx % 2 === 0 ? 'lg:mr-auto' : 'lg:ml-auto'
            ]">
              <div class="bg-theme-card border border-theme p-8 rounded-[12px] hover:border-primary/40 transition-all duration-500 relative overflow-hidden shadow-2xl">
                
                <div v-if="isEditing && !editingEduId" class="absolute top-4 right-4 z-20 flex gap-2">
                  <button @click.stop="startEditEdu(edu)" class="text-[10px] uppercase font-bold text-muted hover:text-primary transition-colors border border-theme px-3 py-1 rounded">Edit</button>
                  <button @click.stop="handleDeleteEdu(edu.id)" class="text-[18px] text-muted hover:text-red-500 transition-colors">×</button>
                </div>

                <!-- Edit Form -->
                <div v-if="editingEduId === edu.id" class="flex flex-col gap-3">
                  <input v-model="editEduData.degree" class="bg-theme/5 border border-theme text-[13px] px-3 py-2 rounded text-primary font-bold outline-none" placeholder="Degree" />
                  <input v-model="editEduData.institute" class="bg-theme/5 border border-theme text-[12px] px-3 py-2 rounded text-theme outline-none" placeholder="Institute" />
                  <div class="flex gap-2">
                    <input v-model="editEduData.start_date" class="bg-theme/5 border border-theme text-[11px] px-3 py-2 rounded text-muted outline-none flex-1" placeholder="Start Date" />
                    <input v-model="editEduData.end_date" class="bg-theme/5 border border-theme text-[11px] px-3 py-2 rounded text-muted outline-none flex-1" placeholder="End Date (or Present)" />
                  </div>
                  <select v-model="editEduData.status" class="bg-theme/5 border border-theme text-[11px] px-3 py-2 rounded text-primary outline-none">
                    <option value="Ongoing">Ongoing</option>
                    <option value="Completed">Completed</option>
                  </select>
                  <textarea v-model="editEduData.description" class="bg-theme/5 border border-theme text-[11px] px-3 py-2 rounded text-muted outline-none h-20 resize-none" placeholder="Description"></textarea>
                  <input v-model="editEduData.logo" class="bg-theme/5 border border-theme text-[10px] px-3 py-2 rounded text-muted outline-none" placeholder="Logo URL" />
                  <input v-model="editEduData.profile_link" class="bg-theme/5 border border-theme text-[10px] px-3 py-2 rounded text-muted outline-none" placeholder="Profile Link (e.g. IIT Madras portal)" />
                  <div class="flex gap-2">
                    <button @click="handleUpdateEdu" class="flex-1 bg-primary text-[#0a0a0a] py-2 rounded text-[11px] font-bold uppercase tracking-widest">Save</button>
                    <button @click="cancelEditEdu" class="flex-1 border border-theme py-2 rounded text-[11px] font-bold text-muted uppercase tracking-widest">Cancel</button>
                  </div>
                </div>

                <template v-else>
                  <div class="flex items-center gap-5 mb-6">
                    <div class="w-16 h-16 bg-white rounded-[12px] p-2 flex items-center justify-center flex-none shadow-inner group-hover:scale-105 transition-transform duration-500">
                      <img v-if="edu.logo" :src="edu.logo" class="w-full h-full object-contain" :alt="edu.institute" />
                      <div v-else class="text-primary font-bold text-[24px]">{{ edu.institute[0] }}</div>
                    </div>
                    <div>
                      <span class="text-[10px] text-muted uppercase tracking-[0.2em] block mb-1 opacity-60">
                        {{ edu.start_date }} — {{ edu.end_date }}
                      </span>
                      <h4 class="text-theme text-[17px] font-bold leading-tight group-hover:text-primary transition-colors duration-300">{{ edu.degree }}</h4>
                    </div>
                  </div>

                  <p class="text-muted text-[12px] tracking-widest uppercase font-semibold mb-4 flex items-center gap-2">
                    <span class="w-1.5 h-1.5 rounded-full bg-primary/40"></span>
                    {{ edu.institute }}
                  </p>

                  <p class="text-[12px] text-theme leading-relaxed mb-6 opacity-80">
                    {{ edu.description }}
                  </p>

                  <div class="mt-auto flex items-center justify-between pt-5 border-t border-theme/10">
                    <div class="flex items-center gap-2">
                      <div :class="['w-1.5 h-1.5 rounded-full animate-pulse', edu.status === 'Ongoing' ? 'bg-primary' : 'bg-muted']"></div>
                      <span :class="['text-[9px] font-bold uppercase tracking-widest', edu.status === 'Ongoing' ? 'text-primary' : 'text-muted']">
                        {{ edu.status }}
                      </span>
                    </div>
                    <a 
                      v-if="edu.profile_link" 
                      :href="edu.profile_link" 
                      target="_blank" 
                      class="text-[9px] uppercase tracking-widest font-bold text-primary/60 hover:text-primary transition-colors flex items-center gap-1.5"
                    >
                      <i class="fa-solid fa-arrow-up-right-from-square text-[8px]"></i>
                      View Profile
                    </a>
                  </div>

                  <!-- Subtle Decorative Elements -->
                  <div class="absolute -top-12 -right-12 w-24 h-24 bg-primary/5 rounded-full blur-3xl group-hover:bg-primary/10 transition-colors"></div>
                </template>
              </div>
            </div>
          </div>
        </div>

        <!-- Admin Add Form -->
        <div v-if="isEditing" class="mt-24 p-8 border border-dashed border-theme rounded-[8px] bg-theme-card max-w-2xl mx-auto relative z-20 shadow-xl">
          <h3 class="text-[12px] uppercase tracking-widest text-primary mb-6">Add Education</h3>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <input v-model="newEdu.institute" placeholder="Institute Name" class="bg-theme/5 border border-theme text-[12px] px-4 py-3 rounded-[4px] focus:outline-none focus:border-primary text-theme" />
            <input v-model="newEdu.degree" placeholder="Degree / Course" class="bg-theme/5 border border-theme text-[12px] px-4 py-3 rounded-[4px] focus:outline-none focus:border-primary text-theme" />
            <input v-model="newEduDates.start_date" placeholder="Start Date (e.g. 2023)" class="bg-theme/5 border border-theme text-[12px] px-4 py-3 rounded-[4px] focus:outline-none focus:border-primary text-theme" />
            <input v-model="newEduDates.end_date" placeholder="End Date (or Present)" class="bg-theme/5 border border-theme text-[12px] px-4 py-3 rounded-[4px] focus:outline-none focus:border-primary text-theme" />
            <select v-model="newEdu.status" class="bg-theme/5 border border-theme text-[12px] px-4 py-3 rounded-[4px] focus:outline-none focus:border-primary text-theme">
              <option value="Ongoing">Ongoing</option>
              <option value="Completed">Completed</option>
            </select>
            <textarea v-model="newEdu.description" placeholder="Description of your studies..." class="md:col-span-2 bg-theme/5 border border-theme text-[12px] px-4 py-3 rounded-[4px] focus:outline-none focus:border-primary text-theme h-20"></textarea>
            <input v-model="newEdu.logo" placeholder="Logo URL" class="md:col-span-2 bg-theme/5 border border-theme text-[12px] px-4 py-3 rounded-[4px] focus:outline-none focus:border-primary text-theme" />
            <input v-model="newEdu.profile_link" placeholder="Profile Link (optional)" class="md:col-span-2 bg-theme/5 border border-theme text-[12px] px-4 py-3 rounded-[4px] focus:outline-none focus:border-primary text-theme" />
          </div>
          <button @click="handleAddEdu" class="mt-6 w-full bg-primary text-[#0a0a0a] py-3 rounded-[4px] text-[11px] font-bold hover:opacity-90 transition-all uppercase tracking-widest">Add Education</button>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.edu-item {
  position: relative;
}
</style>
