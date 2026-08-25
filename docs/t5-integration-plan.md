# T5 端到端集成计划

## 1. 当前 Gate

| 项目 | 实际状态 | 依据 |
|---|---|---|
| T1 | PASS | FastAPI、Vue、CORS、README、环境变量、Mock 骨架均已实际验证 |
| T2 | WARNING | 当前使用 Mock parser，尚未接入真实 AI 解析 |
| T3 | PASS | 原始 T3 25 项 unittest 通过，backend 迁入测试也通过 |
| T4 | WARNING | Vue 页面可启动并可访问，成员 C 的完整页面交付和人工交互证据待补 |
| T5 | READY_FOR_INTEGRATION | 服务端最小串联完成，但 T2/T4 未完全 PASS，不能标记 T5 PASS |

当前不能进入“真实全量集成 PASS”，需要使用 Mock 过渡完成服务端链路验证。

## 2. 集成目标

T5 目标是完成以下最小服务端链路：

```text
接收分析请求
→ 获取结构化任务
→ 调用 T3 规则引擎
→ 保存 request_id 和初步结果
→ 返回分析结果
→ 接收用户确认
→ 获取最新车辆状态
→ 再次调用 T3
→ 模拟执行
→ 返回每个任务最终结果
→ 保存完整过程记录
```

本阶段不接入真实车辆、不接入真实语音、不引入数据库、不重做 T2/T3/T4。

## 3. 输入与输出

Analyze 输入沿用冻结接口：

```json
{
  "command": "把主驾车窗留条缝",
  "user_role": "OWNER",
  "vehicle_state": {
    "speed_kmh": 30
  },
  "device_faults": []
}
```

Analyze 输出包含：

- `request_id`
- `tasks`
- `decisions`

Execute 输入包含：

- `request_id`
- `confirmations`
- `current_vehicle_state`

Execute 输出包含：

- `request_id`
- `status`
- `results`
- `summary`
- `process_log`

## 4. 模块调用关系

| 模块 | 职责 |
|---|---|
| `main.py` | FastAPI 入口和 HTTP 接口 |
| `schemas.py` | Pydantic 请求、响应和枚举模型 |
| `ai_parser.py` | Mock 结构化任务解析，后续可替换真实 AI |
| `adapters.py` | API 模型与 T3 规则引擎字典结构转换 |
| `rule_engine.py` | T3 权限与安全规则，不在 T5 中重写 |
| `store.py` | 内存保存请求、任务、判断、确认、最终结果和过程记录 |
| `executor.py` | 用户确认、执行前复查、模拟执行和 summary 汇总 |

## 5. Analyze 流程

1. Pydantic 校验请求。
2. 调用 `ai_parser.parse_command()` 获取 Mock 结构化任务。
3. 将任务转换为 T3 输入。
4. 调用 `evaluate_task()` 获取 `decision`、`reason` 和 `matched_rule`。
5. 生成 `request_id`。
6. 在内存 store 中保存原始指令、用户身份、初始车辆状态、结构化任务、初步判断和 process log。
7. 返回结构化任务和初步判断。

`decision` 和 `reason` 必须来自 T3，Mock 只负责生成结构化任务。

## 6. Execute 流程

1. 按 `request_id` 查找已保存请求。
2. 校验确认结果中的 `task_id`。
3. 拒绝不存在或重复确认的 `task_id`。
4. 用户取消确认时，当前任务返回 `REJECT`。
5. 使用 `current_vehicle_state.speed_kmh` 重新调用 T3。
6. 若用户已确认边界风险且未命中新的硬性拒绝条件，则允许模拟执行。
7. 若最新状态命中硬性拒绝，例如高速打开超过 10%，返回 `REJECT`。
8. 已知设备故障返回 `FAILED`。
9. 独立任务分别返回结果。
10. 汇总 `summary` 并写入 process log。

## 7. 状态复查规则

- 执行阶段不得直接复用 Analyze 阶段旧判断作为最终结果。
- 执行前必须使用最新 `current_vehicle_state.speed_kmh` 再次调用 T3。
- 用户确认不能覆盖新的硬性拒绝。
- 高速 10% 已确认后，且最新状态未进一步恶化时，可以模拟执行，避免确认循环。
- 高速超过 10% 时仍为 `REJECT`。

## 8. 失败与部分成功

| 情况 | 当前任务 | 其他独立任务 |
|---|---|---|
| 权限不足 | `REJECT` | 继续 |
| 用户取消确认 | `REJECT` | 继续 |
| 已知设备故障 | `FAILED` | 继续 |
| 执行前状态变危险 | `REJECT` | 继续 |
| 正常任务 | `EXECUTE` | 继续 |

当前 MVP 按独立任务处理，不新增依赖字段。

## 9. 对应需求和 AC

| 需求 | 说明 | 对应 AC |
|---|---|---|
| P0-09 | 执行前状态复查 | AC-10 |
| P0-10 | 独立任务结果 | AC-11、AC-12 |
| P0-11 | 完整过程记录 | AC-01、AC-10、AC-12 |
| P0-12 | 演示覆盖 | AC-01 至 AC-12 |
| P1-01 | 执行器故障模拟 | AC-11、AC-12 |

当前测试覆盖正常主路径、模糊确认、用户取消、权限失败、高速边界、执行前状态变化、已知故障、部分任务成功、request_id/task_id 错误和过程记录。

## 10. 风险与回退

| 风险 | 级别 | 回退 |
|---|---|---|
| 最新状态未重新检查 | HIGH | 回退到 T1/T3 通过版本，重跑 T5 状态复查测试 |
| T3 被绕过 | HIGH | 停止集成，恢复由 `rule_engine.py` 统一判断 |
| 用户确认覆盖硬性拒绝 | HIGH | 回退 executor，确认后仍强制复查 |
| request_id 或 task_id 关联错误 | HIGH | 回退 store 和确认校验 |
| 已知故障未返回 FAILED | HIGH | 回退到 T3 故障规则 |
| T2 未完成真实 AI | MEDIUM | 使用 Mock 过渡，T5 不能标 PASS |
| T4 未完成真实交互证据 | MEDIUM | 使用 TestClient 和 HTTP 验证，等待成员 C 联调 |

## 11. 集成测试

测试文件：

```text
backend/tests/test_t5_service_flow.py
```

当前后端测试结果：

```text
47 passed, 0 failed
```

其中：

- API smoke：10 项
- T3 backend 回归：25 项
- T5 service flow：12 项

原始 T3 独立回归：

```text
25 passed, 0 failed
```

真实运行验证：

- Vue 页面：HTTP 200
- `/health`：`ok`
- `/api/command/analyze`：60 km/h、车窗 10% 返回 `REQUIRE_CONFIRMATION`
- `/api/command/execute`：用户确认后返回 `EXECUTE`
- process log：6 步
- CORS：允许 `http://localhost:5173`

## 12. 完成条件

当前已完成：

- 服务端最小 T5 串联。
- request_id 和 task_id 关联。
- 执行前最新车速复查。
- 用户取消确认返回 `REJECT`。
- 已知设备故障返回 `FAILED`。
- 独立任务分别返回结果。
- 过程记录保存。
- 后端测试通过。

当前未满足 T5 PASS：

- T2 尚未接入真实 AI 解析。
- T4 尚缺成员 C 完整页面交付和人工交互证据。
- 真实前后端完整人工联调记录待补。

当前 T5 Gate：`READY_FOR_INTEGRATION`
