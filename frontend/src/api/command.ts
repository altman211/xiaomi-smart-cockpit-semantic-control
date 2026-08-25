import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
})

export function healthCheck() {
  return api.get('/health')
}

export function analyzeCommand(payload: unknown) {
  return api.post('/api/command/analyze', payload)
}

export function executeCommand(payload: unknown) {
  return api.post('/api/command/execute', payload)
}
