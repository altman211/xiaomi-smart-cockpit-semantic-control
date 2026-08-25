import { describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'
import VehicleConfig from '../VehicleConfig.vue'

const defaultProps = {
  modelValue: {
    user_role: 'OWNER' as const,
    vehicle_state: { speed_kmh: 30, current_climate_temperature: 24 },
    device_faults: []
  }
}

describe('VehicleConfig 组件', () => {
  it('渲染用户身份、车速、当前空调温度和故障配置', () => {
    const wrapper = mount(VehicleConfig, { props: defaultProps })
    expect(wrapper.text()).toContain('用户身份')
    expect(wrapper.text()).toContain('车速数据可用')
    expect(wrapper.text()).toContain('当前空调温度')
    expect(wrapper.text()).toContain('设备故障')
  })

  it('取消车速数据可用时提交 speed_kmh null', async () => {
    const wrapper = mount(VehicleConfig, { props: defaultProps })
    const checkbox = wrapper.find('input[type="checkbox"]')
    await checkbox.setValue(false)

    const emitted = wrapper.emitted('update:modelValue')?.[0]?.[0] as typeof defaultProps.modelValue
    expect(emitted.vehicle_state.speed_kmh).toBeNull()
  })
})
