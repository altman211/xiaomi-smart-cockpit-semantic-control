export type UserRole = 'OWNER' | 'AUTHORIZED_USER' | 'TEMPORARY_GUEST'

export type Target = 'DRIVER_WINDOW' | 'SEAT_HEATER' | 'CLIMATE'

export type Action = 'OPEN' | 'CLOSE' | 'SET_LEVEL' | 'SET_TEMPERATURE'

export type Unit = 'PERCENT' | 'LEVEL' | 'CELSIUS' | 'NONE'

export type Decision = 'EXECUTE' | 'REQUIRE_CONFIRMATION' | 'REJECT' | 'FAILED'

export type FinalStatus = 'EXECUTE' | 'REJECT' | 'FAILED'

export type RequestStatus = 'ANALYZED' | 'WAITING_CONFIRMATION' | 'READY_TO_EXECUTE' | 'COMPLETED' | 'ERROR'

export type ErrorCode =
  | 'INVALID_REQUEST'
  | 'EMPTY_COMMAND'
  | 'TOO_MANY_TASKS'
  | 'UNSUPPORTED_TARGET'
  | 'INVALID_AI_OUTPUT'
  | 'REQUEST_NOT_FOUND'
  | 'CONFIRMATION_REQUIRED'
  | 'INVALID_PARAMETER'
  | 'INVALID_CONFIRMATION'
  | 'INTERNAL_ERROR'
  | 'NETWORK_ERROR'
  | 'TIMEOUT'

export type DeviceFault = Target

export interface VehicleState {
  speed_kmh: number | null
  current_climate_temperature: number | null
}

export interface AnalyzeRequest {
  command: string
  user_role: UserRole
  vehicle_state: VehicleState
  device_faults: DeviceFault[]
}

export interface Task {
  task_id: string
  target: Target
  action: Action
  value: number | null
  unit: Unit
  order: number
  ambiguous: boolean
  conflict: boolean
  decision: Decision
  reason: string
  matched_rule?: string
}

export interface AnalyzeSuccessResponse {
  request_id: string
  original_command: string
  tasks: Task[]
  requires_confirmation: boolean
  status: RequestStatus
}

export interface ErrorResponse {
  status: 'ERROR'
  error_code: ErrorCode | string
  message: string
  details?: Record<string, unknown>
}

export type AnalyzeResponse = AnalyzeSuccessResponse | ErrorResponse

export interface Confirmation {
  task_id: string
  confirmed: boolean
}

export interface ExecuteRequest {
  request_id: string
  confirmations: Confirmation[]
  current_vehicle_state: VehicleState
}

export interface TaskResult {
  task_id: string
  final_status: FinalStatus
  reason: string
  matched_rule?: string
}

export interface ExecuteSummary {
  total: number
  success: number
  rejected: number
  failed: number
  confirmation_required: number
}

export interface ProcessLogEntry {
  step?: string
  message?: string
  data?: unknown
  [key: string]: unknown
}

export interface ExecuteSuccessResponse {
  request_id: string
  status: 'COMPLETED'
  results: TaskResult[]
  summary: ExecuteSummary
  process_log: ProcessLogEntry[]
}

export type ExecuteResponse = ExecuteSuccessResponse | ErrorResponse

export const TARGET_LABELS: Record<Target, string> = {
  DRIVER_WINDOW: '主驾车窗',
  SEAT_HEATER: '座椅加热',
  CLIMATE: '空调温度'
}

export const ACTION_LABELS: Record<Action, string> = {
  OPEN: '打开',
  CLOSE: '关闭',
  SET_LEVEL: '设置档位',
  SET_TEMPERATURE: '设置温度'
}

export const UNIT_LABELS: Record<Unit, string> = {
  PERCENT: '%',
  LEVEL: '档',
  CELSIUS: '°C',
  NONE: ''
}

export const DECISION_CONFIG: Record<Decision, { label: string; type: 'success' | 'warning' | 'danger' | 'info' }> = {
  EXECUTE: { label: '可执行', type: 'success' },
  REQUIRE_CONFIRMATION: { label: '需确认', type: 'warning' },
  REJECT: { label: '拒绝', type: 'danger' },
  FAILED: { label: '失败', type: 'info' }
}

export const FINAL_STATUS_CONFIG: Record<FinalStatus, { label: string; type: 'success' | 'danger' | 'info' }> = {
  EXECUTE: { label: '执行成功', type: 'success' },
  REJECT: { label: '已拒绝', type: 'danger' },
  FAILED: { label: '执行失败', type: 'info' }
}

export const USER_ROLE_LABELS: Record<UserRole, string> = {
  OWNER: '车主',
  AUTHORIZED_USER: '授权用户',
  TEMPORARY_GUEST: '临时访客'
}
