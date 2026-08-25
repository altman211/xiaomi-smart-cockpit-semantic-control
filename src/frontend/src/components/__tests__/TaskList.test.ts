import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'
import TaskList from '../TaskList.vue'
import type { Task } from '@/types'

const mockTasks: Task[] = [
  {
    task_id: 'task-01',
    target: 'DRIVER_WINDOW',
    action: 'OPEN',
    value: 10,
    unit: 'PERCENT',
    order: 1,
    ambiguous: true,
    conflict: false,
    decision: 'REQUIRE_CONFIRMATION',
    reason: '留条缝映射为打开10%',
    matched_rule: 'AMBIG-REQUIRE-CONFIRMATION'
  },
  {
    task_id: 'task-02',
    target: 'SEAT_HEATER',
    action: 'SET_LEVEL',
    value: 2,
    unit: 'LEVEL',
    order: 2,
    ambiguous: false,
    conflict: false,
    decision: 'EXECUTE',
    reason: '权限和参数检查通过',
    matched_rule: 'RULE-EXECUTE'
  }
]

describe('TaskList 组件', () => {
  it('渲染任务、状态和 matched_rule', () => {
    const wrapper = mount(TaskList, {
      props: { tasks: mockTasks, confirmationChoices: { 'task-01': null } }
    })

    expect(wrapper.text()).toContain('主驾车窗')
    expect(wrapper.text()).toContain('座椅加热')
    expect(wrapper.text()).toContain('需确认')
    expect(wrapper.text()).toContain('AMBIG-REQUIRE-CONFIRMATION')
  })

  it('只为 REQUIRE_CONFIRMATION 任务显示确认和取消操作', () => {
    const wrapper = mount(TaskList, {
      props: { tasks: mockTasks, confirmationChoices: { 'task-01': null } }
    })

    expect(wrapper.findAll('button').map((button) => button.text())).toEqual(['确认', '取消'])
  })

  it('点击确认和取消只保存选择，不直接执行', async () => {
    const wrapper = mount(TaskList, {
      props: { tasks: mockTasks, confirmationChoices: { 'task-01': null } }
    })

    await wrapper.findAll('button')[0].trigger('click')
    await wrapper.findAll('button')[1].trigger('click')

    expect(wrapper.emitted('choose')).toEqual([
      ['task-01', true],
      ['task-01', false]
    ])
    expect(wrapper.emitted('confirm')).toBeUndefined()
    expect(wrapper.emitted('cancel')).toBeUndefined()
  })

  it('空任务列表显示提示', () => {
    const wrapper = mount(TaskList, {
      props: { tasks: [], confirmationChoices: {} }
    })
    expect(wrapper.text()).toContain('暂无任务')
  })
})
