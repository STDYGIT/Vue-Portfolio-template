<script setup>
import { ref } from 'vue'
import { auth } from '../store'

const emit = defineEmits(['close'])

const username = ref('')
const password = ref('')
const error = ref('')
const isLoading = ref(false)

const handleLogin = async () => {
  isLoading.value = true
  error.value = ''
  
  try {
    const res = await fetch('/api/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username: username.value, password: password.value })
    })
    
    const data = await res.json()
    
    if (res.ok) {
      auth.login(data.user)
      emit('close')
    } else {
      error.value = data.error || 'Login failed'
    }
  } catch (err) {
    error.value = 'Failed to connect to server'
  } finally {
    isLoading.value = false
  }
}

const handleFingerprintLogin = async () => {
  isLoading.value = true
  error.value = ''
  
  try {
    const optionsRes = await fetch('/api/webauthn/login/options', { method: 'POST' })
    if (!optionsRes.ok) {
      const err = await optionsRes.json()
      throw new Error(err.error || "No passkeys registered")
    }
    const options = await optionsRes.json()
    
    // Base64URL to ArrayBuffer
    const buffer = (s) => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0))
    
    options.challenge = buffer(options.challenge)
    if (options.allowCredentials) {
      options.allowCredentials.forEach(c => c.id = buffer(c.id))
    }

    const assertion = await navigator.credentials.get({ publicKey: options })
    
    // ArrayBuffer to Base64URL
    const b64 = (ab) => btoa(String.fromCharCode(...new Uint8Array(ab))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=/g, '')

    const assertionJson = {
      id: assertion.id,
      rawId: b64(assertion.rawId),
      type: assertion.type,
      response: {
        authenticatorData: b64(assertion.response.authenticatorData),
        clientDataJSON: b64(assertion.response.clientDataJSON),
        signature: b64(assertion.response.signature),
        userHandle: assertion.response.userHandle ? b64(assertion.response.userHandle) : null
      }
    }

    const verifyRes = await fetch('/api/webauthn/login/verify', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(assertionJson)
    })
    
    const data = await verifyRes.json()
    
    if (verifyRes.ok) {
      auth.login(data.user)
      emit('close')
    } else {
      error.value = data.error || 'Fingerprint login failed'
    }
  } catch (err) {
    console.error(err)
    error.value = err.message
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div class="fixed inset-0 bg-[#0a0a0a]/80 backdrop-blur-sm z-[100] flex items-center justify-center p-6 font-mono">
    <div class="bg-[#0a0a0a] w-full max-w-sm rounded-[6px] p-8 border border-white/[0.07] shadow-2xl relative">
      <div class="flex justify-between items-center mb-8">
        <h2 class="text-[12px] font-bold text-[#f0f0f0] uppercase tracking-widest">Admin Access</h2>
        <button @click="$emit('close')" class="text-[#3f3f46] hover:text-[#f0f0f0]">
          <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
        </button>
      </div>

      <form @submit.prevent="handleLogin" class="space-y-4">
        <div>
          <label class="text-[10px] uppercase tracking-widest text-[#3f3f46] ml-1 block mb-2">Username</label>
          <input 
            v-model="username"
            type="text"
            required
            class="w-full bg-white/[0.03] border border-white/[0.08] rounded-[4px] px-4 py-3 text-[13px] text-[#f0f0f0] outline-none focus:border-[#7F77DD]/50"
          />
        </div>
        <div>
          <label class="text-[10px] uppercase tracking-widest text-[#3f3f46] ml-1 block mb-2">Password</label>
          <input 
            v-model="password"
            type="password"
            required
            class="w-full bg-white/[0.03] border border-white/[0.08] rounded-[4px] px-4 py-3 text-[13px] text-[#f0f0f0] outline-none focus:border-[#7F77DD]/50"
          />
        </div>

        <p v-if="error" class="text-red-500 text-[11px] mt-2">{{ error }}</p>

        <button 
          type="submit"
          :disabled="isLoading"
          class="w-full bg-[#7F77DD] text-[#0a0a0a] font-bold py-3 rounded-[4px] mt-4 hover:bg-[#534AB7] transition-all disabled:opacity-50"
        >
          {{ isLoading ? 'Connecting...' : 'Login' }}
        </button>

        <div class="relative py-4">
          <div class="absolute inset-0 flex items-center"><div class="w-full border-t border-white/[0.05]"></div></div>
          <div class="relative flex justify-center text-[10px] uppercase tracking-widest"><span class="bg-[#0a0a0a] px-2 text-[#3f3f46]">OR</span></div>
        </div>

        <button 
          @click.prevent="handleFingerprintLogin"
          :disabled="isLoading"
          type="button"
          class="w-full bg-white/[0.03] border border-white/[0.08] text-[#f0f0f0] py-3 rounded-[4px] flex items-center justify-center gap-3 hover:bg-white/[0.06] transition-all disabled:opacity-50"
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-primary"><path d="M2 12a10 10 0 0 1 10-10"></path><path d="M7 15a10 10 0 0 0 10-10"></path><path d="M2 20a10 10 0 0 1 10-10"></path><path d="M7 23a10 10 0 0 0 10-10"></path><path d="M12 23a10 10 0 0 0 10-10"></path></svg>
          <span class="text-[11px] font-bold uppercase tracking-widest">Login with Fingerprint</span>
        </button>
      </form>
    </div>
  </div>
</template>
