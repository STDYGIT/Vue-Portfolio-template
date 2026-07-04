<script setup>
import { onMounted, ref, nextTick } from "vue";
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { auth } from "../store";

gsap.registerPlugin(ScrollTrigger);

const API_URL = "/api/projects";
const projects = ref([]);
const isEditing = ref(false);
const isLoading = ref(false);
const editingProjectId = ref(null);
const editProjectData = ref({});

const newProject = ref({
  title: '',
  description: '',
  summary: '',
  tags: '',
  github: '',
  live: '',
  image: ''
});

const fetchProjects = async () => {
  isLoading.value = true;
  try {
    const res = await fetch(API_URL);
    const data = await res.json();
    projects.value = data;
  } catch (err) {
    console.error("Failed to fetch projects:", err);
  } finally {
    isLoading.value = false;
  }
};

const handleAddProject = async () => {
  if (!newProject.value.title || !newProject.value.description) return;
  try {
    const payload = { ...newProject.value };
    if (typeof payload.tags === 'string') {
      payload.tags = payload.tags.split(',').map(t => t.trim()).filter(Boolean);
    }
    const res = await fetch(API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (res.ok) {
      const added = await res.json();
      projects.value.push(added);
      newProject.value = {
        title: "",
        description: "",
        summary: "",
        tags: "",
        github: "",
        live: "",
      };
    }
  } catch (err) {
    console.error("Failed to add project:", err);
  }
};

const handleDeleteProject = async (id) => {
  if (!confirm("Delete project?")) return;
  try {
    const res = await fetch(`${API_URL}/${id}`, { method: "DELETE" });
    if (res.ok) {
      projects.value = projects.value.filter((p) => p.id !== id);
    }
  } catch (err) {
    console.error("Failed to delete project:", err);
  }
};

const startEditProject = (project) => {
  editingProjectId.value = project.id;
  editProjectData.value = {
    ...project,
    tags: Array.isArray(project.tags) ? project.tags.join(", ") : project.tags,
  };
};

const cancelEditProject = () => {
  editingProjectId.value = null;
  editProjectData.value = {};
};

const handleUpdateProject = async () => {
  try {
    const payload = { ...editProjectData.value };
    if (typeof payload.tags === 'string') {
      payload.tags = payload.tags.split(',').map(t => t.trim()).filter(Boolean);
    }
    const res = await fetch(`${API_URL}/${editingProjectId.value}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (res.ok) {
      const updated = await res.json();
      const idx = projects.value.findIndex((p) => p.id === updated.id);
      if (idx !== -1) projects.value[idx] = updated;
      editingProjectId.value = null;
    }
  } catch (err) {
    console.error("Failed to update project:", err);
  }
};

onMounted(() => {
  fetchProjects().then(async () => {
    await nextTick();
    requestAnimationFrame(() => {
      gsap.from(".project-card", {
        scrollTrigger: {
          trigger: "#projects",
          start: "top 80%",
          toggleActions: "play none none none",
        },
        y: 40,
        opacity: 0,
        duration: 0.8,
        stagger: 0.15,
        ease: "power3.out",
      });
    });
  });
});

const hoveredProjectId = ref(null);

const onEnter = (el, id) => {
  if (isEditing.value) return;
  hoveredProjectId.value = id;
  gsap.to(el.currentTarget, {
    y: -6,
    borderColor: "var(--accent)",
    duration: 0.3,
    ease: "power2.out",
  });
};

const onLeave = (el, id) => {
  if (hoveredProjectId.value === id) {
    hoveredProjectId.value = null;
  }
  gsap.to(el.currentTarget, {
    y: 0,
    borderColor: "var(--border)",
    duration: 0.3,
    ease: "power2.inOut",
  });
};
</script>

<template>
  <section id="projects" class="font-mono bg-theme">
    <div class="container">
      <div class="flex justify-between items-center section-label-gap">
        <h2
          class="text-[11px] uppercase tracking-[0.12em] text-muted font-medium"
        >
          Selected Works
        </h2>

        <button
          v-if="auth.isLoggedIn"
          @click="isEditing = !isEditing"
          class="text-[11px] uppercase tracking-widest px-4 py-1.5 border border-theme rounded-[4px] hover:text-primary transition-all text-muted"
        >
          {{ isEditing ? "Finish" : "Edit" }}
        </button>
      </div>

      <div class="columns-1 md:columns-2 gap-4 space-y-4">
        <!-- Add Project Card -->
        <div
          v-if="isEditing"
          class="project-card bg-theme-card border border-dashed border-theme rounded-[8px] p-5 animate-in fade-in duration-500 break-inside-avoid"
        >
          <h3
            class="text-[12px] font-bold text-theme mb-4 uppercase tracking-widest"
          >
            New Project
          </h3>
          <div class="space-y-3">
            <input
              v-model="newProject.title"
              placeholder="Title"
              class="w-full bg-theme/5 border border-theme rounded-[4px] px-3 py-2 text-[12px] text-theme outline-none focus:border-primary"
            />
            <textarea
              v-model="newProject.description"
              placeholder="Description"
              class="w-full bg-theme/5 border border-theme rounded-[4px] px-3 py-2 text-[12px] text-theme outline-none focus:border-primary resize-none"
              rows="2"
            ></textarea>
            <input
              v-model="newProject.tags"
              placeholder="Tags"
              class="w-full bg-theme/5 border border-theme rounded-[4px] px-3 py-2 text-[12px] text-theme outline-none focus:border-primary"
            />
            <div class="flex gap-2">
              <input v-model="newProject.github" placeholder="GitHub" class="w-full bg-theme/5 border border-theme rounded-[4px] px-3 py-2 text-[12px] text-theme outline-none focus:border-primary" />
              <input v-model="newProject.live" placeholder="Live" class="w-full bg-theme/5 border border-theme rounded-[4px] px-3 py-2 text-[12px] text-theme outline-none focus:border-primary" />
            </div>
            <input v-model="newProject.image" placeholder="Image URL" class="w-full bg-theme/5 border border-theme rounded-[4px] px-3 py-2 text-[12px] text-theme outline-none focus:border-primary" />
            <button @click="handleAddProject" class="w-full bg-primary text-theme-inverted py-2 rounded-[4px] text-[12px] font-bold hover:opacity-90">
              Create
            </button>
          </div>
        </div>

        <div
          v-for="project in projects"
          :key="project.id"
          class="project-card relative bg-theme-card border border-theme rounded-[8px] p-5 cursor-default flex flex-col overflow-hidden break-inside-avoid mb-4"
          @mouseenter="onEnter($event, project.id)"
          @mouseleave="onLeave($event, project.id)"
        >
          <div v-if="isEditing && !editingProjectId" class="absolute top-3 right-3 z-20 flex gap-2">
            <button
              @click.stop="startEditProject(project)"
              class="w-8 h-8 rounded-full bg-bg border border-theme flex items-center justify-center text-muted hover:text-primary transition-colors shadow-lg"
              title="Edit"
            >
              <i class="fa-solid fa-pen-to-square text-[13px]"></i>
            </button>
            <button
              @click.stop="handleDeleteProject(project.id)"
              class="w-8 h-8 rounded-full bg-bg border border-theme flex items-center justify-center text-muted hover:text-red-500 transition-colors shadow-lg"
              title="Delete"
            >
              <i class="fa-solid fa-trash-can text-[13px]"></i>
            </button>
          </div>

          <!-- Edit Overlay -->
          <div
            v-if="editingProjectId === project.id"
            class="absolute inset-0 bg-bg/95 backdrop-blur-xl z-30 p-5 flex flex-col gap-2 overflow-y-auto border border-theme"
          >
            <input
              v-model="editProjectData.title"
              class="w-full bg-theme/5 border border-theme rounded px-2 py-1 text-[13px] text-theme outline-none"
              placeholder="Title"
            />
            <textarea
              v-model="editProjectData.description"
              class="w-full bg-theme/5 border border-theme rounded px-2 py-1 text-[12px] text-theme outline-none h-20 resize-none"
              placeholder="Description"
            ></textarea>
            <input v-model="editProjectData.tags" class="w-full bg-theme/5 border border-theme rounded px-2 py-1 text-[11px] text-muted outline-none" placeholder="Tags (comma separated)" />
            <input v-model="editProjectData.github" class="w-full bg-theme/5 border border-theme rounded px-2 py-1 text-[11px] text-muted outline-none" placeholder="GitHub URL" />
            <input v-model="editProjectData.live" class="w-full bg-theme/5 border border-theme rounded px-2 py-1 text-[11px] text-muted outline-none" placeholder="Live URL" />
            <input v-model="editProjectData.image" class="w-full bg-theme/5 border border-theme rounded px-2 py-1 text-[11px] text-muted outline-none" placeholder="Image URL" />
            <div class="flex gap-2 mt-2">
              <button @click="handleUpdateProject" class="flex-1 bg-primary text-theme-inverted py-1.5 rounded text-[11px] font-bold uppercase tracking-widest">Save</button>
              <button @click="cancelEditProject" class="flex-1 bg-theme/10 border border-theme py-1.5 rounded text-[11px] font-bold text-muted uppercase tracking-widest">Cancel</button>
            </div>
          </div>

          <div class="flex flex-col gap-4 h-full relative group">
            <h3 class="text-[14px] font-bold text-theme tracking-tight">{{ project.title }}</h3>
            
            <div class="relative w-full aspect-video rounded-[6px] overflow-hidden bg-theme/5 border border-theme/10 flex items-center justify-center">
              <img 
                v-if="project.image" 
                :src="project.image" 
                class="w-full h-full object-cover transition-transform duration-700"
                :class="{ 'scale-110': hoveredProjectId === project.id }"
                :alt="project.title"
              />
              <div v-else class="w-full h-full bg-gradient-to-br from-primary/10 to-primary/5 flex items-center justify-center">
                <span class="text-[32px] font-bold text-primary/20 uppercase tracking-tighter">{{ project.title.charAt(0) }}</span>
              </div>
            </div>

            <!-- Hover Description Smooth Expand (Always visible on mobile/tablet) -->
            <div 
              class="grid transition-all duration-500 ease-in-out opacity-100 lg:opacity-0 transform translate-y-0 lg:translate-y-2 grid-rows-[1fr]"
              :class="[
                hoveredProjectId === project.id 
                  ? 'lg:grid-rows-[1fr] lg:opacity-100 lg:translate-y-0' 
                  : 'lg:grid-rows-[0fr]'
              ]"
            >
              <div class="overflow-hidden">
                <p class="text-[12px] text-theme leading-relaxed font-medium pt-2 pb-2">
                  {{ project.description }}
                </p>
              </div>
            </div>

            <div class="flex flex-wrap gap-2 mt-auto">
              <span 
                v-for="tag in project.tags.slice(0, 5)" 
                :key="tag"
                class="text-[9px] uppercase tracking-widest text-primary border border-primary/20 bg-primary/5 px-2 py-0.5 rounded-[4px]"
              >
                {{ tag }}
              </span>
            </div>
            
            <div class="mt-auto flex gap-3 pt-4 border-t border-theme/10">
              <a v-if="project.github" :href="project.github" target="_blank" class="flex items-center justify-center gap-2 px-4 py-2 text-[11px] font-bold border border-theme text-theme hover:border-primary transition-all rounded-[4px] flex-1">
                <i class="fa-brands fa-github"></i>
                GitHub
              </a>
              <a v-if="project.live" :href="project.live" target="_blank" class="flex items-center justify-center gap-2 px-4 py-2 text-[11px] font-bold bg-primary text-theme-inverted hover:opacity-90 transition-all rounded-[4px] flex-1">
                <i class="fa-solid fa-square-up-right"></i>
                Live Demo
              </a>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.project-card {
  will-change: transform, border-color;
}
.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.text-theme-inverted {
  color: var(--bg);
}
[data-theme="light"] .text-theme-inverted {
  color: #ffffff;
}
</style>
