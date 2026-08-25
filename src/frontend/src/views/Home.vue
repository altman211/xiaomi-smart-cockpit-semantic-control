<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import CommandInput from '@/components/CommandInput.vue'
import ProcessLog from '@/components/ProcessLog.vue'
import TaskList from '@/components/TaskList.vue'
import TaskResultCard from '@/components/TaskResultCard.vue'
import VehicleConfig from '@/components/VehicleConfig.vue'
import { analyzeCommand, executeCommand, healthCheck } from '@/api/command'
import type {
  AnalyzeSuccessResponse,
  Confirmation,
  DeviceFault,
  ErrorResponse,
  ExecuteSuccessResponse,
  ExecuteSummary,
  ProcessLogEntry,
  Task,
  TaskResult,
  UserRole,
  VehicleState
} from '@/types'
import presetCases from '@/mock/preset-cases.json'

interface PresetCase {
  id: string
  name: string
  description: string
  command: string
  config: {
    user_role: UserRole
    vehicle_state: Partial<VehicleState>
    device_faults: DeviceFault[]
  }
}

interface VehicleConfigModel {
  user_role: UserRole
  vehicle_state: VehicleState
  device_faults: DeviceFault[]
}

const command = ref('把主驾车窗留条缝，再把空调调到22度')
const presetCaseList = ref<PresetCase[]>(presetCases as PresetCase[])

const vehicleConfig = reactive<VehicleConfigModel>({
  user_role: 'OWNER',
  vehicle_state: {
    speed_kmh: 30,
    current_climate_temperature: 24
  },
  device_faults: []
})

const tasks = ref<Task[]>([])
const requestId = ref('')
const results = ref<TaskResult[]>([])
const summary = ref<ExecuteSummary | null>(null)
const processLog = ref<ProcessLogEntry[]>([])
const confirmationChoices = ref<Record<string, boolean | null>>({})
const loading = ref(false)
const error = ref('')
const healthStatus = ref('')

const pendingConfirmationTasks = computed(() => tasks.value.filter((task) => task.decision === 'REQUIRE_CONFIRMATION'))
const allConfirmationsChosen = computed(() =>
  pendingConfirmationTasks.value.every((task) => confirmationChoices.value[task.task_id] !== null && confirmationChoices.value[task.task_id] !== undefined)
)
const canExecute = computed(() => tasks.value.length > 0 && pendingConfirmationTasks.value.length === 0)
const canSubmitConfirmations = computed(() => pendingConfirmationTasks.value.length > 0 && allConfirmationsChosen.value)

function resetExecutionState() {
  results.value = []
  summary.value = null
  processLog.value = []
  confirmationChoices.value = {}
}

function initConfirmationChoices(nextTasks: Task[]) {
  const choices: Record<string, boolean | null> = {}
  for (const task of nextTasks) {
    if (task.decision === 'REQUIRE_CONFIRMATION') {
      choices[task.task_id] = null
    }
  }
  confirmationChoices.value = choices
}

function loadPresetCase(preset: PresetCase) {
  command.value = preset.command
  vehicleConfig.user_role = preset.config.user_role
  const nextSpeed = Object.prototype.hasOwnProperty.call(preset.config.vehicle_state, 'speed_kmh')
    ? preset.config.vehicle_state.speed_kmh ?? null
    : 30
  vehicleConfig.vehicle_state = {
    speed_kmh: nextSpeed,
    current_climate_temperature: preset.config.vehicle_state.current_climate_temperature ?? 24
  }
  vehicleConfig.device_faults = [...preset.config.device_faults]
  resetExecutionState()
  tasks.value = []
  requestId.value = ''
}

function updateVehicleConfig(nextConfig: VehicleConfigModel) {
  vehicleConfig.user_role = nextConfig.user_role
  vehicleConfig.vehicle_state = { ...nextConfig.vehicle_state }
  vehicleConfig.device_faults = [...nextConfig.device_faults]
}

function getErrorMessage(response: ErrorResponse) {
  return response.message || response.error_code || '请求失败'
}

async function handleHealthCheck() {
  error.value = ''
  healthStatus.value = ''
  try {
    const response = await healthCheck()
    healthStatus.value = `服务端状态：${response.status}`
  } catch (err: any) {
    error.value = err.message || '健康检查失败'
  }
}

async function handleAnalyze(cmd: string) {
  loading.value = true
  error.value = ''
  healthStatus.value = ''
  tasks.value = []
  requestId.value = ''
  resetExecutionState()

  const response = await analyzeCommand({
    command: cmd || command.value,
    user_role: vehicleConfig.user_role,
    vehicle_state: {
      speed_kmh: vehicleConfig.vehicle_state.speed_kmh,
      current_climate_temperature: vehicleConfig.vehicle_state.current_climate_temperature
    },
    device_faults: vehicleConfig.device_faults
  })

  if ('error_code' in response) {
    error.value = getErrorMessage(response)
    loading.value = false
    return
  }

  const success = response as AnalyzeSuccessResponse
  requestId.value = success.request_id
  tasks.value = success.tasks
  initConfirmationChoices(success.tasks)
  loading.value = false
}

function chooseConfirmation(taskId: string, confirmed: boolean) {
  confirmationChoices.value = {
    ...confirmationChoices.value,
    [taskId]: confirmed
  }
}

async function submitExecute(confirmations: Confirmation[]) {
  loading.value = true
  error.value = ''

  const response = await executeCommand({
    request_id: requestId.value,
    confirmations,
    current_vehicle_state: {
      speed_kmh: vehicleConfig.vehicle_state.speed_kmh,
      current_climate_temperature: vehicleConfig.vehicle_state.current_climate_temperature
    }
  })

  if ('error_code' in response) {
    error.value = getErrorMessage(response)
    loading.value = false
    return
  }

  const success = response as ExecuteSuccessResponse
  results.value = success.results
  summary.value = success.summary
  processLog.value = success.process_log
  loading.value = false
}

async function executeWithoutConfirmations() {
  await submitExecute([])
}

async function submitConfirmations() {
  const confirmations = pendingConfirmationTasks.value.map((task) => ({
    task_id: task.task_id,
    confirmed: confirmationChoices.value[task.task_id] === true
  }))
  await submitExecute(confirmations)
}
</script>

<template>
  <div class="home">
    <header class="header">
      <h1>AI 智能座舱语音任务编排与安全确认系统</h1>
      <el-button size="small" @click="handleHealthCheck" :disabled="loading">检查服务端</el-button>
    </header>

    <main class="main">
      <section class="panel">
        <CommandInput v-model="command" @analyze="handleAnalyze" :disabled="loading" :loading="loading" />
        <VehicleConfig :model-value="vehicleConfig" @update:model-value="updateVehicleConfig" />

        <div class="preset-cases">
          <div class="section-title">预设案例</div>
          <div class="preset-list">
            <el-button v-for="preset in presetCaseList" :key="preset.id" size="small" @click="loadPresetCase(preset)" :disabled="loading">
              {{ preset.name }}
            </el-button>
          </div>
        </div>

        <el-alert v-if="healthStatus" :title="healthStatus" type="success" show-icon :closable="false" />
        <el-alert v-if="error" :title="error" type="error" show-icon :closable="false" />
      </section>

      <section class="panel">
        <div v-if="tasks.length > 0" class="section">
          <div class="section-title">结构化任务</div>
          <TaskList :tasks="tasks" :confirmation-choices="confirmationChoices" :loading="loading" @choose="chooseConfirmation" />

          <div class="execute-actions">
            <el-button v-if="canExecute" type="primary" :loading="loading" @click="executeWithoutConfirmations">执行任务</el-button>
            <el-button v-if="pendingConfirmationTasks.length > 0" type="primary" :disabled="!canSubmitConfirmations" :loading="loading" @click="submitConfirmations">
              提交确认并执行
            </el-button>
          </div>
        </div>

        <div v-if="results.length > 0" class="section">
          <div class="section-title">执行结果</div>
          <TaskResultCard v-for="result in results" :key="result.task_id" :result="result" />

          <div v-if="summary" class="summary">
            <span>总计: {{ summary.total }}</span>
            <span class="success">成功: {{ summary.success }}</span>
            <span class="rejected">拒绝: {{ summary.rejected }}</span>
            <span class="failed">失败: {{ summary.failed }}</span>
            <span>待确认: {{ summary.confirmation_required }}</span>
          </div>
        </div>

        <div v-if="processLog.length > 0" class="section">
          <div class="section-title">过程记录</div>
          <ProcessLog :log="processLog" />
        </div>
      </section>
    </main>
  </div>
</template>

<style scoped>
.home {
  min-height: 100vh;
  background: #f5f7fa;
}

.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  background: #1f6feb;
  color: white;
  padding: 18px 24px;
}

.header h1 {
  margin: 0;
  font-size: 22px;
  line-height: 1.3;
}

.main {
  display: grid;
  grid-template-columns: minmax(320px, 420px) minmax(0, 1fr);
  gap: 20px;
  padding: 20px;
  max-width: 1360px;
  margin: 0 auto;
}

.panel,
.section,
.preset-cases {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.panel,
.section,
.preset-cases {
  background: white;
  border: 1px solid #dcdfe6;
  border-radius: 8px;
  padding: 16px;
}

.section-title {
  font-weight: 600;
  color: #303133;
}

.preset-list,
.execute-actions,
.summary {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.summary {
  border-top: 1px solid #ebeef5;
  padding-top: 12px;
  font-size: 14px;
}

.success {
  color: #529b2e;
}

.rejected {
  color: #c45656;
}

.failed {
  color: #73767a;
}

@media (max-width: 900px) {
  .main {
    grid-template-columns: 1fr;
  }

  .header {
    align-items: flex-start;
    flex-direction: column;
  }
}
</style>
