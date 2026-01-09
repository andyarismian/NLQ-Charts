<template>
  <div class="container-fluid vh-100 d-flex flex-column bg-white">
    <!-- Header -->
    <div class="row border-bottom p-3 bg-light shadow-sm">
      <div class="col">
        <h5 class="m-0 text-primary fw-bold">Vue + FastAPI Assistant</h5>
      </div>
    </div>

    <!-- Chat Area -->
    <div class="row flex-grow-1 overflow-auto p-4" ref="chatWindow">
      <div class="col-12 col-md-8 offset-md-2 col-lg-6 offset-lg-3">
        <MessageBubble 
          v-for="(msg, index) in messages" 
          :key="index" 
          :message="msg" 
        />
        <div v-if="isLoading" class="text-center text-muted my-3">
          <div class="spinner-border spinner-border-sm" role="status"></div>
          Thinking...
        </div>
      </div>
    </div>

    <!-- Input Area -->
    <div class="row border-top p-3 bg-light">
      <div class="col-12 col-md-8 offset-md-2 col-lg-6 offset-lg-3">
        <div class="input-group">
          <input 
            type="text" 
            class="form-control" 
            placeholder="Type your message or click microphone..." 
            v-model="userInput" 
            @keyup.enter="sendMessage"
            :disabled="isLoading"
          >
          <button 
            class="btn" 
            :class="isListening ? 'btn-danger' : 'btn-outline-secondary'"
            type="button" 
            @click="toggleVoiceInput"
            :disabled="isLoading"
            :title="isListening ? 'Stop listening' : 'Start voice input'"
          >
            <span v-if="isListening">🎤 Listening...</span>
            <span v-else>🎤</span>
          </button>
          <button 
            class="btn btn-primary" 
            type="button" 
            @click="sendMessage"
            :disabled="isLoading || !userInput.trim()"
          >
            Send
          </button>
        </div>
        <small v-if="!speechSupported" class="text-danger d-block mt-1">
          Voice input is not supported in your browser.
        </small>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, onUpdated, onMounted, onBeforeUnmount } from 'vue'
import axios from 'axios'
import MessageBubble from './MessageBubble.vue'

const userInput = ref('')
const messages = ref([
  { 
    role: 'system', 
    type: 'text', 
    content: 'Hello! I can analyze your data. Ask me anything.', 
    timestamp: new Date() 
  }
])
const isLoading = ref(false)
const isListening = ref(false)
const speechSupported = ref(true)
const chatWindow = ref(null)
let recognition = null

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

function scrollToBottom() {
  if (chatWindow.value) {
    chatWindow.value.scrollTop = chatWindow.value.scrollHeight
  }
}

onUpdated(() => {
  scrollToBottom()
})

onMounted(() => {
  initSpeechRecognition()
})

onBeforeUnmount(() => {
  if (recognition) {
    recognition.stop()
  }
})

function initSpeechRecognition() {
  // Check if browser supports speech recognition
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
  
  if (!SpeechRecognition) {
    speechSupported.value = false
    return
  }

  recognition = new SpeechRecognition()
  recognition.continuous = true  // Keep listening
  recognition.interimResults = true  // Show interim results
  recognition.lang = 'id-ID' // Indonesian language, change to 'en-US' for English
  recognition.maxAlternatives = 1

  recognition.onstart = () => {
    isListening.value = true
    console.log('Speech recognition started')
  }

  recognition.onresult = (event) => {
    console.log('Speech recognition result received')
    let transcript = ''
    
    // Get all results including interim
    for (let i = event.resultIndex; i < event.results.length; i++) {
      const result = event.results[i]
      if (result.isFinal) {
        transcript += result[0].transcript
      } else {
        // Show interim results in the input field
        userInput.value = result[0].transcript
      }
    }
    
    // If we have a final result, use it
    if (transcript) {
      userInput.value = transcript
      recognition.stop()
    }
  }

  recognition.onerror = (event) => {
    console.error('Speech recognition error:', event.error)
    isListening.value = false
    
    if (event.error === 'no-speech') {
      messages.value.push({
        role: 'system',
        type: 'text',
        content: 'Tidak ada suara terdeteksi. Pastikan microphone aktif dan coba lagi.',
        timestamp: new Date()
      })
    } else if (event.error === 'audio-capture') {
      messages.value.push({
        role: 'system',
        type: 'text',
        content: 'Tidak dapat mengakses microphone. Pastikan izin microphone sudah diberikan.',
        timestamp: new Date()
      })
    } else if (event.error === 'not-allowed') {
      messages.value.push({
        role: 'system',
        type: 'text',
        content: 'Izin microphone ditolak. Silakan berikan izin di pengaturan browser.',
        timestamp: new Date()
      })
    }
  }

  recognition.onend = () => {
    console.log('Speech recognition ended')
    isListening.value = false
  }

  recognition.onspeechstart = () => {
    console.log('Speech detected')
  }

  recognition.onspeechend = () => {
    console.log('Speech ended')
  }
}

function toggleVoiceInput() {
  if (!recognition) {
    return
  }

  if (isListening.value) {
    recognition.stop()
  } else {
    try {
      recognition.start()
    } catch (error) {
      console.error('Error starting recognition:', error)
    }
  }
}

async function sendMessage() {
  const text = userInput.value.trim()
  if (!text) return

  // Add user message
  messages.value.push({
    role: 'user',
    type: 'text',
    content: text,
    timestamp: new Date()
  })

  userInput.value = ''
  isLoading.value = true
  await nextTick(() => scrollToBottom())

  try {
    // Call Backend
    if(text == 'hello') {
      messages.value.push({
        role: 'assistant',
        type: 'text',
        content: 'Hello! I can analyze your data. Ask me anything.',
        timestamp: new Date()
      })
      return
    }

    const response = await axios.post(`${API_URL}/api/chat`, {
       message: text
    })
    
    // Add bot response
    if (response.data) {
       messages.value.push({
         role: 'assistant',
         ...response.data,
         timestamp: new Date()
       })
    }
  } catch (error) {
    console.error(error)
    messages.value.push({
      role: 'assistant',
      type: 'text',
      content: 'Sorry, I encountered an error connecting to the server.',
      timestamp: new Date()
    })
  } finally {
    isLoading.value = false
    await nextTick(() => scrollToBottom())
  }
}
</script>

<style scoped>
/* Custom scrollbar if needed */
</style>
