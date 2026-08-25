import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import CommandInput from '../CommandInput.vue'

describe('CommandInput 组件', () => {
  it('渲染输入框和分析按钮', () => {
    const wrapper = mount(CommandInput)
    expect(wrapper.find('textarea').exists()).toBe(true)
    expect(wrapper.find('button').exists()).toBe(true)
    expect(wrapper.find('button').text()).toContain('分析')
  })

  it('输入文本后触发 update:modelValue', async () => {
    const wrapper = mount(CommandInput, {
      props: { modelValue: '' }
    })
    const textarea = wrapper.find('textarea')
    await textarea.setValue('把主驾车窗打开50%')
    expect(wrapper.emitted('update:modelValue')).toBeTruthy()
  })

  it('空指令点击分析时不触发 analyze', async () => {
    const wrapper = mount(CommandInput, {
      props: { modelValue: '' }
    })
    const button = wrapper.find('button')
    await button.trigger('click')
    expect(wrapper.emitted('analyze')).toBeFalsy()
  })

  it('有指令时点击分析触发 analyze 事件', async () => {
    const wrapper = mount(CommandInput, {
      props: { modelValue: '把主驾车窗打开50%' }
    })
    const button = wrapper.find('button')
    await button.trigger('click')
    expect(wrapper.emitted('analyze')).toBeTruthy()
    expect(wrapper.emitted('analyze')![0]).toEqual(['把主驾车窗打开50%'])
  })

  it('禁用状态下按钮不可点击', () => {
    const wrapper = mount(CommandInput, {
      props: { disabled: true }
    })
    const button = wrapper.find('button')
    expect((button.element as HTMLButtonElement).disabled).toBe(true)
  })
})
