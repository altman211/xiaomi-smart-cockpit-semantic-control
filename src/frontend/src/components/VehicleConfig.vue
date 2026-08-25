<script setup lang="ts">
import { computed } from 'vue'
import type { DeviceFault, UserRole, VehicleState } from '@/types'
import { USER_ROLE_LABELS } from '@/types'

interface VehicleConfigModel {
  user_role: UserRole
  vehicle_state: VehicleState
  device_faults: DeviceFault[]
}

const props = defineProps<{
  modelValue: VehicleConfigModel
}>()

const emit = defineEmits<{
  'update:modelValue': [value: VehicleConfigModel]
}>()

const userRole = computed({
  get: () => props.modelValue.user_role,
  set: (value) => emit('update:modelValue', { ...props.modelValue, user_role: value })
})

const speedAvailable = computed({
  get: () => props.modelValue.vehicle_state.speed_kmh !== null,
  set: (available) => {
    emit('update:modelValue', {
      ...props.modelValue,
      vehicle_state: {
        ...props.modelValue.vehicle_state,
        speed_kmh: available ? 30 : null
      }
    })
  }
})

const speedKmh = computed({
  get: () => props.modelValue.vehicle_state.speed_kmh ?? 0,
  set: (value) => {
    emit('update:modelValue', {
      ...props.modelValue,
      vehicle_state: {
        ...props.modelValue.vehicle_state,
        speed_kmh: Number(value)
      }
    })
  }
})

const climateTemp = computed({
  get: () => props.modelValue.vehicle_state.current_climate_temperature ?? 24,
  set: (value) => {
    emit('update:modelValue', {
      ...props.modelValue,
      vehicle_state: {
        ...props.modelValue.vehicle_state,
        current_climate_temperature: Number(value)
      }
    })
  }
})

const deviceFaults = computed({
  get: () => props.modelValue.device_faults,
  set: (value) => emit('update:modelValue', { ...props.modelValue, device_faults: value })
})

const faultOptions: Array<{ value: DeviceFault; label: string }> = [
  { value: 'DRIVER_WINDOW', label: '主驾车窗故障' },
  { value: 'SEAT_HEATER', label: '座椅加热故障' },
  { value: 'CLIMATE', label: '空调故障' }
]

function toggleDeviceFault(value: DeviceFault, checked: boolean) {
  const next = checked
    ? Array.from(new Set([...deviceFaults.value, value]))
    : deviceFaults.value.filter((item) => item !== value)
  deviceFaults.value = next
}
</script>

<template>
  <div class="vehicle-config">
    <div class="config-item">
      <label>用户身份</label>
      <el-select v-model="userRole" placeholder="选择用户身份">
        <el-option
          v-for="(label, value) in USER_ROLE_LABELS"
          :key="value"
          :label="label"
          :value="value"
        />
      </el-select>
    </div>

    <div class="config-item">
      <el-checkbox v-model="speedAvailable">车速数据可用</el-checkbox>
      <label>车速 (km/h)</label>
      <el-input-number v-model="speedKmh" :min="0" :max="200" :step="5" :disabled="!speedAvailable" />
    </div>

    <div class="config-item">
      <label>当前空调温度 (°C)</label>
      <el-input-number v-model="climateTemp" :min="16" :max="30" :step="1" />
    </div>

    <div class="config-item">
      <label>设备故障</label>
      <div class="fault-options">
        <el-checkbox
          v-for="option in faultOptions"
          :key="option.value"
          :model-value="deviceFaults.includes(option.value)"
          @change="(checked: boolean) => toggleDeviceFault(option.value, checked)"
        >
          {{ option.label }}
        </el-checkbox>
      </div>
    </div>
  </div>
</template>

<style scoped>
.vehicle-config {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.config-item {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 8px;
}

.config-item label {
  font-weight: 500;
  color: #303133;
}

.fault-options {
  display: flex;
  flex-wrap: wrap;
  gap: 12px 24px;
}
</style>
