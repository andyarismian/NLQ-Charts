<template>
  <div class="d-flex mb-3" :class="isUser ? 'justify-content-end' : 'justify-content-start'">
    <div 
      class="p-3 rounded-3" 
      :class="isUser ? 'bg-primary text-white' : 'bg-light text-dark border'"
      style="max-width: 80%;"
    >
      <div v-if="message.type === 'text'">
        {{ message.content }}
      </div>
      
      <div v-else-if="message.type === 'mixed' || message.type === 'chart'">
        <p v-if="message.content" class="mb-2">{{ message.content }}</p>
        <div v-if="message.data" class="mt-2 bg-white p-2 rounded text-dark">
           <ChartRenderer 
              :type="message.chartType || 'bar'" 
              :data="message.data" 
              :options="message.options" 
           />
        </div>
      </div>
      
      <div v-else-if="message.type === 'table'">
        <p v-if="message.content" class="mb-2">{{ message.content }}</p>
        <div v-if="message.tableData" class="mt-2 table-responsive">
          <table class="table table-sm table-striped table-hover">
            <thead class="table-dark">
              <tr>
                <th v-for="col in message.columns" :key="col">{{ col }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(row, idx) in message.tableData" :key="idx">
                <td v-for="col in message.columns" :key="col">{{ row[col] }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
      
      <div class="text-end mt-1" style="font-size: 0.75rem; opacity: 0.7;">
        {{ formatTime(message.timestamp) }}
      </div>
    </div>
  </div>
</template>

<script setup>
import ChartRenderer from './ChartRenderer.vue'

const props = defineProps({
  message: {
    type: Object,
    required: true
  }
})

const isUser = props.message.role === 'user'

function formatTime(timestamp) {
  if (!timestamp) return ''
  return new Date(timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}
</script>
