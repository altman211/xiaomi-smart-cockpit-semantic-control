<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  modelValue?: string
  disabled?: boolean
  loading?: boolean
}>()

const emit = defineEmits<{
  'update:modelValue': [value: string]
  analyze: [command: string]
}>()

const command = computed({
  get: () => props.modelValue ?? '',
  set: (val) => emit('update:modelValue', val)
})

const handleAnalyze = () => {
  if (!command.value.trim()) {
    return
  }
  emit('analyze', command.value.trim())
}
</script>

<template>
  <div class="command-input">
    <div class="input-header">
      <label>自然语言指令</label>
    </div>
    <el-input
      v-model="command"
      type="textarea"
      :rows="3"
      placeholder="请输入座舱控制指令，例如：把主驾车窗打开10%，座椅加热调到2档"
      :disabled="disabled"
    />
    <div v-if="!command.trim() && !disabled" class="error-message">请输入指令</div>
    <el-button
      type="primary"
      :disabled="disabled"
      :loading="loading"
      @click="handleAnalyze"
    >
      分析指令
    </el-button>
  </div>
</template>

<style scoped>
.command-input {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.input-header {
  font-weight: 500;
  color: #303133;
}

.error-message {
  color: #f56c6c;
  font-size: 12px;
}
</style>
