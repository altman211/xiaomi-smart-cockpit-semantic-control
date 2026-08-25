import axios from 'axios'
import type { ErrorResponse } from '@/types'

export const USE_MOCK = import.meta.env.VITE_USE_MOCK === 'true'

const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
const API_TIMEOUT_MS = Number(import.meta.env.VITE_API_TIMEOUT_MS || 30000)

export const apiClient = axios.create({
  baseURL: USE_MOCK ? '' : BASE_URL,
  timeout: API_TIMEOUT_MS,
  headers: {
    'Content-Type': 'application/json'
  }
})

export function normalizeError(error: unknown): ErrorResponse {
  const fallback: ErrorResponse = {
    status: 'ERROR',
    error_code: 'NETWORK_ERROR',
    message: '网络连接失败，请检查后端服务'
  }

  if (!error || typeof error !== 'object') {
    return fallback
  }

  const anyError = error as any
  const detail = anyError.response?.data?.detail ?? anyError.detail

  if (Array.isArray(detail)) {
    return {
      status: 'ERROR',
      error_code: 'INVALID_REQUEST',
      message: detail.map((item) => item.msg).join('；') || '请求字段校验失败',
      details: { detail }
    }
  }

  if (detail && typeof detail === 'object') {
    return {
      status: 'ERROR',
      error_code: detail.error_code || anyError.response?.status || 'INTERNAL_ERROR',
      message: detail.message || JSON.stringify(detail),
      details: detail
    }
  }

  if (typeof detail === 'string') {
    return {
      status: 'ERROR',
      error_code: anyError.response?.status || 'INTERNAL_ERROR',
      message: detail
    }
  }

  if (anyError.response?.data?.message) {
    return {
      status: 'ERROR',
      error_code: anyError.response.data.error_code || anyError.response.status || 'INTERNAL_ERROR',
      message: anyError.response.data.message,
      details: anyError.response.data
    }
  }

  if (anyError.code === 'ECONNABORTED') {
    return {
      status: 'ERROR',
      error_code: 'TIMEOUT',
      message: '请求超时，请重试'
    }
  }

  if (anyError.message) {
    return {
      ...fallback,
      message: anyError.message
    }
  }

  return fallback
}
