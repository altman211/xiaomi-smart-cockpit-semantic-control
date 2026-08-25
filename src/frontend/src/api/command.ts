import { apiClient, normalizeError, USE_MOCK } from './index'
import type {
  AnalyzeRequest,
  AnalyzeResponse,
  AnalyzeSuccessResponse,
  Decision,
  ExecuteRequest,
  ExecuteResponse,
  ExecuteSuccessResponse,
  FinalStatus,
  ProcessLogEntry,
  Task
} from '@/types'

import analyzeSuccessData from '@/mock/analyze-success.json'
import executeSuccessData from '@/mock/execute-success.json'
import errorExamples from '@/mock/error-examples.json'

const delay = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms))

interface BackendTask {
  task_id: string
  target: string
  action: string
  value: number | null
  unit: string
  order: number
  ambiguous: boolean
  conflict: boolean
  decision?: string
  reason?: string
  matched_rule?: string
}

interface BackendDecision {
  task_id: string
  decision: string
  reason: string
  matched_rule?: string
}

interface BackendAnalyzeResponse {
  request_id: string
  original_command?: string
  tasks: BackendTask[]
  decisions?: BackendDecision[]
  requires_confirmation?: boolean
  status?: string
}

interface BackendExecuteResponse {
  request_id: string
  status: string
  results: Array<{
    task_id: string
    final_status: string
    reason: string
    matched_rule?: string
  }>
  summary: {
    total: number
    success: number
    rejected: number
    failed: number
    confirmation_required?: number
  }
  process_log?: ProcessLogEntry[]
}

export function transformAnalyzeResponse(backend: BackendAnalyzeResponse, originalCommand = ''): AnalyzeSuccessResponse {
  const tasks: Task[] = backend.tasks.map((task) => {
    const decision = backend.decisions?.find((item) => item.task_id === task.task_id)
    return {
      task_id: task.task_id,
      target: task.target as Task['target'],
      action: task.action as Task['action'],
      value: task.value,
      unit: task.unit as Task['unit'],
      order: task.order,
      ambiguous: task.ambiguous,
      conflict: task.conflict,
      decision: (task.decision || decision?.decision || 'EXECUTE') as Decision,
      reason: task.reason || decision?.reason || '',
      matched_rule: task.matched_rule || decision?.matched_rule
    }
  })

  const requiresConfirmation = backend.requires_confirmation ?? tasks.some((task) => task.decision === 'REQUIRE_CONFIRMATION')

  return {
    request_id: backend.request_id,
    original_command: backend.original_command || originalCommand,
    tasks,
    requires_confirmation: requiresConfirmation,
    status: (backend.status || (requiresConfirmation ? 'WAITING_CONFIRMATION' : 'READY_TO_EXECUTE')) as AnalyzeSuccessResponse['status']
  }
}

export function transformExecuteResponse(backend: BackendExecuteResponse): ExecuteSuccessResponse {
  return {
    request_id: backend.request_id,
    status: 'COMPLETED',
    results: backend.results.map((result) => ({
      task_id: result.task_id,
      final_status: result.final_status as FinalStatus,
      reason: result.reason,
      matched_rule: result.matched_rule
    })),
    summary: {
      total: backend.summary.total,
      success: backend.summary.success,
      rejected: backend.summary.rejected,
      failed: backend.summary.failed,
      confirmation_required: backend.summary.confirmation_required ?? 0
    },
    process_log: backend.process_log || []
  }
}

export async function analyzeCommand(request: AnalyzeRequest): Promise<AnalyzeResponse> {
  if (USE_MOCK) {
    await delay(200)
    if (!request.command.trim()) {
      return errorExamples.examples.EMPTY_COMMAND as AnalyzeResponse
    }
    return analyzeSuccessData as AnalyzeSuccessResponse
  }

  try {
    const response = await apiClient.post('/api/command/analyze', request)
    return transformAnalyzeResponse(response.data as BackendAnalyzeResponse, request.command)
  } catch (error) {
    return normalizeError(error)
  }
}

export async function executeCommand(request: ExecuteRequest): Promise<ExecuteResponse> {
  if (USE_MOCK) {
    await delay(200)
    return executeSuccessData as ExecuteSuccessResponse
  }

  try {
    const response = await apiClient.post('/api/command/execute', request)
    return transformExecuteResponse(response.data as BackendExecuteResponse)
  } catch (error) {
    return normalizeError(error)
  }
}

export async function healthCheck(): Promise<{ status: string }> {
  const response = await apiClient.get('/health')
  return response.data
}
