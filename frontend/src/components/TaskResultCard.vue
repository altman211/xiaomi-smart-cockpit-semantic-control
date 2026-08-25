<script setup lang="ts">
import type { TaskResult } from '@/types'
import { FINAL_STATUS_CONFIG } from '@/types'

defineProps<{
  result: TaskResult
}>()
</script>

<template>
  <div class="task-result-card">
    <div class="result-header">
      <span class="task-id">{{ result.task_id }}</span>
      <el-tag :type="FINAL_STATUS_CONFIG[result.final_status].type" size="small">
        {{ FINAL_STATUS_CONFIG[result.final_status].label }}
      </el-tag>
    </div>
    <div v-if="result.matched_rule" class="matched-rule">{{ result.matched_rule }}</div>
    <div class="result-reason">{{ result.reason }}</div>
  </div>
</template>

<style scoped>
.task-result-card {
  border: 1px solid #dcdfe6;
  border-radius: 8px;
  padding: 12px;
  background: #fff;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.task-id,
.matched-rule {
  font-size: 12px;
  color: #909399;
}

.matched-rule {
  margin-bottom: 6px;
  font-family: ui-monospace, Consolas, monospace;
}

.result-reason {
  font-size: 14px;
  color: #606266;
}
</style>
