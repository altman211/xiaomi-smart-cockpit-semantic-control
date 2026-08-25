import { describe, expect, it } from 'vitest'
import { transformAnalyzeResponse, transformExecuteResponse } from '../command'

describe('Command API 转换层', () => {
  it('将后端 tasks + decisions 合并为 tasks 内含判断结果', () => {
    const response = transformAnalyzeResponse(
      {
        request_id: 'req-1',
        tasks: [
          {
            task_id: 'task-01',
            target: 'DRIVER_WINDOW',
            action: 'OPEN',
            value: 10,
            unit: 'PERCENT',
            order: 1,
            ambiguous: true,
            conflict: false
          }
        ],
        decisions: [
          {
            task_id: 'task-01',
            decision: 'REQUIRE_CONFIRMATION',
            reason: '需要确认',
            matched_rule: 'AMBIG-REQUIRE-CONFIRMATION'
          }
        ]
      },
      '把主驾车窗留条缝'
    )

    expect(response.original_command).toBe('把主驾车窗留条缝')
    expect(response.tasks[0].decision).toBe('REQUIRE_CONFIRMATION')
    expect(response.tasks[0].reason).toBe('需要确认')
    expect(response.tasks[0].matched_rule).toBe('AMBIG-REQUIRE-CONFIRMATION')
    expect(response.requires_confirmation).toBe(true)
  })

  it('保留 tasks 内已经存在的 decision 和 reason', () => {
    const response = transformAnalyzeResponse({
      request_id: 'req-2',
      original_command: '把空调调低一点',
      requires_confirmation: true,
      status: 'WAITING_CONFIRMATION',
      tasks: [
        {
          task_id: 'task-01',
          target: 'CLIMATE',
          action: 'SET_TEMPERATURE',
          value: 23,
          unit: 'CELSIUS',
          order: 1,
          ambiguous: true,
          conflict: false,
          decision: 'REQUIRE_CONFIRMATION',
          reason: '当前温度降低 1℃',
          matched_rule: 'AMBIG-REQUIRE-CONFIRMATION'
        }
      ]
    })

    expect(response.tasks[0].value).toBe(23)
    expect(response.tasks[0].decision).toBe('REQUIRE_CONFIRMATION')
  })

  it('执行响应保留 summary 和 process_log', () => {
    const response = transformExecuteResponse({
      request_id: 'req-3',
      status: 'COMPLETED',
      results: [
        {
          task_id: 'task-01',
          final_status: 'REJECT',
          reason: '用户取消确认',
          matched_rule: 'CONFIRMATION-USER-CANCEL'
        }
      ],
      summary: {
        total: 1,
        success: 0,
        rejected: 1,
        failed: 0,
        confirmation_required: 0
      },
      process_log: [{ step: 'execute.final_results', data: { rejected: 1 } }]
    })

    expect(response.results[0].final_status).toBe('REJECT')
    expect(response.summary.rejected).toBe(1)
    expect(response.process_log[0].step).toBe('execute.final_results')
  })
})
