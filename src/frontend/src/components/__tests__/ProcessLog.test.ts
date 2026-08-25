import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'
import ProcessLog from '../ProcessLog.vue'
import type { ProcessLogEntry } from '@/types'

const mockLog: ProcessLogEntry[] = [
  { step: 'analyze.request_received', data: { command: '把主驾车窗留条缝' } },
  { step: 'analyze.tasks_created', data: { count: 1 } },
  { step: 'execute.latest_vehicle_state', data: { speed_kmh: 30, current_climate_temperature: 24 } },
  { step: 'execute.final_results', data: { success: 1 } }
]

describe('ProcessLog 组件', () => {
  it('优先展示服务端 process_log', () => {
    const wrapper = mount(ProcessLog, { props: { log: mockLog } })
    expect(wrapper.text()).toContain('analyze.request_received')
    expect(wrapper.text()).toContain('execute.latest_vehicle_state')
    expect(wrapper.text()).toContain('current_climate_temperature')
  })

  it('空日志显示提示', () => {
    const wrapper = mount(ProcessLog, { props: { log: [] } })
    expect(wrapper.text()).toContain('暂无过程记录')
  })
})
