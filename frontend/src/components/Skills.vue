<script setup>
import { onMounted, onUnmounted, ref, computed, watch, nextTick } from 'vue'
import { gsap } from 'gsap'
import { auth, theme } from '../store'

const API_URL = '/api/skills'

const skills = ref([])
const isEditing = ref(false)
const isLoading = ref(false)
const editingSkillId = ref(null)
const editSkillData = ref({})

const newSkill = ref({ name: '', subtitle: '', category: '', icon: '' })

const categories = [
  { name: 'Frontend', color: '#7F77DD' },
  { name: 'Backend', color: '#1D9E75' },
  { name: 'Infra / DevOps', color: '#D85A30' }
]

const groupedSkills = computed(() => {
  return categories.map(cat => ({
    ...cat,
    skills: skills.value.filter(s => s.category === cat.name)
  }))
})

const fetchSkills = async () => {
  isLoading.value = true
  try {
    const res = await fetch(API_URL)
    const data = await res.json()
    skills.value = data
  } catch (err) {
    console.error('Failed to fetch skills:', err)
  } finally {
    isLoading.value = false
  }
}

const handleAddSkill = async (category) => {
  if (!newSkill.value.name || !newSkill.value.subtitle) return
  const payload = { ...newSkill.value, category }
  try {
    const res = await fetch(API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })
    if (res.ok) {
      const added = await res.json()
      skills.value.push(added)
      newSkill.value = { name: '', subtitle: '', category: '', icon: '' }
    }
  } catch (err) {
    console.error('Failed to add skill:', err)
  }
}

const handleDeleteSkill = async (id) => {
  try {
    const res = await fetch(`${API_URL}/${id}`, { method: 'DELETE' })
    if (res.ok) {
      skills.value = skills.value.filter(s => s.id !== id)
    }
  } catch (err) {
    console.error('Failed to delete skill:', err)
  }
}

const startEditSkill = (skill) => {
  editingSkillId.value = skill.id
  editSkillData.value = { ...skill }
}

const cancelEditSkill = () => {
  editingSkillId.value = null
  editSkillData.value = {}
}

const handleUpdateSkill = async () => {
  try {
    const res = await fetch(`${API_URL}/${editingSkillId.value}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(editSkillData.value)
    })
    if (res.ok) {
      const updated = await res.json()
      const idx = skills.value.findIndex(s => s.id === updated.id)
      if (idx !== -1) skills.value[idx] = updated
      editingSkillId.value = null
    }
  } catch (err) {
    console.error('Failed to update skill:', err)
  }
}

// ─── Globe Icon Engine ─────────────────────────────────
const canvasRef = ref(null)
const globeSize = ref(340)
const isExpanded = ref(false)
let animationFrame = null
let rotation = { x: 0.3, y: 0 }
let autoRotateSpeed = 0.003
let isDragging = false
let lastMouse = { x: 0, y: 0 }
let velocity = { x: 0, y: 0 }
let meshDots = []
let iconNodes = []
let time = 0

const BASE_RADIUS = 120
let GLOBE_RADIUS = BASE_RADIUS
const MESH_COUNT = 600
const DPR = typeof window !== 'undefined' ? Math.min(window.devicePixelRatio, 2) : 1

function animateGlobeTo(target) {
  gsap.to(globeSize, {
    value: target,
    duration: 0.6,
    ease: 'power3.inOut',
    onUpdate: () => {
      const canvas = canvasRef.value
      if (canvas) {
        canvas.width = globeSize.value * DPR
        canvas.height = globeSize.value * DPR
        canvas.style.width = globeSize.value + 'px'
        canvas.style.height = globeSize.value + 'px'
        // Scale globe radius proportionally
        GLOBE_RADIUS = BASE_RADIUS * (globeSize.value / 340)
        meshDots = fibSphere(MESH_COUNT, GLOBE_RADIUS)
        iconNodes = distributeIcons(skills.value)
      }
    }
  })
}

function growGlobe() {
  const next = Math.min(globeSize.value + 120, 700)
  animateGlobeTo(next)
}

function shrinkGlobe() {
  const next = Math.max(globeSize.value - 120, 340)
  animateGlobeTo(next)
}

// Theme-aware color palette for the globe
function getGlobeColors() {
  const isLight = theme.current === 'light'
  return {
    meshDot: isLight ? '#52525b' : '#71717a',
    meshAlpha: isLight ? 1.4 : 0.7,
    gridLine: isLight ? '#3f3f46' : '#a1a1aa',
    rimColor: isLight ? 'rgba(0, 0, 0, 0.12)' : 'rgba(127, 119, 221, 0.08)',
    rimInner: isLight ? 'rgba(0, 0, 0, 0.04)' : 'rgba(127, 119, 221, 0.03)',
    fillColor: isLight ? '#d4d4d8' : '#a1a1aa',
    fillAlpha: isLight ? 0.25 : 0.04,
    specColor: isLight ? 'rgba(255,255,255,0.7)' : 'rgba(255,255,255,0.06)',
    ambientA: isLight ? 'rgba(0, 0, 0, 0.06)' : 'rgba(127, 119, 221, 0.04)',
    ambientB: isLight ? 'rgba(0, 0, 0, 0.03)' : 'rgba(29, 158, 117, 0.02)',
    borderColor: isLight ? '#a1a1aa' : '#7F77DD',
    borderAlpha: isLight ? 0.35 : 0.06,
    gridAlphaMultiplier: isLight ? 0.35 : 0.08,
    lonAlphaMultiplier: isLight ? 0.25 : 0.06,
    shadow: false,
    iconAlpha: isLight ? 1.0 : 0.85,
    glowAlpha: isLight ? 0.1 : 0.2
  }
}

// Icon database with brand colors and SimpleIcons slugs
const iconDb = {
  'vue.js': { slug: 'vuedotjs', color: '#4FC08D' },
  'vue': { slug: 'vuedotjs', color: '#4FC08D' },
  'react': { slug: 'react', color: '#61DAFB' },
  'node.js': { slug: 'nodedotjs', color: '#5FA04E' },
  'nodejs': { slug: 'nodedotjs', color: '#5FA04E' },
  'python': { slug: 'python', color: '#3776AB' },
  'docker': { slug: 'docker', color: '#2496ED' },
  'aws': { slug: 'amazonaws', color: '#FF9900' },
  'amazon web services': { slug: 'amazonaws', color: '#FF9900' },
  'tailwind': { slug: 'tailwindcss', color: '#06B6D4' },
  'tailwind css': { slug: 'tailwindcss', color: '#06B6D4' },
  'tailwindcss': { slug: 'tailwindcss', color: '#06B6D4' },
  'git': { slug: 'git', color: '#F05032' },
  'github': { slug: 'github', color: '#ffffff' },
  'github actions': { slug: 'githubactions', color: '#2088FF' },
  'javascript': { slug: 'javascript', color: '#F7DF1E' },
  'js': { slug: 'javascript', color: '#F7DF1E' },
  'typescript': { slug: 'typescript', color: '#3178C6' },
  'ts': { slug: 'typescript', color: '#3178C6' },
  'flask': { slug: 'flask', color: '#ffffff' },
  'postgresql': { slug: 'postgresql', color: '#4169E1' },
  'postgres': { slug: 'postgresql', color: '#4169E1' },
  'mongodb': { slug: 'mongodb', color: '#47A248' },
  'redis': { slug: 'redis', color: '#FF4438' },
  'firebase': { slug: 'firebase', color: '#DD2C00' },
  'kubernetes': { slug: 'kubernetes', color: '#326CE5' },
  'k8s': { slug: 'kubernetes', color: '#326CE5' },
  'nginx': { slug: 'nginx', color: '#009639' },
  'linux': { slug: 'linux', color: '#FCC624' },
  'html': { slug: 'html5', color: '#E34F26' },
  'html5': { slug: 'html5', color: '#E34F26' },
  'css': { slug: 'css3', color: '#1572B6' },
  'css3': { slug: 'css3', color: '#1572B6' },
  'sass': { slug: 'sass', color: '#CC6699' },
  'vite': { slug: 'vite', color: '#646CFF' },
  'npm': { slug: 'npm', color: '#CB3837' },
  'express': { slug: 'express', color: '#ffffff' },
  'express.js': { slug: 'express', color: '#ffffff' },
  'gsap': { slug: 'greensock', color: '#88CE02' },
  'figma': { slug: 'figma', color: '#F24E1E' },
  'vercel': { slug: 'vercel', color: '#ffffff' },
  'netlify': { slug: 'netlify', color: '#00C7B7' },
  'graphql': { slug: 'graphql', color: '#E10098' },
  'django': { slug: 'django', color: '#092E20' },
  'c++': { slug: 'cplusplus', color: '#00599C' },
  'c': { slug: 'c', color: '#A8B9CC' },
  'java': { slug: 'openjdk', color: '#ED8B00' },
  'mysql': { slug: 'mysql', color: '#4479A1' },
  'sqlite': { slug: 'sqlite', color: '#003B57' },
  'svelte': { slug: 'svelte', color: '#FF3E00' },
  'angular': { slug: 'angular', color: '#0F0F11' },
  'next.js': { slug: 'nextdotjs', color: '#ffffff' },
  'nextjs': { slug: 'nextdotjs', color: '#ffffff' },
  'rust': { slug: 'rust', color: '#ffffff' },
  'go': { slug: 'go', color: '#00ADD8' },
  'swift': { slug: 'swift', color: '#F05138' },
  'terraform': { slug: 'terraform', color: '#844FBA' },
  'railway': { slug: 'railway', color: '#ffffff' },
  'render': { slug: 'render', color: '#ffffff' },
  'supabase': { slug: 'supabase', color: '#3ECF8E' },
  'prisma': { slug: 'prisma', color: '#2D3748' },
}

// Image cache
const loadedIcons = {}

function getIconInfo(name) {
  const key = name.toLowerCase().trim()
  return iconDb[key] || null
}

// Get the best icon slug for a skill (for <iconify-icon>)
function getSkillIcon(skill) {
  if (skill.icon) return skill.icon
  const info = getIconInfo(skill.name)
  if (info) {
    // Some icons are only in simple-icons, not logos
    const simpleOnly = ['render', 'railway', 'supabase', 'prisma', 'github', 'vercel']
    if (simpleOnly.includes(info.slug)) return `simple-icons:${info.slug}`
    return `logos:${info.slug}`
  }
  return ''
}

// Get the best icon URL for a skill (for 2D Canvas drawImage)
function getSkillIconUrl(skill) {
  const icon = getSkillIcon(skill)
  if (!icon) return ''
  if (icon.startsWith('http')) return icon
  if (icon.includes(':')) {
    const [set, name] = icon.split(':')
    return `https://api.iconify.design/${set}/${name}.svg`
  }
  return ''
}

function loadIcon(url) {
  return new Promise((resolve) => {
    if (!url) { resolve(null); return }
    if (loadedIcons[url]) { resolve(loadedIcons[url]); return }
    const img = new Image()
    img.crossOrigin = 'anonymous'
    img.src = url
    img.onload = () => {
      loadedIcons[url] = img
      resolve(img)
    }
    img.onerror = () => resolve(null)
  })
}

// Fibonacci sphere for mesh dots
function fibSphere(count, radius) {
  const pts = []
  const golden = Math.PI * (3 - Math.sqrt(5))
  for (let i = 0; i < count; i++) {
    const y = 1 - (i / (count - 1)) * 2
    const r = Math.sqrt(1 - y * y)
    const theta = golden * i
    pts.push({
      x: Math.cos(theta) * r * radius,
      y: y * radius,
      z: Math.sin(theta) * r * radius,
      alpha: 0.08 + Math.random() * 0.15,
      size: 0.6 + Math.random() * 0.8
    })
  }
  return pts
}

// Distribute skills densely on sphere using fibonacci
function distributeIcons(skillList) {
  const nodes = []
  if (!skillList || skillList.length === 0) return []
  
  // Duplicate skills to fill sphere densely
  let expanded = [...skillList]
  while (expanded.length < 40) {
    expanded = [...expanded, ...skillList]
  }
  expanded = expanded.slice(0, 50)

  const golden = Math.PI * (3 - Math.sqrt(5))
  const count = expanded.length

  for (let i = 0; i < count; i++) {
    const y = 1 - (i / (count - 1)) * 2
    const r = Math.sqrt(1 - y * y)
    const theta = golden * i

    const skill = expanded[i]
    const iconUrl = getSkillIconUrl(skill)
    const info = getIconInfo(skill.name)
    const catColor = categories.find(c => c.name === skill.category)?.color || '#7F77DD'

    nodes.push({
      x: Math.cos(theta) * r * GLOBE_RADIUS,
      y: y * GLOBE_RADIUS,
      z: Math.sin(theta) * r * GLOBE_RADIUS,
      name: skill.name,
      iconUrl,
      color: info?.color || catColor,
      category: skill.category,
      img: iconUrl ? (loadedIcons[iconUrl] || null) : null,
      pulsePhase: Math.random() * Math.PI * 2
    })
  }
  return nodes
}

// 3D math
function rotatePoint(x, y, z, rx, ry) {
  let cosY = Math.cos(ry), sinY = Math.sin(ry)
  let x1 = x * cosY - z * sinY
  let z1 = x * sinY + z * cosY
  let cosX = Math.cos(rx), sinX = Math.sin(rx)
  let y1 = y * cosX - z1 * sinX
  let z2 = y * sinX + z1 * cosX
  return { x: x1, y: y1, z: z2 }
}

function project(x, y, z, cx, cy) {
  const fov = 500
  const scale = fov / (fov + z)
  return { x: cx + x * scale, y: cy + y * scale, scale, z }
}

// Build
function init() {
  meshDots = fibSphere(MESH_COUNT, GLOBE_RADIUS)
}

async function buildIcons() {
  iconNodes = distributeIcons(skills.value)
  // Load all icon images
  const promises = iconNodes.map(async (node) => {
    if (node.iconUrl && !node.img) {
      node.img = await loadIcon(node.iconUrl)
    }
  })
  await Promise.all(promises)
}

// Render loop
function render() {
  const canvas = canvasRef.value
  if (!canvas) return
  const ctx = canvas.getContext('2d')
  const w = canvas.width / DPR
  const h = canvas.height / DPR

  ctx.clearRect(0, 0, canvas.width, canvas.height)
  ctx.save()
  ctx.scale(DPR, DPR)

  const cx = w / 2
  const cy = h / 2
  time += 0.016

  // Auto-rotate + momentum
  if (!isDragging) {
    rotation.y += autoRotateSpeed
    velocity.x *= 0.96
    velocity.y *= 0.96
    rotation.x += velocity.x
    rotation.y += velocity.y
  }

  const gc = getGlobeColors()

  // ── Light theme: drop shadow underneath ──
  if (gc.shadow) {
    ctx.globalAlpha = 0.15
    const shadowGrad = ctx.createRadialGradient(cx, cy + GLOBE_RADIUS * 0.95, 0, cx, cy + GLOBE_RADIUS * 0.95, GLOBE_RADIUS * 1.3)
    shadowGrad.addColorStop(0, 'rgba(0,0,0,0.25)')
    shadowGrad.addColorStop(0.5, 'rgba(0,0,0,0.08)')
    shadowGrad.addColorStop(1, 'transparent')
    ctx.fillStyle = shadowGrad
    ctx.beginPath()
    ctx.ellipse(cx, cy + GLOBE_RADIUS * 0.95, GLOBE_RADIUS * 1.3, GLOBE_RADIUS * 0.3, 0, 0, Math.PI * 2)
    ctx.fill()
    ctx.globalAlpha = 1
  }

  // ── Ambient glow ──
  const ambientGlow = ctx.createRadialGradient(cx, cy, GLOBE_RADIUS * 0.5, cx, cy, GLOBE_RADIUS * 1.6)
  ambientGlow.addColorStop(0, gc.ambientA)
  ambientGlow.addColorStop(0.5, gc.ambientB)
  ambientGlow.addColorStop(1, 'transparent')
  ctx.fillStyle = ambientGlow
  ctx.beginPath()
  ctx.arc(cx, cy, GLOBE_RADIUS * 1.6, 0, Math.PI * 2)
  ctx.fill()

  // ── Glass Sphere Surface ──
  // 1. Solid translucent fill
  ctx.globalAlpha = gc.fillAlpha
  ctx.fillStyle = gc.fillColor
  ctx.beginPath()
  ctx.arc(cx, cy, GLOBE_RADIUS * 0.98, 0, Math.PI * 2)
  ctx.fill()

  // 2. Rim lighting (brighter at edges like a glass ball)
  const rimGrad = ctx.createRadialGradient(cx, cy, GLOBE_RADIUS * 0.6, cx, cy, GLOBE_RADIUS * 1.02)
  rimGrad.addColorStop(0, 'transparent')
  rimGrad.addColorStop(0.85, gc.rimInner)
  rimGrad.addColorStop(1, gc.rimColor)
  ctx.globalAlpha = 1
  ctx.fillStyle = rimGrad
  ctx.beginPath()
  ctx.arc(cx, cy, GLOBE_RADIUS * 1.02, 0, Math.PI * 2)
  ctx.fill()

  // 3. Specular highlight (top-left glint)
  const specGrad = ctx.createRadialGradient(cx - GLOBE_RADIUS * 0.35, cy - GLOBE_RADIUS * 0.35, 0, cx - GLOBE_RADIUS * 0.35, cy - GLOBE_RADIUS * 0.35, GLOBE_RADIUS * 0.6)
  specGrad.addColorStop(0, gc.specColor)
  specGrad.addColorStop(1, 'transparent')
  ctx.globalAlpha = 1
  ctx.fillStyle = specGrad
  ctx.beginPath()
  ctx.arc(cx, cy, GLOBE_RADIUS * 0.98, 0, Math.PI * 2)
  ctx.fill()

  // 4. Latitude lines (horizontal rings on sphere)
  ctx.lineWidth = 0.5
  const latCount = 6
  for (let i = 1; i < latCount; i++) {
    const lat = (i / latCount) * Math.PI - Math.PI / 2
    const ringRadius = GLOBE_RADIUS * Math.cos(lat)
    const ringY = GLOBE_RADIUS * Math.sin(lat)

    ctx.beginPath()
    const segments = 60
    let started = false
    for (let s = 0; s <= segments; s++) {
      const lon = (s / segments) * Math.PI * 2
      const px = ringRadius * Math.cos(lon)
      const pz = ringRadius * Math.sin(lon)
      const r = rotatePoint(px, ringY, pz, rotation.x, rotation.y)
      if (r.z < -5) { started = false; continue }
      const p = project(r.x, r.y, r.z, cx, cy)
      const depth = (r.z + GLOBE_RADIUS) / (2 * GLOBE_RADIUS)
      ctx.globalAlpha = depth * gc.gridAlphaMultiplier
      ctx.strokeStyle = gc.gridLine
      if (!started) { ctx.moveTo(p.x, p.y); started = true }
      else ctx.lineTo(p.x, p.y)
    }
    ctx.stroke()
  }

  // 5. Longitude lines (vertical meridians)
  const lonCount = 8
  for (let i = 0; i < lonCount; i++) {
    const lon = (i / lonCount) * Math.PI * 2
    ctx.beginPath()
    let started = false
    const segments = 60
    for (let s = 0; s <= segments; s++) {
      const lat = (s / segments) * Math.PI - Math.PI / 2
      const ringRadius = GLOBE_RADIUS * Math.cos(lat)
      const py = GLOBE_RADIUS * Math.sin(lat)
      const px = ringRadius * Math.cos(lon)
      const pz = ringRadius * Math.sin(lon)
      const r = rotatePoint(px, py, pz, rotation.x, rotation.y)
      if (r.z < -5) { started = false; continue }
      const p = project(r.x, r.y, r.z, cx, cy)
      const depth = (r.z + GLOBE_RADIUS) / (2 * GLOBE_RADIUS)
      ctx.globalAlpha = depth * gc.lonAlphaMultiplier
      ctx.strokeStyle = gc.gridLine
      if (!started) { ctx.moveTo(p.x, p.y); started = true }
      else ctx.lineTo(p.x, p.y)
    }
    ctx.stroke()
  }

  // 6. Outer ring border
  ctx.globalAlpha = gc.borderAlpha
  ctx.strokeStyle = gc.borderColor
  ctx.lineWidth = 1
  ctx.beginPath()
  ctx.arc(cx, cy, GLOBE_RADIUS * 1.0, 0, Math.PI * 2)
  ctx.stroke()

  // ── Mesh dots (the "surface") ──
  for (const pt of meshDots) {
    const r = rotatePoint(pt.x, pt.y, pt.z, rotation.x, rotation.y)
    if (r.z < -10) continue
    const p = project(r.x, r.y, r.z, cx, cy)
    const depth = (r.z + GLOBE_RADIUS) / (2 * GLOBE_RADIUS)
    ctx.globalAlpha = pt.alpha * depth * gc.meshAlpha
    ctx.fillStyle = gc.meshDot
    ctx.beginPath()
    ctx.arc(p.x, p.y, pt.size * p.scale * 0.5, 0, Math.PI * 2)
    ctx.fill()
  }

  // ── Connection lines between nearby icons ──
  const projectedIcons = iconNodes.map((node, i) => {
    const r = rotatePoint(node.x, node.y, node.z, rotation.x, rotation.y)
    const p = project(r.x, r.y, r.z, cx, cy)
    return { ...node, px: p.x, py: p.y, rz: r.z, pScale: p.scale, idx: i }
  }).sort((a, b) => a.rz - b.rz)

  // Draw connection lines (subtle)
  ctx.lineWidth = 0.4
  for (let i = 0; i < projectedIcons.length; i++) {
    for (let j = i + 1; j < projectedIcons.length; j++) {
      const a = projectedIcons[i], b = projectedIcons[j]
      if (a.category !== b.category) continue
      if (a.rz < -30 && b.rz < -30) continue
      const dx = a.px - b.px, dy = a.py - b.py
      const screenDist = Math.sqrt(dx * dx + dy * dy)
      if (screenDist > 80) continue
      const avgDepth = ((a.rz + b.rz) / 2 + GLOBE_RADIUS) / (2 * GLOBE_RADIUS)
      ctx.globalAlpha = Math.max(0, avgDepth * 0.12)
      ctx.strokeStyle = a.color
      ctx.beginPath()
      ctx.moveTo(a.px, a.py)
      ctx.lineTo(b.px, b.py)
      ctx.stroke()
    }
  }

  // ── Icon nodes (depth-sorted) ──
  for (const node of projectedIcons) {
    if (node.rz < -40) continue
    const depth = (node.rz + GLOBE_RADIUS) / (2 * GLOBE_RADIUS)
    const pulse = 1 + Math.sin(time * 3 + node.pulsePhase) * 0.15
    const sizeScale = GLOBE_RADIUS / BASE_RADIUS
    const iconSize = 18 * node.pScale * pulse * sizeScale
    const alpha = Math.max(0.05, depth)

    // Glow halo behind icon
    ctx.globalAlpha = alpha * gc.glowAlpha
    const glow = ctx.createRadialGradient(node.px, node.py, 0, node.px, node.py, iconSize * 2)
    glow.addColorStop(0, node.color + '44')
    glow.addColorStop(1, 'transparent')
    ctx.fillStyle = glow
    ctx.beginPath()
    ctx.arc(node.px, node.py, iconSize * 2, 0, Math.PI * 2)
    ctx.fill()

    // Draw actual icon image
    if (node.img) {
      ctx.globalAlpha = alpha * gc.iconAlpha
      const s = iconSize
      ctx.drawImage(node.img, node.px - s / 2, node.py - s / 2, s, s)
    } else {
      // Fallback: colored dot
      ctx.globalAlpha = alpha * 0.7
      ctx.fillStyle = node.color
      ctx.beginPath()
      ctx.arc(node.px, node.py, iconSize * 0.35, 0, Math.PI * 2)
      ctx.fill()
    }
  }

  ctx.globalAlpha = 1
  ctx.restore()
  animationFrame = requestAnimationFrame(render)
}

// ── Mouse / Touch controls ──
function handleDown(x, y) {
  isDragging = true
  lastMouse = { x, y }
}
function handleMove(x, y) {
  if (!isDragging) return
  const dx = x - lastMouse.x
  const dy = y - lastMouse.y
  velocity.x = -dy * 0.004
  velocity.y = dx * 0.004
  rotation.x += velocity.x
  rotation.y += velocity.y
  lastMouse = { x, y }
}
function handleUp() { isDragging = false }

function onMouseDown(e) { handleDown(e.clientX, e.clientY) }
function onMouseMove(e) { handleMove(e.clientX, e.clientY) }
function onMouseUp() { handleUp() }
function onTouchStart(e) { const t = e.touches[0]; handleDown(t.clientX, t.clientY) }
function onTouchMove(e) { e.preventDefault(); const t = e.touches[0]; handleMove(t.clientX, t.clientY) }
function onTouchEnd() { handleUp() }

watch(skills, () => { buildIcons() }, { deep: true })

onMounted(() => {
  fetchSkills().then(async () => {
    await nextTick()
    requestAnimationFrame(() => {
      gsap.from(".skill-card", { opacity: 0, y: 20, duration: 0.6, stagger: 0.05, ease: "power2.out" })
    })
    init()
    await buildIcons()
    const canvas = canvasRef.value
    if (canvas) {
      const size = 340
      canvas.width = size * DPR
      canvas.height = size * DPR
      canvas.style.width = size + 'px'
      canvas.style.height = size + 'px'
      render()
    }
  })
})

onUnmounted(() => { if (animationFrame) cancelAnimationFrame(animationFrame) })
</script>

<template>
  <section id="skills" class="font-mono section-compact relative overflow-hidden">
    <div class="container relative z-10">
      <div class="flex justify-between items-center section-label-gap">
        <h2 class="text-[11px] uppercase tracking-[0.12em] text-muted font-medium">Expertise</h2>
        <button 
          v-if="auth.isLoggedIn"
          @click="isEditing = !isEditing"
          class="flex items-center gap-2 text-[11px] uppercase tracking-widest px-4 py-1.5 border border-theme rounded-[4px] hover:text-primary transition-all text-muted"
        >
          <i :class="isEditing ? 'fa-solid fa-check-double' : 'fa-solid fa-pen-nib'"></i>
          {{ isEditing ? 'Finish' : 'Edit' }}
        </button>
      </div>

      <!-- Skill Grid -->
      <div v-for="(group, groupIndex) in groupedSkills" :key="group.name" class="mb-10 last:mb-0">
        <div :class="['flex items-center gap-3 mb-4', `label-${groupIndex}`]">
          <h3 class="text-[12px] uppercase tracking-wider text-muted flex-none">{{ group.name }}</h3>
          <div class="h-[1px] bg-theme/10 flex-1"></div>
        </div>

        <div class="grid grid-cols-[repeat(auto-fill,minmax(150px,1fr))] gap-2">
          <div 
            v-for="skill in group.skills" 
            :key="skill.id"
            class="skill-card bg-theme-card border border-theme rounded-[6px] p-3.5 flex flex-col gap-1 cursor-default relative group min-h-[72px] items-start"
            @click="isEditing && !editingSkillId ? startEditSkill(skill) : null"
          >
            <button 
              v-if="isEditing && !editingSkillId"
              @click.stop="handleDeleteSkill(skill.id)"
              class="absolute -top-2 -right-2 w-6 h-6 text-muted hover:text-red-500 transition-colors flex items-center justify-center bg-bg border border-theme rounded-full z-20 shadow-lg"
              title="Delete"
            ><i class="fa-solid fa-trash-can text-[10px]"></i></button>

                <template v-if="editingSkillId === skill.id">
                  <div class="flex flex-col gap-2 w-full">
                    <input v-model="editSkillData.name" class="bg-theme/10 border border-theme text-[12px] px-2 py-1 rounded w-full text-theme focus:outline-none" />
                    <input v-model="editSkillData.subtitle" class="bg-theme/10 border border-theme text-[11px] px-2 py-1 rounded w-full text-muted focus:outline-none" />
                    <div class="flex items-center gap-2 relative">
                      <input v-model="editSkillData.icon" placeholder="Icon Slug" class="bg-theme/10 border border-theme text-[10px] px-2 py-1 pr-6 rounded w-full text-muted/60 focus:outline-none" />
                      <iconify-icon v-if="editSkillData.icon" :icon="editSkillData.icon" class="absolute right-1 text-[12px]"></iconify-icon>
                    </div>
                    <div class="flex gap-2 mt-1">
                      <button @click.stop="handleUpdateSkill" class="text-[10px] uppercase font-bold text-primary hover:opacity-80"><i class="fa-solid fa-check"></i></button>
                      <button @click.stop="cancelEditSkill" class="text-[10px] uppercase font-bold text-muted hover:opacity-80"><i class="fa-solid fa-xmark"></i></button>
                    </div>
                  </div>
                </template>
            <template v-else>
              <div class="flex items-center gap-2.5">
                <div 
                  v-if="getSkillIcon(skill)"
                  class="w-[30px] h-[30px] flex-none bg-white rounded-full flex items-center justify-center shadow-sm border border-black/5"
                >
                  <iconify-icon 
                    :icon="getSkillIcon(skill)" 
                    class="text-[15.5px]"
                  ></iconify-icon>
                </div>
                <span 
                  v-else 
                  class="w-1.5 h-1.5 rounded-full flex-none" 
                  :style="{ backgroundColor: group.color }"
                ></span>
                <span class="text-[13px] text-theme leading-tight font-medium">{{ skill.name }}</span>
              </div>
              <span class="text-[11px] text-muted font-normal pl-[26px] leading-snug">{{ skill.subtitle }}</span>
              
              <div v-if="isEditing" class="absolute inset-0 bg-primary/5 opacity-0 group-hover:opacity-100 flex items-center justify-center pointer-events-none transition-opacity">
                <span class="text-[10px] uppercase font-bold text-primary">Click to Edit</span>
              </div>
            </template>
          </div>
        </div>

        <div v-if="isEditing" class="mt-4 p-5 border border-dashed border-theme rounded-[6px] bg-theme-card flex flex-col gap-4">
          <div class="flex flex-wrap gap-3 items-center">
            <input v-model="newSkill.name" placeholder="Name (e.g. Vue 3)" class="flex-1 min-w-[100px] bg-theme/5 border border-theme text-[12px] px-3 py-2 rounded-[4px] focus:outline-none focus:border-primary text-theme" />
            <input v-model="newSkill.subtitle" placeholder="Subtitle" class="flex-1 min-w-[120px] bg-theme/5 border border-theme text-[12px] px-3 py-2 rounded-[4px] focus:outline-none focus:border-primary text-theme" />
            <div class="flex items-center gap-2 flex-1 min-w-[160px] relative group">
              <input v-model="newSkill.icon" placeholder="Icon (e.g. logos:vue)" class="w-full bg-theme/5 border border-theme text-[12px] px-3 py-2 rounded-[4px] focus:outline-none focus:border-primary text-theme" />
              <div class="absolute right-3 top-1/2 -translate-y-1/2">
                <iconify-icon v-if="newSkill.icon" :icon="newSkill.icon" class="text-[16px]"></iconify-icon>
              </div>
            </div>
            <button @click="handleAddSkill(group.name)" class="bg-primary text-[#0a0a0a] px-5 py-2 rounded-[4px] text-[11px] font-bold hover:opacity-90 transition-all uppercase tracking-widest">Add Skill</button>
          </div>
          
          <!-- Quick Suggestions -->
          <div class="flex flex-wrap gap-2 pt-2 border-t border-theme/5">
            <span class="text-[9px] uppercase tracking-widest text-muted/60 mr-2 py-1">Quick Add:</span>
            <button 
              v-for="sug in ['logos:vue', 'logos:react', 'logos:nodejs-icon', 'logos:flask', 'logos:python', 'logos:tailwindcss-icon', 'logos:docker-icon', 'logos:postgresql']"
              :key="sug"
              @click="newSkill.icon = sug"
              class="text-[10px] bg-theme/5 border border-theme/10 hover:border-primary/50 px-2 py-1 rounded-[4px] transition-all flex items-center gap-1.5"
            >
              <iconify-icon :icon="sug" class="text-[12px]"></iconify-icon>
              {{ sug.split(':')[1].split('-')[0] }}
            </button>
          </div>
        </div>
      </div>

      <!-- Canvas Icon Globe -->
      <div class="mt-32 mb-12 flex flex-col items-center">
        <div class="flex items-center gap-3 mb-8">
          <h3 class="text-[11px] uppercase tracking-[0.2em] text-muted font-bold">Skill Sphere</h3>
          <button 
            @click="shrinkGlobe"
            class="w-6 h-6 rounded-full border border-theme flex items-center justify-center text-muted hover:text-primary hover:border-primary transition-all text-[13px] font-bold leading-none"
            title="Shrink"
          >
            −
          </button>
          <button 
            @click="growGlobe"
            class="w-6 h-6 rounded-full border border-theme flex items-center justify-center text-muted hover:text-primary hover:border-primary transition-all text-[13px] font-bold leading-none"
            title="Expand"
          >
            +
          </button>
        </div>
        
        <div class="relative globe-wrapper" :class="{ 'globe-expanded': isExpanded }">
          <canvas 
            ref="canvasRef"
            class="cursor-grab active:cursor-grabbing transition-shadow duration-500"
            @mousedown="onMouseDown"
            @mousemove="onMouseMove"
            @mouseup="onMouseUp"
            @mouseleave="onMouseUp"
            @touchstart.passive="onTouchStart"
            @touchmove="onTouchMove"
            @touchend="onTouchEnd"
          ></canvas>

          <div class="flex justify-center gap-6 mt-6">
            <div v-for="cat in categories" :key="cat.name" class="flex items-center gap-2">
              <div class="w-2 h-2 rounded-full" :style="{ backgroundColor: cat.color }"></div>
              <span class="text-[9px] uppercase tracking-widest text-muted">{{ cat.name }}</span>
            </div>
          </div>

          <p class="text-[9px] text-muted/30 font-mono tracking-widest uppercase text-center mt-3">Drag to explore</p>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.skill-card {
  transition: border-color 0.2s ease;
}

.globe-wrapper {
  transition: all 0.8s cubic-bezier(0.16, 1, 0.3, 1);
}
</style>
