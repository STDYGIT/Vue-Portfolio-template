<script setup>
import { ref, onMounted } from 'vue'
import { auth } from '../store'

const API_URL = '/api/coding-profiles'

const profiles = ref([])
const isEditing = ref(false)
const isLoading = ref(false)
const editingProfileId = ref(null)
const editProfileData = ref({})
const newProfile = ref({ platform: '', username: '', url: '', icon: '' })

const fetchProfiles = async () => {
  isLoading.value = true
  try {
    const res = await fetch(API_URL)
    const data = await res.json()
    profiles.value = data
  } catch (err) {
    console.error('Failed to fetch coding profiles:', err)
  } finally {
    isLoading.value = false
  }
}

const handleAddProfile = async () => {
  if (!newProfile.value.platform || !newProfile.value.url) return
  try {
    const res = await fetch(API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(newProfile.value)
    })
    if (res.ok) {
      const added = await res.json()
      profiles.value.push(added)
      newProfile.value = { platform: '', username: '', url: '', icon: '' }
    }
  } catch (err) {
    console.error('Failed to add profile:', err)
  }
}

const handleDeleteProfile = async (id) => {
  try {
    const res = await fetch(`${API_URL}/${id}`, { method: 'DELETE' })
    if (res.ok) {
      profiles.value = profiles.value.filter(p => p.id !== id)
    }
  } catch (err) {
    console.error('Failed to delete profile:', err)
  }
}

const startEditProfile = (profile) => {
  editingProfileId.value = profile.id
  editProfileData.value = { ...profile }
}

const cancelEditProfile = () => {
  editingProfileId.value = null
  editProfileData.value = {}
}

const handleUpdateProfile = async () => {
  try {
    const res = await fetch(`${API_URL}/${editingProfileId.value}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(editProfileData.value)
    })
    if (res.ok) {
      const updated = await res.json()
      const idx = profiles.value.findIndex(p => p.id === updated.id)
      if (idx !== -1) profiles.value[idx] = updated
      editingProfileId.value = null
    }
  } catch (err) {
    console.error('Failed to update profile:', err)
  }
}

onMounted(fetchProfiles)
</script>

<template>
  <section id="coding-profiles" class="font-mono section-compact relative overflow-hidden">
    <div class="container relative z-10">
      <div class="flex justify-between items-center section-label-gap">
        <h2 class="text-[11px] uppercase tracking-[0.12em] text-muted font-medium">Coding Platforms</h2>
        <button 
          v-if="auth.isLoggedIn"
          @click="isEditing = !isEditing"
          class="flex items-center gap-2 text-[11px] uppercase tracking-widest px-4 py-1.5 border border-theme rounded-[4px] hover:text-primary transition-all text-muted"
        >
          <i :class="isEditing ? 'fa-solid fa-check-double' : 'fa-solid fa-pen-nib'"></i>
          {{ isEditing ? 'Finish' : 'Edit' }}
        </button>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <div 
          v-for="profile in profiles" 
          :key="profile.id"
          class="profile-card bg-theme-card border border-theme rounded-[8px] p-5 flex flex-col gap-3 relative group transition-all duration-300 hover:border-primary/30"
          @click="isEditing && !editingProfileId ? startEditProfile(profile) : null"
        >
          <button 
            v-if="isEditing && !editingProfileId"
            @click.stop="handleDeleteProfile(profile.id)"
            class="absolute -top-2 -right-2 w-7 h-7 text-muted hover:text-red-500 transition-colors flex items-center justify-center bg-bg border border-theme rounded-full z-20 shadow-lg"
          >
            <i class="fa-solid fa-trash-can text-[11px]"></i>
          </button>

          <template v-if="editingProfileId === profile.id">
            <div class="flex flex-col gap-3 w-full">
              <input v-model="editProfileData.platform" placeholder="Platform" class="bg-theme/10 border border-theme text-[13px] px-3 py-2 rounded focus:outline-none text-theme" />
              <input v-model="editProfileData.username" placeholder="Username" class="bg-theme/10 border border-theme text-[12px] px-3 py-2 rounded focus:outline-none text-muted" />
              <input v-model="editProfileData.url" placeholder="Profile URL" class="bg-theme/10 border border-theme text-[12px] px-3 py-2 rounded focus:outline-none text-muted" />
              <input v-model="editProfileData.icon" placeholder="Icon Slug" class="bg-theme/10 border border-theme text-[11px] px-3 py-2 rounded focus:outline-none text-muted/60" />
              <div class="flex gap-2">
                <button @click.stop="handleUpdateProfile" class="flex-1 bg-primary/20 text-primary py-2 rounded text-[11px] font-bold uppercase tracking-widest">Save</button>
                <button @click.stop="cancelEditProfile" class="flex-1 bg-theme/5 text-muted py-2 rounded text-[11px] font-bold uppercase tracking-widest">Cancel</button>
              </div>
            </div>
          </template>

          <template v-else>
            <div class="flex items-start justify-between">
              <div class="flex items-center gap-4">
                <div class="w-12 h-12 flex-none bg-white/5 rounded-xl flex items-center justify-center border border-white/10 group-hover:border-primary/20 transition-colors shadow-inner">
                  <iconify-icon :icon="profile.icon || 'ph:code-bold'" class="text-[28px]"></iconify-icon>
                </div>
                <div>
                  <h3 class="text-[15px] font-bold text-theme tracking-tight">{{ profile.platform }}</h3>
                  <p class="text-[12px] text-muted font-normal tracking-wide">@{{ profile.username }}</p>
                </div>
              </div>
              <a 
                :href="profile.url" 
                target="_blank" 
                class="w-10 h-10 rounded-full bg-primary/5 border border-primary/10 flex items-center justify-center text-primary/70 hover:text-primary hover:bg-primary/20 hover:border-primary/30 transition-all"
                @click.stop
              >
                <i class="fa-solid fa-arrow-up-right-from-square text-[12px]"></i>
              </a>
            </div>
            
            <div class="mt-2 h-[1px] bg-theme/5 w-full"></div>
            
            <div class="flex items-center justify-between mt-1">
              <span class="text-[9px] uppercase tracking-[0.2em] text-muted/40 font-bold">Verified Profile</span>
              <div v-if="isEditing" class="text-[10px] uppercase font-bold text-primary animate-pulse">Click to Edit</div>
            </div>
          </template>
        </div>

        <!-- Add New Profile Form -->
        <div v-if="isEditing && !editingProfileId" class="profile-card border border-dashed border-theme rounded-[8px] p-5 flex flex-col gap-4 bg-theme-card/30">
          <h3 class="text-[11px] uppercase tracking-widest text-primary font-bold">Add New Platform</h3>
          <div class="flex flex-col gap-3">
            <input v-model="newProfile.platform" placeholder="Platform (e.g. LeetCode)" class="bg-theme/5 border border-theme text-[12px] px-3 py-2 rounded focus:outline-none focus:border-primary text-theme" />
            <input v-model="newProfile.username" placeholder="Username" class="bg-theme/5 border border-theme text-[12px] px-3 py-2 rounded focus:outline-none focus:border-primary text-theme" />
            <input v-model="newProfile.url" placeholder="URL" class="bg-theme/5 border border-theme text-[12px] px-3 py-2 rounded focus:outline-none focus:border-primary text-theme" />
            <input v-model="newProfile.icon" placeholder="Icon Slug (e.g. logos:leetcode)" class="bg-theme/5 border border-theme text-[12px] px-3 py-2 rounded focus:outline-none focus:border-primary text-theme" />
            <button @click="handleAddProfile" class="bg-primary text-[#0a0a0a] py-2.5 rounded text-[11px] font-bold hover:opacity-90 transition-all uppercase tracking-widest">Add Platform</button>
            
            <div class="flex flex-wrap gap-2 pt-2 border-t border-theme/5">
              <span class="text-[9px] uppercase tracking-widest text-muted/60 mr-2 py-1">Quick Add:</span>
              <button 
                v-for="sug in [
                  {name: 'LeetCode', icon: 'simple-icons:leetcode'},
                  {name: 'HackerRank', icon: 'simple-icons:hackerrank'},
                  {name: 'Codeforces', icon: 'simple-icons:codeforces'},
                  {name: 'GeeksforGeeks', icon: 'simple-icons:geeksforgeeks'},
                  {name: 'Codolio', icon: 'ph:code-bold'}
                ]"
                :key="sug.name"
                @click="newProfile.platform = sug.name; newProfile.icon = sug.icon"
                class="text-[9px] bg-theme/5 border border-theme/10 hover:border-primary/50 px-2 py-1 rounded-[4px] transition-all flex items-center gap-1.5 text-muted hover:text-primary"
              >
                <iconify-icon :icon="sug.icon" class="text-[12px]"></iconify-icon>
                {{ sug.name }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.profile-card {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}
.profile-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.3);
}
</style>
