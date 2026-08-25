<script setup lang="ts">
import type { Task } from '@/types'
import { ACTION_LABELS, DECISION_CONFIG, TARGET_LABELS, UNIT_LABELS } from '@/types'

defineProps<{
  tasks: Task[]
  confirmationChoices: Record<string, boolean | null>
  loading?: boolean
}>()

const emit = defineEmits<{
  choose: [taskId: string, confirmed: boolean]
}>()

function formatValue(task: Task) {
  if (task.value === null || task.unit === 'NONE') {
    return ''
  }
  return `${task.value}${UNIT_LABELS[task.unit]}`
}

function isChosen(choices: Record<string, boolean | null>, taskId: string, value: boolean) {
  return choices[taskId] === value
}
</script>

<template>
  <div class="task-list">
    <div v-if="tasks.length === 0" class="empty-state">暂无任务</div>
    <div
      v-for="task in tasks"
      v-else
      :key="task.task_id"
      class="task-card"
      :class="{
        'task-ambiguous': task.ambiguous,
        'task-conflict': task.conflict
      }"
    >
      <div class="task-header">
        <span class="task-id">{{ task.task_id }}</span>
        <el-tag :type="DECISION_CONFIG[task.decision].type" size="small">
          {{ DECISION_CONFIG[task.decision].label }}
        </el-tag>
      </div>

      <div class="task-body">
        <strong>{{ TARGET_LABELS[task.target] }}</strong>
        <span>{{ ACTION_LABELS[task.action] }} {{ formatValue(task) }}</span>
        <span v-if="task.ambiguous" class="task-badge ambiguous">模糊表达</span>
        <span v-if="task.conflict" class="task-badge conflict">任务冲突</span>
      </div>

      <div v-if="task.matched_rule" class="matched-rule">{{ task.matched_rule }}</div>
      <div class="task-reason">{{ task.reason }}</div>

      <div v-if="task.decision === 'REQUIRE_CONFIRMATION'" class="task-actions">
        <el-button
          type="primary"
          size="small"
          :plain="!isChosen(confirmationChoices, task.task_id, true)"
          :disabled="loading"
          @click="emit('choose', task.task_id, true)"
        >
          确认
        </el-button>
        <el-button
          size="small"
          :type="isChosen(confirmationChoices, task.task_id, false) ? 'danger' : 'default'"
          :disabled="loading"
          @click="emit('choose', task.task_id, false)"
        >
          取消
        </el-button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.task-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.empty-state {
  text-align: center;
  color: #909399;
  padding: 20px;
}

.task-card {
  border: 1px solid #dcdfe6;
  border-radius: 8px;
  padding: 16px;
  background: #fff;
}

.task-card.task-ambiguous {
  border-color: #e6a23c;
}

.task-card.task-conflict {
  border-color: #f56c6c;
}

.task-header,
.task-body,
.task-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.task-header {
  justify-content: space-between;
  margin-bottom: 8px;
}

.task-body {
  flex-wrap: wrap;
  margin-bottom: 8px;
}

.task-id,
.matched-rule,
.task-reason {
  font-size: 12px;
  color: #909399;
}

.matched-rule {
  font-family: ui-monospace, Consolas, monospace;
  margin-bottom: 4px;
}

.task-badge {
  font-size: 12px;
  padding: 2px 6px;
  border-radius: 4px;
}

.ambiguous {
  background: #fdf6ec;
  color: #b88230;
}

.conflict {
  background: #fef0f0;
  color: #c45656;
}

.task-actions {
  margin-top: 10px;
}
</style>
