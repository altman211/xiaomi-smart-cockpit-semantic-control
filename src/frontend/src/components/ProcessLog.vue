<script setup lang="ts">
import type { ProcessLogEntry } from '@/types'

defineProps<{
  log: ProcessLogEntry[]
}>()

function stepTitle(entry: ProcessLogEntry, index: number) {
  return String(entry.step || entry.message || `step-${index + 1}`)
}

function stepBody(entry: ProcessLogEntry) {
  const data = entry.data ?? Object.fromEntries(Object.entries(entry).filter(([key]) => key !== 'step' && key !== 'message'))
  if (data === undefined || data === null) {
    return ''
  }
  if (typeof data === 'string') {
    return data
  }
  return JSON.stringify(data, null, 2)
}
</script>

<template>
  <div class="process-log">
    <div v-if="log.length === 0" class="empty-state">暂无过程记录</div>
    <el-timeline v-else>
      <el-timeline-item v-for="(entry, index) in log" :key="index" :timestamp="stepTitle(entry, index)" placement="top">
        <pre class="log-body">{{ stepBody(entry) }}</pre>
      </el-timeline-item>
    </el-timeline>
  </div>
</template>

<style scoped>
.process-log {
  padding: 4px 0;
}

.empty-state {
  text-align: center;
  color: #909399;
  padding: 20px;
}

.log-body {
  margin: 0;
  max-height: 180px;
  overflow: auto;
  white-space: pre-wrap;
  word-break: break-word;
  font-size: 12px;
  line-height: 1.5;
  background: #f5f7fa;
  color: #303133;
  border-radius: 6px;
  padding: 10px;
}
</style>
