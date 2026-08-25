<script setup lang="ts">
import { ref } from 'vue'
import { analyzeCommand, executeCommand, healthCheck } from './api/command'
import analyzeMock from './mocks/analyze-success.json'
import executeMock from './mocks/execute-success.json'

const command = ref('把主驾车窗留条缝，再把空调调到22度')
const userRole = ref('OWNER')
const speed = ref(30)
const faults = ref<string[]>([])
const requestId = ref('')
const analyzeResult = ref<any>(analyzeMock)
const finalResult = ref<any>(executeMock)
const error = ref('')

async function checkHealth() {
  try {
    const response = await healthCheck()
    error.value = `服务端状态：${response.data.status}`
  } catch (err: any) {
    error.value = err.message
  }
}

async function analyze() {
  error.value = ''
  try {
    const response = await analyzeCommand({
      command: command.value,
      user_role: userRole.value,
      vehicle_state: { speed_kmh: Number(speed.value) },
      device_faults: faults.value
    })
    analyzeResult.value = response.data
    requestId.value = response.data.request_id
  } catch (err: any) {
    error.value = err.response?.data?.detail?.message || err.message
  }
}

async function execute(confirmed: boolean) {
  error.value = ''
  try {
    const confirmations = analyzeResult.value.decisions
      .filter((item: any) => item.decision === 'REQUIRE_CONFIRMATION')
      .map((item: any) => ({ task_id: item.task_id, confirmed }))
    const response = await executeCommand({
      request_id: requestId.value,
      confirmations,
      current_vehicle_state: { speed_kmh: Number(speed.value) }
    })
    finalResult.value = response.data
  } catch (err: any) {
    error.value = err.response?.data?.detail?.message || err.message
  }
}
</script>

<template>
  <main>
    <h1>AI 座舱 MVP</h1>
    <label>
      指令
      <textarea v-model="command" />
    </label>
    <label>
      用户身份
      <select v-model="userRole">
        <option>OWNER</option>
        <option>AUTHORIZED_USER</option>
        <option>TEMPORARY_GUEST</option>
      </select>
    </label>
    <label>
      车速 km/h
      <input v-model="speed" type="number" />
    </label>
    <fieldset>
      <legend>设备故障</legend>
      <label><input v-model="faults" type="checkbox" value="DRIVER_WINDOW" /> DRIVER_WINDOW</label>
      <label><input v-model="faults" type="checkbox" value="SEAT_HEATER" /> SEAT_HEATER</label>
      <label><input v-model="faults" type="checkbox" value="CLIMATE" /> CLIMATE</label>
    </fieldset>
    <button @click="checkHealth">检查服务端</button>
    <button @click="analyze">分析</button>
    <button @click="execute(true)">确认并执行</button>
    <button @click="execute(false)">取消确认</button>
    <p v-if="error">{{ error }}</p>
    <section>
      <h2>分析结果</h2>
      <pre>{{ analyzeResult }}</pre>
    </section>
    <section>
      <h2>最终结果</h2>
      <pre>{{ finalResult }}</pre>
    </section>
  </main>
</template>

<style>
body { font-family: Arial, sans-serif; margin: 0; }
main { max-width: 960px; margin: 0 auto; padding: 24px; display: grid; gap: 12px; }
textarea { min-height: 84px; }
label, fieldset { display: grid; gap: 6px; }
button { width: fit-content; padding: 8px 12px; }
pre { padding: 12px; background: #f4f4f4; overflow: auto; }
</style>
