# T5 正式联调与 Gate 重新验证记录

记录人：成员 B 黄华  
记录日期：2026-07-17  
工作区：`D:\hh\day5`  
证据位置：`D:\hh\day5\hh\evidence`

## 1. 记录说明

本文件替换早期“集成前检查与最小服务端串联”记录的旧口径。早期记录产生于成员 A T2 parser、成员 C 前端正式接入之前，包含 `Mock parser / WARNING` 等过渡表述。本轮以当前项目真实代码和测试结果为准，重新验证 T2 -> T3 -> T4 -> T5 主链路。

本轮不修改 T3 核心规则，不接入真实车辆，不配置真实 LLM API。

## 2. 当前 Gate 汇总

| 阶段 | 当前 Gate | 依据 |
|---|---|---|
| T1 | `PASS` | FastAPI、Vue/Vite、本地 HTTP、CORS 验证通过 |
| T2 | `PASS` | 成员 A T2 parser 已接入，Mock/fallback 可用于联调；真实 LLM 4 场景已通过 |
| T3 | `PASS` | 规则引擎回归通过，核心规则未被绕过 |
| T4 | `PASS` | 成员 C 前端已接入，type-check、Vitest、build、真实后端 HTTP 和 5 个浏览器页面场景均通过 |
| T5 | `PASS` | 服务端、本地 HTTP 正式场景和浏览器端到端补充验证均通过 |
| T6 | `NOT_RUN` | 尚未进入最终验收 |

## 3. 接口字段冻结检查

Analyze 请求使用：

```text
command
user_role
vehicle_state.speed_kmh
vehicle_state.current_climate_temperature
device_faults
```

Analyze 响应使用：

```text
request_id
tasks[]
decisions[]
```

Execute 请求使用：

```text
request_id
confirmations[]
current_vehicle_state.speed_kmh
current_vehicle_state.current_climate_temperature
```

Execute 响应使用：

```text
request_id
status
results[]
summary
process_log[]
```

前端展示层通过 `frontend/src/api/command.ts` 将后端 `tasks + decisions` 合并为 `tasks[].decision/reason/matched_rule`，页面层不计算安全结论。

## 4. 后端回归结果

命令：

```text
python -m pytest backend/tests
python -m unittest discover -s tests -p "test_*.py"
```

结果：

| 测试范围 | 用例数 | 通过 | 失败 | 备注 |
|---|---:|---:|---:|---|
| `backend/tests/test_api_smoke.py` | 10 | 10 | 0 | API smoke |
| `backend/tests/test_rule_engine.py` | 25 | 25 | 0 | T3 后端规则回归 |
| `backend/tests/test_t2_integration.py` | 10 | 10 | 0 | T2 -> T3 集成 |
| `backend/tests/test_t2_parser.py` | 16 | 16 | 0 | 成员 A T2 parser |
| `backend/tests/test_t5_service_flow.py` | 12 | 12 | 0 | T5 服务端流程 |
| 后端 pytest 合计 | 73 | 73 | 0 | 1 个 StarletteDeprecationWarning |
| 原始 T3 unittest | 25 | 25 | 0 | `tests/test_rule_engine.py` |

## 5. 前端验证结果

命令：

```text
npm run type-check
npm run test:run -- --reporter=verbose
npm run build
```

结果：

| 验证项 | 结果 |
|---|---|
| TypeScript type-check | 通过，0 个类型错误 |
| Vitest | 7 个测试文件，21 个用例，21 passed，0 failed，0 skipped |
| Vite build | 通过，0 个构建错误 |
| build 备注 | Element Plus 相关 chunk size warning，不影响本轮功能验证 |

## 6. 本地真实服务验证

启动方式：

```text
后端：python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
前端：npm run dev
```

验证结果：

| 项目 | 结果 |
|---|---|
| 后端地址 | `http://127.0.0.1:8000` |
| 前端地址 | `http://127.0.0.1:5173` |
| `/health` | HTTP 200，`{"status":"ok"}` |
| CORS | `Origin=http://localhost:5173` 返回 `access-control-allow-origin=http://localhost:5173` |
| Vue 页面 | HTTP 200，页面包含 `id="app"` 和 `/src/main.ts` |

## 7. T5 正式 HTTP 场景

执行脚本：

```text
python .tmp\t5_formal_verify.py
```

脚本输出日志：

```text
D:\hh\day5\.tmp\t5-formal-uvicorn.log
```

结果：

| Case ID | 场景 | Analyze | Execute | 关键结果 | 结论 |
|---|---|---|---|---|---|
| T5-01 | 正常三任务全部执行 | HTTP 200 | HTTP 200 | 车窗、座椅、空调均 `EXECUTE`，summary success = 3 | 通过 |
| T5-02 | 模糊车窗用户确认后执行 | HTTP 200 | HTTP 200 | 初步 `REQUIRE_CONFIRMATION`，确认后 `EXECUTE` | 通过 |
| T5-03 | 用户取消车窗且空调继续执行 | HTTP 200 | HTTP 200 | 车窗 `REJECT`，空调 `EXECUTE` | 通过 |
| T5-04 | 临时访客权限拒绝 | HTTP 200 | HTTP 200 | 车窗、座椅均 `REJECT` | 通过 |
| T5-05 | 高速 10% 边界确认后执行 | HTTP 200 | HTTP 200 | 初步 `REQUIRE_CONFIRMATION`，确认后 `EXECUTE` | 通过 |
| T5-06 | 高速 11% 硬拒绝 | HTTP 200 | 未执行 | `REJECT`，命中 `SPEED-WINDOW-HIGH-GT-10` | 通过 |
| T5-07 | 执行前速度升高复查拒绝 | HTTP 200 | HTTP 200 | Analyze 30 km/h 可执行，Execute 65 km/h 复查后 `REJECT` | 通过 |
| T5-08 | 座椅故障且空调部分成功 | HTTP 200 | HTTP 200 | 空调 `EXECUTE`，座椅 `FAILED` | 通过 |
| T5-09 | 缺失车速安全拒绝 | HTTP 200 | 未执行 | `REJECT`，命中 `SPEED-WINDOW-NULL` | 通过 |
| T5-10 | 当前温度 24 时“空调调低一点” | HTTP 200 | HTTP 200 | T2 输出 23℃、`ambiguous=true`，确认后 `EXECUTE` | 通过 |

合计：

```text
10 total
10 passed
0 failed
```

执行型场景均返回 `process_log`，典型步骤包括：

```text
analyze.request_received
analyze.tasks_created
analyze.initial_decisions
execute.confirmations_received
execute.latest_vehicle_state
execute.final_results
```

## 8. 浏览器人工证据

历史说明：上一轮曾尝试使用浏览器插件补齐页面截图和交互证据，但当时环境没有可用浏览器实例：

```text
agent.browsers.list() = []
```

该历史缺口已在 2026-07-17 后续补齐，见本文件“浏览器端到端补充验证”章节。

## 8.1 浏览器端到端补充验证

执行日期：2026-07-17

运行环境：

```text
前端真实页面：http://localhost:5173
后端真实服务：http://127.0.0.1:8000
AI_MODE=mock
VITE_USE_MOCK=false
VITE_API_BASE_URL=http://localhost:8000
浏览器：Microsoft Edge，CDP 自动点击真实页面
```

结果：

| Case ID | 场景 | summary 展示 | process_log 展示 | 页面关键结果 | 截图 |
|---|---|---|---|---|---|
| UI-01 | 正常三任务 | total = 3，success = 3 | 可见 | 3 个任务均 `EXECUTE`，页面显示 3 个执行成功 | `hh/evidence/screenshots/t5-ui-01-normal-three-tasks.png` |
| UI-02 | 模糊车窗并确认 | total = 1，success = 1 | 可见 | 页面显示 `REQUIRE_CONFIRMATION`，确认后 `EXECUTE` | `hh/evidence/screenshots/t5-ui-02-window-confirm.png` |
| UI-03 | 用户取消确认 | total = 1，rejected = 1 | 可见 | 页面显示 `REJECT`，原因“用户取消确认”，未出现 `CANCELLED` | `hh/evidence/screenshots/t5-ui-03-user-cancel-reject.png` |
| UI-04 | 设备故障和部分成功 | total = 2，success = 1，failed = 1 | 可见 | 空调 `EXECUTE`，座椅 `FAILED` | `hh/evidence/screenshots/t5-ui-04-partial-success.png` |
| UI-05 | speed_kmh = null | total = 1，rejected = 1 | 可见 | 页面提交 `speed_kmh=null`，命中 `SPEED-WINDOW-NULL`，最终 `REJECT` | `hh/evidence/screenshots/t5-ui-05-speed-null.png` |

脚本报告：

```text
D:\hh\day5\.tmp\t4t5-browser-ui-report.json
```

结论：

```text
5 total
5 passed
0 failed
CANCELLED not seen
```

## 9. 真实 LLM 状态

成员 A T2 parser 已接入，当前可用于 Mock/fallback 联调；真实 LLM/API 环境变量尚未配置。

本轮真实 LLM 测试状态：

```text
NOT_RUN
```

该项不影响 Mock MVP 主链路验证，但需要在最终验收材料中保留 WARNING/NOT_RUN 说明。

## 10. 最终判断

当前 T5 Gate：`PASS`

原因：

- 后端全量 pytest 73 项通过。
- 原始 T3 unittest 25 项通过。
- 前端 type-check、Vitest、build 通过。
- T5 正式 HTTP 场景 10/10 通过。
- 本地后端、前端、CORS 均可访问。
- 浏览器端到端补充验证 5/5 通过，截图齐全。
- T4 已满足 `PASS` 条件。

真实 LLM 已完成 T2 real 最小场景验证，Mock/fallback 仍作为外部 API 不可用时的兜底；该项不改变 T4/T5 Mock MVP PASS。

补充证据：
```text
huanghua-task/evidence/t2-real-llm-integration-record.md
.tmp/t2-real-llm-report.json
.tmp/t2-real-fallback-report.json
```
