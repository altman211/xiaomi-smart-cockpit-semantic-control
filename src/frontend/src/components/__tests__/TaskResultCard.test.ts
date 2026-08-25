import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'
import TaskResultCard from '../TaskResultCard.vue'
import type { FinalStatus, TaskResult } from '@/types'

function mountStatus(finalStatus: FinalStatus) {
  const result: TaskResult = {
    task_id: 'task-01',
    final_status: finalStatus,
    reason: finalStatus === 'REJECT' ? '用户取消确认' : '执行结果',
    matched_rule: finalStatus === 'REJECT' ? 'CONFIRMATION-USER-CANCEL' : 'RULE-EXECUTE'
  }
  return mount(TaskResultCard, { props: { result } })
}

describe('TaskResultCard 组件', () => {
  it('显示 EXECUTE 结果', () => {
    expect(mountStatus('EXECUTE').text()).toContain('执行成功')
  })

  it('显示用户取消后的服务端 REJECT 结果', () => {
    const wrapper = mountStatus('REJECT')
    expect(wrapper.text()).toContain('已拒绝')
    expect(wrapper.text()).toContain('用户取消确认')
    expect(wrapper.text()).toContain('CONFIRMATION-USER-CANCEL')
  })

  it('显示 FAILED 结果', () => {
    expect(mountStatus('FAILED').text()).toContain('执行失败')
  })
})
