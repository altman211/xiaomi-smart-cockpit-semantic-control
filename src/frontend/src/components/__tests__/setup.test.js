import { describe, it, expect } from 'vitest'

describe('项目基础配置', () => {
  it('Vitest 测试框架正常工作', () => {
    expect(1 + 1).toBe(2)
  })

  it('Vue 组件可以正常导入', async () => {
    const { mount } = await import('@vue/test-utils')
    expect(mount).toBeDefined()
  })
})
