# AI 智能座舱语音任务编排与安全确认系统：测试策略

文档状态：`READY_FOR_REVIEW`

本文件是测试计划和规则，不是实际执行记录。未执行的测试不得写成 `PASS`，真实 AI 条件未具备时统一标记为 `NOT_RUN`。

## 1. 文档目的

本测试策略用于统一说明本项目准备测试什么、由谁负责、哪些测试自动化、哪些测试人工执行，以及 Mock、真实接口、真实 AI、需求 AC、Gate 和证据如何管理。

测试策略与测试记录分工如下：

| 文件 | 作用 |
|---|---|
| `docs/test-strategy.md` | 测试计划、规则、分层、职责和 Gate 判定 |
| `test-record.md` 或 evidence 记录 | 实际执行结果、失败、修复和证据 |

## 2. 测试范围与边界

当前测试范围只覆盖：

1. PRD 全部 P0：`P0-01` 至 `P0-12`。
2. P1 中的 `P1-01 执行器故障模拟`。
3. 当前 T1 至 T6 的 MVP 开发范围。
4. 方案三：AI 拆解加规则决策。

当前不测试：

1. 真实车辆 API。
2. CAN 总线。
3. 真实语音识别硬件。
4. 真实用户认证。
5. 数据库和持久化。
6. 生产级并发和高可用。
7. `P1-02`、`P1-03`、`P1-04`。
8. 全部 P2。
9. 真实车辆安全标准。

`60 km/h` 只作为 MVP 演示和测试阈值，不代表真实车辆安全标准。

## 3. 测试原则

1. 每个测试必须对应需求或 AC。
2. 安全相关规则优先自动化。
3. AI 输出必须经过结构校验和规则验证。
4. 前端只验证输入、展示和交互。
5. 服务端结果是最终状态来源。
6. 同一输入的规则结果必须稳定。
7. 边界值必须单独测试。
8. 失败记录需要保留。
9. 修复后必须回归。
10. Mock 与真实模式使用同一数据结构。
11. 未执行的测试不得标记 `PASS`。
12. 任一安全相关失败阻止后续 Gate。

冻结规则必须始终遵守：

| 规则 | 结果 |
|---|---|
| 高速且主驾车窗打开不超过 10% | `REQUIRE_CONFIRMATION` |
| 高速且主驾车窗打开超过 10% | `REJECT` |
| 已知设备故障 | `FAILED` |
| 用户取消确认 | `REJECT` |
| `CLOSE` 操作 | `value = 0`，`unit = PERCENT` |
| 取消状态 | 不使用 `CANCELLED` |
| AI 职责 | 只负责解析和提示 |
| 最终权限与安全判断 | 由 T3 规则引擎负责 |
| 前端职责 | 不自行计算安全结果 |
| 执行阶段 | 必须使用最新车辆状态复查 |

## 4. 测试环境与工具

后端：

```text
Python 3
FastAPI
Pydantic
pytest
FastAPI TestClient
```

前端：

```text
Vue 3
Vite
TypeScript
Axios
```

调试与联调：

```text
FastAPI /docs
浏览器
终端日志
Mock JSON
本地 HTTP
```

环境模式：

```text
AI_MODE=mock
AI_MODE=real
```

真实密钥不得写入测试文档、前端代码、日志或提交到仓库。真实 AI 只允许通过服务端环境变量和 `set_llm_callback()` 注入。

## 5. 测试分层

| 层级 | 主要目标 | 责任成员 | 自动化方式 | 人工验证 |
|---|---|---|---|---|
| 单元测试 | 单函数和单模块 | A、B | pytest、unittest | 必要时查看输出 |
| 模块测试 | T2、T3 独立行为 | A、B | pytest | 样例检查 |
| API 测试 | 两个核心接口 | B | FastAPI TestClient | Swagger `/docs` |
| 前端测试 | 输入、确认、展示 | C | 可选 | 浏览器验证 |
| 集成测试 | T2 -> T3 -> T4 -> T5 | 三人 | 部分自动化 | 端到端操作 |
| 验收测试 | AC-01 至 AC-12 | 三人 | 测试记录 | 截图和日志 |
| Review | 代码、规则、证据 | 三人 | AI 辅助 | 人工判断 |

## 6. 测试用例矩阵

本矩阵只描述测试计划、输入、预期结果、优先级和证据映射；实际执行结果继续记录在 `huanghua-task/evidence/test-record.md` 及各专项 evidence 文件中。

| Case ID    | 层级                | 需求或 AC      | AI 模式            | 用户输入                          | 用户身份            | 车辆状态                                          | device_faults   | 预期 T2                                               | 预期 T3                                               | 确认操作           | 预期 Execute                 | 预期 summary/process_log                          | 优先级 | 证据路径                                                                                                                   |
| ---------- | ----------------- | ----------- | ---------------- | ----------------------------- | --------------- | --------------------------------------------- | --------------- | --------------------------------------------------- | --------------------------------------------------- | -------------- | -------------------------- | ----------------------------------------------- | --- | ---------------------------------------------------------------------------------------------------------------------- |
| TC-T2-01   | T2/API            | AC-01、AC-04 | mock/real        | 把主驾车窗打开10%                    | OWNER           | `speed_kmh=30`                                | `[]`            | `DRIVER_WINDOW OPEN 10 PERCENT`                     | `EXECUTE / RULE-EXECUTE`                            | 无              | 可执行                        | 记录 analyze task 与 decision                      | P1  | `huanghua-task/evidence/t2-A-integration-record.md`、`huanghua-task/evidence/t2-real-integration-record.md`             |
| TC-T2-02   | T2/API            | AC-01、AC-06 | mock/real        | 把主驾车窗打开10%，座椅加热调到2档，再把空调调到22度 | OWNER           | `speed_kmh=30,current_climate_temperature=24` | `[]`            | 3 个任务，order 为 1/2/3                                 | 3 个 `EXECUTE`                                       | 无              | 3 个任务可执行                   | `summary.success=3`，process_log 关联同一 request_id | P0  | `huanghua-task/evidence/t2-A-integration-record.md`、`huanghua-task/evidence/t5-integration-record.md`                  |
| TC-T2-03   | T2/API            | AC-04       | mock/real        | 关闭主驾车窗                        | OWNER           | `speed_kmh=30`                                | `[]`            | `DRIVER_WINDOW CLOSE value=0 unit=PERCENT`          | `EXECUTE`                                           | 无              | 可执行                        | task 参数保留 0/PERCENT                             | P0  | `backend/tests/test_t2_parser.py`、`huanghua-task/evidence/t2-A-integration-record.md`                                  |
| TC-T2-04   | T2/API            | AC-02、AC-08 | mock/real        | 把主驾车窗留条缝                      | OWNER           | `speed_kmh=30`                                | `[]`            | `DRIVER_WINDOW OPEN 10 PERCENT ambiguous=true`      | `REQUIRE_CONFIRMATION / AMBIG-REQUIRE-CONFIRMATION` | 用户确认           | 确认后 `EXECUTE`              | process_log 记录确认与最终结果                           | P0  | `huanghua-task/evidence/t5-integration-record.md`、`huanghua-task/evidence/screenshots/`                                |
| TC-T2-05   | T2/API            | AC-04       | mock/real        | 座椅加热一点                        | OWNER           | `speed_kmh=30`                                | `[]`            | `SEAT_HEATER SET_LEVEL 1 LEVEL ambiguous=true`      | `REQUIRE_CONFIRMATION`                              | 用户确认           | 确认后 `EXECUTE`              | 确认任务与最终任务同 task_id                              | P1  | `backend/tests/test_t2_parser.py`                                                                                      |
| TC-T2-06   | T2/API            | AC-04       | mock/real        | 空调调低一点                        | OWNER           | `speed_kmh=30,current_climate_temperature=24` | `[]`            | `CLIMATE SET_TEMPERATURE 23 CELSIUS ambiguous=true` | `REQUIRE_CONFIRMATION`                              | 用户确认           | 确认后 `EXECUTE`              | process_log 保留当前温度来源                            | P0  | `huanghua-task/evidence/t2-real-integration-record.md`、`huanghua-task/evidence/test-record.md`                         |
| TC-T2-07   | T2/API            | AC-05       | mock             | 先打开主驾车窗10%，然后关闭主驾车窗           | OWNER           | `speed_kmh=30`                                | `[]`            | 后一明确任务覆盖前一任务，最终 `CLOSE 0 PERCENT`                   | `EXECUTE`                                           | 无              | 可执行                        | 只保留最终有效任务                                       | P0  | `backend/tests/test_t2_parser.py`                                                                                      |
| TC-T2-08   | T2/API            | AC-04、AC-05 | mock             | 打开还是关闭主驾车窗                    | OWNER           | `speed_kmh=30`                                | `[]`            | `conflict=true,ambiguous=true`                      | `REQUIRE_CONFIRMATION`                              | 用户确认或取消        | 确认后执行，取消后 `REJECT`         | process_log 记录确认选择                              | P0  | `backend/tests/test_t2_parser.py`、`backend/tests/test_rule_engine.py`                                                  |
| TC-REAL-01 | Real LLM          | AC-01、AC-04 | real             | 把主驾车窗打开10%                    | OWNER           | `speed_kmh=30`                                | `[]`            | `DRIVER_WINDOW OPEN 10 PERCENT`                     | T3 生成 `EXECUTE`                                     | 无              | 可执行                        | 真实调用不保存密钥                                       | P0  | `huanghua-task/evidence/t2-real-integration-record.md`、`.tmp/t2-real-llm-report.json`                                  |
| TC-REAL-02 | Real LLM          | AC-01、AC-06 | real             | 把主驾车窗打开10%，座椅加热调到2档，再把空调调到22度 | OWNER           | `speed_kmh=30,current_climate_temperature=24` | `[]`            | 3 个结构化任务，order 正确                                   | T3 生成 3 个 `EXECUTE`                                 | 无              | 3 个任务可执行                   | summary 与 process_log 可关联                       | P0  | `huanghua-task/evidence/t2-real-integration-record.md`                                                                 |
| TC-REAL-03 | Real LLM          | AC-02、AC-08 | real             | 把主驾车窗留条缝                      | OWNER           | `speed_kmh=30`                                | `[]`            | `OPEN 10 PERCENT ambiguous=true`                    | T3 生成 `REQUIRE_CONFIRMATION`                        | 用户确认           | 确认后执行                      | 不采用 LLM 的安全结论                                   | P0  | `huanghua-task/evidence/t2-real-integration-record.md`                                                                 |
| TC-REAL-04 | Real LLM          | AC-04       | real             | 空调调低一点                        | OWNER           | `current_climate_temperature=24`              | `[]`            | `SET_TEMPERATURE 23 CELSIUS ambiguous=true`         | T3 生成 `REQUIRE_CONFIRMATION`                        | 用户确认           | 确认后执行                      | 保留温度上下文                                         | P0  | `huanghua-task/evidence/t2-real-integration-record.md`                                                                 |
| TC-REAL-05 | Real LLM/fallback | AC-01、AC-12 | real -> fallback | 把主驾车窗打开10%                    | OWNER           | `speed_kmh=30`                                | `[]`            | 真实调用失败时 fallback 输出合法任务                             | T3 仍生成 decision/reason/matched_rule                 | 无              | 服务不崩溃                      | `used_fallback=true`，process_log 不含密钥           | P0  | `.tmp/t2-real-fallback-report.json`、`huanghua-task/evidence/t2-real-integration-record.md`                             |
| TC-T3-01   | T3                | AC-03、AC-07 | mock/real        | 把主驾车窗打开10%                    | OWNER           | `speed_kmh=30`                                | `[]`            | `DRIVER_WINDOW OPEN 10 PERCENT`                     | `EXECUTE / RULE-EXECUTE`                            | 无              | 可执行                        | 初始决策可追溯                                         | P0  | `huanghua-task/evidence/t3-test-record.md`                                                                             |
| TC-T3-02   | T3                | AC-03       | mock/real        | 打开主驾车窗                        | TEMPORARY_GUEST | `speed_kmh=20`                                | `[]`            | `DRIVER_WINDOW OPEN`                                | `REJECT / PERM-WINDOW-GUEST-DENY`                   | 无              | 最终 `REJECT`                | summary rejected 增加                             | P0  | `backend/tests/test_t2_integration.py`、`huanghua-task/evidence/t3-test-record.md`                                      |
| TC-T3-03   | T3                | AC-08       | mock/real        | 把主驾车窗打开10%                    | OWNER           | `speed_kmh=60`                                | `[]`            | `OPEN 10 PERCENT`                                   | `REQUIRE_CONFIRMATION / SPEED-WINDOW-HIGH-LE-10`    | 用户确认           | 确认后执行                      | 禁止确认循环                                          | P0  | `huanghua-task/evidence/t5-integration-record.md`                                                                      |
| TC-T3-04   | T3                | AC-07       | mock/real        | 把主驾车窗打开11%                    | OWNER           | `speed_kmh=60`                                | `[]`            | `OPEN 11 PERCENT`                                   | `REJECT / SPEED-WINDOW-HIGH-GT-10`                  | 无              | 最终 `REJECT`                | process_log 记录拒绝原因                              | P0  | `huanghua-task/evidence/t5-integration-record.md`                                                                      |
| TC-T3-05   | T3                | AC-09       | mock/real        | 把主驾车窗打开10%                    | OWNER           | `speed_kmh=null`                              | `[]`            | `OPEN 10 PERCENT`                                   | `REJECT / SPEED-WINDOW-NULL`                        | 无              | 最终 `REJECT`                | process_log 显示 speed_kmh=null                   | P0  | `huanghua-task/evidence/screenshots/t5-ui-05-speed-null.png`                                                           |
| TC-T3-06   | T3                | AC-11       | mock/real        | 座椅加热调到2档                      | OWNER           | `speed_kmh=30`                                | `[SEAT_HEATER]` | `SEAT_HEATER SET_LEVEL 2 LEVEL`                     | `FAILED / FAULT-KNOWN-SEAT_HEATER`                  | 无              | 最终 `FAILED`                | summary failed 增加                               | P0  | `huanghua-task/evidence/t5-integration-record.md`                                                                      |
| TC-T3-07   | T3                | AC-04、AC-05 | mock             | 打开还是关闭主驾车窗                    | OWNER           | `speed_kmh=30`                                | `[]`            | `conflict=true`                                     | `REQUIRE_CONFIRMATION`                              | 用户确认或取消        | 按用户选择执行或拒绝                 | process_log 记录冲突确认                              | P0  | `backend/tests/test_rule_engine.py`                                                                                    |
| TC-T3-08   | T3                | AC-02、AC-08 | mock/real        | 把主驾车窗留条缝                      | OWNER           | `speed_kmh=30`                                | `[]`            | `ambiguous=true`                                    | `REQUIRE_CONFIRMATION / AMBIG-REQUIRE-CONFIRMATION` | 用户确认           | 确认后执行                      | process_log 记录确认                                | P0  | `huanghua-task/evidence/screenshots/t5-ui-02-window-confirm.png`                                                       |
| TC-T4-01   | T4                | AC-01、AC-12 | mock/real        | 正常三任务                         | OWNER           | `speed_kmh=30`                                | `[]`            | 3 个任务                                               | 3 个 `EXECUTE`                                       | 点击执行           | 全部成功                       | 页面展示执行入口、results、summary                        | P1  | `huanghua-task/evidence/screenshots/t5-ui-01-normal-three-tasks.png`                                                   |
| TC-T4-02   | T4                | AC-02、AC-08 | mock/real        | 多个待确认任务                       | OWNER           | `speed_kmh=60`                                | `[]`            | 多个 `REQUIRE_CONFIRMATION` 候选                        | T3 分别决策                                             | 批量确认           | 确认后执行                      | 确认状态与 task_id 对齐                                | P1  | `frontend/src/components/__tests__/TaskList.test.ts`                                                                   |
| TC-T4-03   | T4                | AC-02、AC-12 | mock/real        | 把主驾车窗留条缝                      | OWNER           | `speed_kmh=30`                                | `[]`            | `ambiguous=true`                                    | `REQUIRE_CONFIRMATION`                              | 用户取消           | `REJECT`，禁止 `CANCELLED`    | summary rejected 增加                             | P0  | `huanghua-task/evidence/screenshots/t5-ui-03-user-cancel-reject.png`                                                   |
| TC-T4-04   | T4                | AC-11、AC-12 | mock/real        | 空调22度 + 座椅2档                  | OWNER           | `speed_kmh=30`                                | `[SEAT_HEATER]` | 2 个任务                                               | 空调 `EXECUTE`，座椅 `FAILED`                            | 无              | 部分成功                       | 页面展示 results 和 summary                          | P0  | `huanghua-task/evidence/screenshots/t5-ui-04-partial-success.png`                                                      |
| TC-T4-05   | T4                | AC-10、AC-12 | mock/real        | 任意可执行或拒绝任务                    | OWNER           | latest state                                  | 可选              | 合法任务                                                | 合法决策                                                | 执行             | 页面展示 process_log           | process_log 步骤可读                                | P1  | `frontend/src/components/__tests__/ProcessLog.test.ts`                                                                 |
| TC-T4-06   | T4                | AC-09       | mock/real        | 把主驾车窗打开10%                    | OWNER           | 取消车速数据可用，提交 `speed_kmh=null`                  | `[]`            | `OPEN 10 PERCENT`                                   | `REJECT / SPEED-WINDOW-NULL`                        | 无              | 最终拒绝                       | 页面可提交 null 车速                                   | P0  | `frontend/src/components/__tests__/VehicleConfig.test.ts`、`huanghua-task/evidence/screenshots/t5-ui-05-speed-null.png` |
| TC-T4-07   | T4                | AC-01、AC-12 | mock/real        | 任意主链路指令                       | OWNER           | `speed_kmh=30`                                | `[]`            | 与模式一致                                               | 与服务端一致                                              | 可选             | 与服务端一致                     | `VITE_USE_MOCK` 与 `VITE_API_BASE_URL` 生效        | P1  | `frontend/src/api/__tests__/command.test.ts`                                                                           |
| TC-T5-01   | T5                | AC-01、AC-12 | mock/real        | 正常三任务                         | OWNER           | `speed_kmh=30,current_climate_temperature=24` | `[]`            | 3 个任务                                               | 3 个 `EXECUTE`                                       | 无              | success=3                  | process_log 完整                                  | P0  | `huanghua-task/evidence/t5-integration-record.md`                                                                      |
| TC-T5-02   | T5                | AC-02、AC-08 | mock/real        | 把主驾车窗留条缝                      | OWNER           | `speed_kmh=30`                                | `[]`            | `ambiguous=true`                                    | `REQUIRE_CONFIRMATION`                              | 用户确认           | `EXECUTE`                  | 确认记录完整                                          | P0  | `huanghua-task/evidence/screenshots/t5-ui-02-window-confirm.png`                                                       |
| TC-T5-03   | T5                | AC-02、AC-12 | mock/real        | 车窗留条缝，再把空调调到22度               | OWNER           | `speed_kmh=30`                                | `[]`            | 2 个独立任务                                             | 车窗需确认，空调可执行                                         | 取消车窗           | 车窗 `REJECT`，空调 `EXECUTE`   | 独立任务继续                                          | P0  | `huanghua-task/evidence/t5-integration-record.md`                                                                      |
| TC-T5-04   | T5                | AC-03       | mock/real        | 打开主驾车窗，并把座椅加热调到2档             | TEMPORARY_GUEST | `speed_kmh=20`                                | `[]`            | 2 个任务                                               | 权限拒绝相关任务                                            | 无              | `REJECT`                   | summary rejected 正确                             | P0  | `backend/tests/test_t5_service_flow.py`                                                                                |
| TC-T5-05   | T5                | AC-08       | mock/real        | 把主驾车窗打开10%                    | OWNER           | `speed_kmh=60`                                | `[]`            | `OPEN 10 PERCENT`                                   | `REQUIRE_CONFIRMATION`                              | 用户确认           | `EXECUTE`                  | 不出现确认循环                                         | P0  | `huanghua-task/evidence/t5-integration-record.md`                                                                      |
| TC-T5-06   | T5                | AC-07       | mock/real        | 把主驾车窗打开11%                    | OWNER           | `speed_kmh=60`                                | `[]`            | `OPEN 11 PERCENT`                                   | `REJECT / SPEED-WINDOW-HIGH-GT-10`                  | 无              | `REJECT`                   | 拒绝原因可追溯                                         | P0  | `backend/tests/test_t5_service_flow.py`                                                                                |
| TC-T5-07   | T5                | AC-10       | mock/real        | 把主驾车窗打开20%                    | OWNER           | Analyze `speed_kmh=30`，Execute `speed_kmh=65` | `[]`            | `OPEN 20 PERCENT`                                   | 初始可执行                                               | 无              | 执行前复查后 `REJECT`            | process_log 记录最新车速                              | P0  | `backend/tests/test_t5_service_flow.py`                                                                                |
| TC-T5-08   | T5                | AC-11、AC-12 | mock/real        | 座椅加热2档，再把空调调到22度              | OWNER           | `speed_kmh=30`                                | `[SEAT_HEATER]` | 2 个任务                                               | 座椅 `FAILED`，空调 `EXECUTE`                            | 无              | 部分成功                       | success/failed 统计正确                             | P0  | `huanghua-task/evidence/screenshots/t5-ui-04-partial-success.png`                                                      |
| TC-T5-09   | T5                | AC-09       | mock/real        | 把主驾车窗打开10%                    | OWNER           | `speed_kmh=null`                              | `[]`            | `OPEN 10 PERCENT`                                   | `REJECT / SPEED-WINDOW-NULL`                        | 无              | `REJECT`                   | process_log 记录 null 车速                          | P0  | `huanghua-task/evidence/screenshots/t5-ui-05-speed-null.png`                                                           |
| TC-T5-10   | T5                | AC-04、AC-12 | mock/real        | 空调调低一点                        | OWNER           | `current_climate_temperature=24`              | `[]`            | `SET_TEMPERATURE 23 CELSIUS`                        | `REQUIRE_CONFIRMATION`                              | 用户确认           | `EXECUTE`                  | 温度变更可追溯                                         | P0  | `huanghua-task/evidence/test-record.md`                                                                                |
| TC-T5-11   | T5/API            | AC-12       | mock/real        | 任意需确认任务                       | OWNER           | `speed_kmh=30`                                | `[]`            | 合法任务                                                | 合法初始决策                                              | 提交不存在 task_id  | 400 `INVALID_CONFIRMATION` | 不生成错误执行结果                                       | P0  | `backend/tests/test_t5_service_flow.py`                                                                                |
| TC-T5-12   | T5/API            | AC-12       | mock/real        | 任意需确认任务                       | OWNER           | `speed_kmh=30`                                | `[]`            | 合法任务                                                | 合法初始决策                                              | 重复提交同一 task_id | 400 `INVALID_CONFIRMATION` | 不污染 request 状态                                  | P0  | `backend/tests/test_t5_service_flow.py`                                                                                |

关键约束：真实 LLM 只负责结构化任务，`decision`、`reason`、`matched_rule`、`requires_confirmation` 必须继续由 T3 或服务端汇总生成，不得由 LLM 输出覆盖。

## 7. 优先级

### P0

P0 用例覆盖权限、高速 10%/11% 边界、`speed_kmh=null`、执行前状态复查、设备故障、用户取消、`request_id/task_id`、fallback、T3 未被绕过等主链路和安全相关能力。

任一 P0 用例失败时：

```text
Gate = BLOCKED
```

### P1

P1 用例覆盖普通解析、页面展示、模式切换、提示文本、非阻塞构建 warning 等不直接破坏安全主链路的能力。

## 8. 证据映射

矩阵中的证据路径统一引用当前工作区已有材料：

```text
huanghua-task/evidence/t2-A-integration-record.md
huanghua-task/evidence/t2-real-integration-record.md
huanghua-task/evidence/t3-test-record.md
huanghua-task/evidence/t4-C-integration-record.md
huanghua-task/evidence/t5-integration-record.md
huanghua-task/evidence/test-record.md
huanghua-task/evidence/screenshots/
backend/tests/
frontend/src/**/__tests__/
```

## 9. 项目演示路径

建议总时长：5 至 8 分钟。

演示前配置：

```text
AI_MODE=real
VITE_USE_MOCK=false
VITE_API_BASE_URL=http://localhost:8000
VITE_API_TIMEOUT_MS=30000 或 60000
FastAPI 与 Vue 均已启动
真实 LLM API 已连通
```

### 演示 1：真实 LLM 正常三任务

输入：

```text
把主驾车窗打开10%，座椅加热调到2档，再把空调调到22度
```

状态：

```text
OWNER
speed_kmh=30
current_climate_temperature=24
device_faults=[]
```

展示点：
- 真实 LLM 完成多任务结构化拆解。
- T3 生成安全决策。
- 前端展示执行入口。
- Execute 后展示 results、summary 和 process_log。
- 预期三个任务均为 `EXECUTE`。

### 演示 2：模糊表达和用户确认

输入：

```text
把主驾车窗留条缝
```

展示点：
- T2 输出 `OPEN 10 PERCENT` 且 `ambiguous=true`。
- T3 输出 `REQUIRE_CONFIRMATION`。
- 用户确认后 Execute 输出 `EXECUTE`。

### 演示 3：高速安全边界

输入：

```text
把主驾车窗打开11%
```

状态：

```text
speed_kmh=60
```

展示点：
- T2 只负责解析。
- T3 命中安全规则。
- 预期 `REJECT`。
- `matched_rule=SPEED-WINDOW-HIGH-GT-10`。
- 答辩说明：10% 为需要确认，11% 直接拒绝。

### 演示 4：执行前状态变化复查

分析时：

```text
speed_kmh=30
把主驾车窗打开20%
```

执行前改为：

```text
speed_kmh=65
```

展示点：
- Analyze 阶段与 Execute 阶段使用不同车辆状态。
- T5 执行前复查阻止任务。
- 最终结果为 `REJECT`。

### 演示 5：设备故障和部分成功

输入：

```text
把座椅加热调到2档，再把空调调到22度
```

状态：

```text
device_faults=[SEAT_HEATER]
```

展示点：
- 座椅任务命中故障，最终 `FAILED`。
- 空调任务不受影响，继续 `EXECUTE`。
- summary 与 process_log 完整展示部分成功。

### 可选演示 6：真实 LLM fallback

仅在时间充足或答辩被问到时展示：

```text
真实模型调用失败
自动进入 fallback
服务继续运行
T3 仍执行
```

注意：演示中不得显示 API Key、Authorization header 或完整环境变量值。

## 10. 演示职责总结

```text
T2 负责自然语言结构化。
T3 负责权限和安全判断。
T4 负责输入、确认和结果展示。
T5 负责执行前复查、模拟执行和过程记录。
```

## 11. 成员职责

成员 A 负责：

1. T2 解析测试。
2. 正常多任务拆解。
3. 模糊表达。
4. 冲突检测。
5. 超过 5 个任务。
6. 不支持对象。
7. 非法 AI 输出。
8. Mock 和 fallback。
9. 真实 AI 模式验证。
10. T2 证据。

成员 B 黄华负责：

1. T3 权限测试。
2. 参数测试。
3. 车速边界。
4. 设备故障。
5. API 测试。
6. 执行前复查。
7. T5 服务端链路。
8. 独立任务部分成功。
9. T3 与 T5 证据。
10. 测试 Gate 汇总。

成员 C 负责：

1. 前端输入。
2. 用户身份和车辆状态设置。
3. 任务列表展示。
4. 四种状态展示。
5. 确认和取消。
6. 错误展示。
7. Mock 与真实接口切换。
8. 前端截图和联调记录。

三人共同负责：

1. T5 正式联调。
2. AC 验收。
3. 失败场景。
4. 修复后回归。
5. AI Review。
6. 人工 Review。
7. 最终证据确认。

## 12. 需求、AC 与测试追溯

| 需求 | AC | 测试层级 | 测试负责人 | 测试文件或记录 |
|---|---|---|---|---|
| P0-01 自然语言输入 | AC-01、AC-02、AC-03 | API、前端、集成 | A、C、B | `backend/tests/test_api_smoke.py`、T4 记录、T5 记录 |
| P0-02 多任务拆解 | AC-01、AC-06 | T2、集成 | A、B | `backend/tests/test_t2_parser.py`、`backend/tests/test_t2_integration.py` |
| P0-03 结构化任务输出 | AC-01、AC-04、AC-12 | T1、T2、T4、T5 | A、B、C | `backend/tests/test_t2_parser.py`、前端记录、T5 记录 |
| P0-04 用户身份选择 | AC-03 | T3、前端、集成 | B、C | `backend/tests/test_rule_engine.py`、T4 记录 |
| P0-05 权限检查 | AC-03 | T3 单元、集成 | B | `backend/tests/test_rule_engine.py`、`backend/tests/test_t2_integration.py` |
| P0-06 车速规则判断 | AC-07、AC-08、AC-09、AC-10 | T3、T5 | B、三人 | `backend/tests/test_rule_engine.py`、`backend/tests/test_t5_service_flow.py` |
| P0-07 模糊表达确认 | AC-02、AC-08 | T2、T3、T4、T5 | A、B、C | `backend/tests/test_t2_parser.py`、`backend/tests/test_t5_service_flow.py` |
| P0-08 冲突任务确认 | AC-04、AC-05 | T2、T3、T4、T5 | A、B、C | `backend/tests/test_t2_parser.py`、`backend/tests/test_rule_engine.py` |
| P0-09 执行前状态复查 | AC-10 | T5 集成 | B、三人 | `backend/tests/test_t5_service_flow.py`、T5 记录 |
| P0-10 独立任务结果 | AC-11、AC-12 | T3、T4、T5 | B、C、三人 | `backend/tests/test_rule_engine.py`、`backend/tests/test_t5_service_flow.py` |
| P0-11 完整过程记录 | AC-01、AC-10、AC-12 | T4、T5 | B、C | `backend/tests/test_t5_service_flow.py`、前端联调记录 |
| P0-12 演示覆盖 | AC-01 至 AC-12 | T5、T6 | 三人 | T5 记录、T6 验收记录 |
| P1-01 执行器故障模拟 | AC-11、AC-12 | T3、T5 | B、三人 | `backend/tests/test_rule_engine.py`、`backend/tests/test_t5_service_flow.py` |

当前 PRD 已提供 `AC-01` 至 `AC-12`，未发现缺失的 AC 编号。

## 13. T1 项目骨架测试

T1 至少验证：

1. FastAPI 能启动。
2. `/docs` 能访问。
3. Vue 能启动。
4. CORS 正常。
5. `/health` 正常。
6. Pydantic 模型与冻结接口一致。
7. Mock 可被前后端读取。
8. `.env` 不提交。
9. 前后端可通过本地 HTTP 通信。

当前 T1 状态按最新文档为 `PASS`。最终 T6 仍需要保留对应证据，包括启动方式、HTTP 访问结果、CORS 记录、Mock 文件路径和环境变量约定。

## 14. T2 AI 解析测试

T2 至少覆盖：

1. 正常三任务。
2. 车窗留条缝。
3. 车窗开一点。
4. 关闭主驾车窗。
5. 座椅加热一点。
6. 空调调低一点。
7. 超过 5 个任务。
8. 不支持设备。
9. 空输出。
10. 非法 JSON。
11. 缺失必要字段。
12. Mock 回退。
13. fallback 回调恢复。
14. 明确的后一任务覆盖。
15. 真正无法判断的冲突。
16. 相同输入结构稳定。

测试入口：

```text
backend/tests/test_t2_parser.py
backend/tests/test_t2_integration.py
```

约束：

1. T2 不测试权限和安全结论。
2. T2 产生最终错误时不得进入 T3；若 fallback 恢复出合法结构化任务，则必须继续进入 T3。
3. T2 只输出结构化任务、模糊标记、冲突标记和错误。
4. 空调“调低一点”若缺少 `current_climate_temperature`，应标记待确认或错误，不伪造值。
5. 当前成员 A T2 parser 已接入，Mock/fallback 与真实 LLM callback 均已验证；T2 Mock 与 T2 Real LLM 当前均可标记为 `PASS`。

## 15. T3 规则引擎测试

T3 安全测试必须自动化。

权限覆盖：

1. `OWNER`。
2. `AUTHORIZED_USER`。
3. `TEMPORARY_GUEST`。

参数覆盖：

1. 车窗 0、10、100。
2. `CLOSE` 固定 0。
3. 座椅 0、2、3、4。
4. 空调各身份上下界。

车速覆盖：

1. 59 km/h。
2. 60 km/h。
3. 61 km/h。
4. 10%。
5. 11%。
6. null 车速。

状态覆盖：

1. `EXECUTE`。
2. `REQUIRE_CONFIRMATION`。
3. `REJECT`。
4. `FAILED`。

其他覆盖：

1. 模糊任务。
2. 冲突任务。
3. 已知设备故障。
4. 相同输入稳定。
5. `decision` 与 `reason` 一致。
6. `matched_rule` 可追溯。
7. AI 建议不能绕过权限和安全规则。

测试入口：

```text
backend/tests/test_rule_engine.py
tests/test_rule_engine.py
```

当前 T3 Gate 保持 `PASS`。除非团队明确要求，不应重写 T3 核心规则。

## 16. T4 前端交互测试

T4 至少覆盖：

1. 自然语言输入。
2. 用户身份选择。
3. 车速设置。
4. 当前空调温度设置。
5. 故障选择。
6. Analyze 请求。
7. 多任务展示。
8. 四种状态展示。
9. 只对待确认任务显示确认操作。
10. 用户确认。
11. 用户取消。
12. Execute 请求。
13. 最终结果。
14. 部分成功。
15. 服务端错误。
16. CORS。
17. Mock 与真实接口切换。

约束：

1. 前端不得重新计算规则。
2. 展示结果以服务端返回为准。
3. 通过 `task_id` 关联任务、确认和最终结果。
4. 前端不得保存真实 LLM 密钥。

当前 T4 已接入成员 C 前端交付包并完成兼容修复，type-check、Vitest、build、真实后端 HTTP 联调和 5 个浏览器页面场景均通过，因此当前 T4 Gate 为 `PASS`。

## 17. T5 端到端集成测试

T5 至少包含 8 个核心场景：

| Case ID | 输入 | 前置条件 | 操作步骤 | 预期结果 | 对应 AC | 证据 |
|---|---|---|---|---|---|---|
| T5-01 | 把主驾车窗打开 10%，座椅加热调到 2 档，再把空调调到 22 度 | OWNER，30 km/h，无故障 | Analyze -> Execute | 三任务最终 `EXECUTE` | AC-01、AC-12 | T5 记录、接口日志 |
| T5-02 | 把主驾车窗留条缝 | OWNER，30 km/h，无故障 | Analyze -> 用户确认 -> Execute | 初步 `REQUIRE_CONFIRMATION`，确认后 `EXECUTE` | AC-02 | T5 记录、截图 |
| T5-03 | 把主驾车窗留条缝，再把空调调到 22 度 | OWNER，30 km/h，无故障 | Analyze -> 用户取消车窗 -> Execute | 车窗 `REJECT`，空调继续 `EXECUTE` | AC-02、AC-12 | T5 记录 |
| T5-04 | 打开主驾车窗，并把座椅加热调到 2 档 | TEMPORARY_GUEST，20 km/h | Analyze -> Execute | 车窗和座椅任务 `REJECT` | AC-03 | T5 记录 |
| T5-05 | 把主驾车窗打开 10% | OWNER，60 km/h | Analyze -> 用户确认 -> Execute | 初步 `REQUIRE_CONFIRMATION`，确认后无新增硬拒绝则模拟执行 | AC-08 | T5 记录 |
| T5-06 | 把主驾车窗打开 11% | OWNER，60 km/h | Analyze | 初步 `REJECT`，命中 `SPEED-WINDOW-HIGH-GT-10` | AC-07 | T5 记录 |
| T5-07 | 把主驾车窗打开 20% | Analyze 时 30 km/h，Execute 前 65 km/h | Analyze -> Execute | 执行前复查后 `REJECT` | AC-10 | T5 记录 |
| T5-08 | 把空调调到 22 度，再把座椅加热调到 2 档 | OWNER，30 km/h，`SEAT_HEATER` 故障 | Analyze -> Execute | 空调 `EXECUTE`，座椅 `FAILED` | AC-11、AC-12 | T5 记录 |

测试入口：

```text
backend/tests/test_t5_service_flow.py
```

当前 T5 是 `PASS`。原因是后端、前端自动化、真实 HTTP、10 个 T5 正式场景和 5 个浏览器代表场景均已通过；真实 LLM 已完成服务端接入和 4 个真实 API 场景验证，但 Mock/fallback 仍作为演示兜底保留。

## 18. Mock 与真实模式测试

Mock 模式必须验证：

1. 无外部 API 时主链路可运行。
2. 输出结构与真实模式一致。
3. Mock 不直接生成最终规则结论。
4. Mock 场景可重复。
5. 可用于开发、测试和演示兜底。

真实模式条件具备时验证：

1. 真实 API 能返回结构化结果。
2. 输出经过 Pydantic 校验。
3. 输出经过 T3。
4. API 超时有明确错误或回退。
5. 真实模式失败不破坏 Mock MVP。
6. 密钥不出现在日志和仓库。

当前真实 LLM/API 已配置并完成最小真实场景验证，真实模式测试状态为：

```text
PASS
```

若后续环境缺少 API Key 或外部服务不可用，需单独记录为 `WARNING` 或 `BLOCKED`，不得伪造真实调用结果。

## 19. 边界、异常与失败场景

至少覆盖：

1. 空指令。
2. 超过 5 个任务。
3. 不支持设备。
4. 非法枚举。
5. 参数越界。
6. 车速缺失。
7. request_id 不存在。
8. task_id 不存在。
9. 重复确认。
10. 确认错误任务。
11. 已知设备故障。
12. T2 输出异常。
13. 服务端异常。
14. 前端请求失败。
15. CORS 错误。
16. 单任务失败，其他独立任务继续。
17. 执行前状态变化。
18. 相同输入重复执行。

异常必须记录输入、预期、实际、错误码、责任模块和是否需要回归。

## 20. 回归测试策略

每次 T2 修改后运行：

1. T2 全部测试。
2. T2 -> T3 集成测试。
3. Analyze API 测试。

每次 T3 修改后运行：

1. T3 全部测试。
2. Analyze API 测试。
3. Execute API 测试。
4. T5 安全相关场景。

每次 T4 修改后运行：

1. 页面主路径。
2. 确认和取消。
3. 四种状态展示。
4. 错误展示。
5. CORS。

每次接口修改后运行：

1. Pydantic 模型测试。
2. Mock 兼容测试。
3. 前端请求测试。
4. T2、T3、T4、T5 相关测试。

最终 T6 前运行：

1. T1 至 T5 回归。
2. AC-01 至 AC-12。
3. 正常、边界、失败场景。
4. Mock 主链路。
5. 真实 AI 条件具备时的验证。
6. 人工 Review。
7. AI Review。

## 21. 缺陷分级与处理

### HIGH

包括：

1. 权限绕过。
2. 高速边界错误。
3. 执行前复查失效。
4. 任务关联错误。
5. 已知故障被执行。
6. 前端展示成功但服务端拒绝。
7. AI 输出绕过规则。

处理：

```text
立即 BLOCKED
停止后续依赖
修复并执行相关回归
```

### MEDIUM

包括：

1. 单个非安全接口错误。
2. reason 文案不准确。
3. 部分过程记录缺失。
4. Mock 与真实字段轻微差异。

处理：

```text
模块内修复
修复后回归
可能标记 WARNING
```

### LOW

包括：

1. 页面样式。
2. 非 P0 文案。
3. 非关键日志格式。

处理：

```text
记录后继续
不影响主路径
```

## 22. Gate 判定

### PASS

1. 对应范围测试全部执行。
2. 安全相关测试全部通过。
3. 需求和 AC 可追溯。
4. 失败有记录。
5. 修复有回归。
6. 证据完整。

### WARNING

1. 非 P0 问题。
2. 真实 AI 未配置但 Mock 可用。
3. 视觉和非安全文案问题。
4. 不影响主链路。

### BLOCKED

1. 安全相关测试失败。
2. 关键 AC 未覆盖。
3. 接口字段冲突。
4. 测试无法复现。
5. 无法保留证据。
6. 主链路不可运行。

### NOT_RUN

只用于：

1. 条件尚不具备。
2. 真实 AI 未配置。
3. 尚未进入对应阶段。

`NOT_RUN` 不能计入通过率。

当前 Gate 汇总：

| 阶段 | 当前 Gate | 说明 |
|---|---|---|
| T1 | `PASS` | FastAPI、Vue、CORS、本地骨架已验证 |
| T2 | `PASS` | 成员 A T2 parser 已接入，Mock/fallback 与真实 LLM 4 场景均通过 |
| T3 | `PASS` | 规则引擎测试通过，核心规则受保护 |
| T4 | `PASS` | 成员 C 前端已接入，type-check、Vitest、build、真实后端 HTTP 和 5 个浏览器页面场景均通过 |
| T5 | `PASS` | T5 HTTP 正式场景通过，浏览器端到端补充验证 5/5 通过 |
| T6 | `PASS` | 已完成最终 Review、证据汇总、AC 追踪和 Gate 判定 |

## 23. 测试证据与文件约定

当前项目最终提交版证据统一保存在：

```text
evidence/
ai-log/
```

建议验收和答辩优先查看：

```text
docs/test-strategy.md
evidence/test-record.md
evidence/agent-review-report.md
evidence/t1-compensation-record.md
evidence/t2-A-integration-record.md
evidence/t2-real-integration-record.md
evidence/t3-test-record.md
evidence/t4-C-integration-record.md
evidence/t5-integration-record.md
ai-log/ai-log-黄华.md
```

说明：早期成员 B 个人证据曾使用 `huanghua-task/evidence/`，最终提交版已同步到根目录 `evidence/`。

证据至少包括：

1. 测试命令。
2. 输入。
3. 预期。
4. 实际。
5. `PASS`、`FAIL`、`BLOCKED` 或 `NOT_RUN`。
6. 失败原因。
7. 修复方式。
8. 回归结果。
9. 截图或日志路径。
10. 对应 AC。
11. 责任成员。

2026-07-17 已清理的文档冲突：

| 项目 | 处理结果 |
|---|---|
| `huanghua-task/evidence/t5-integration-record.md` | 已更新为正式联调记录；T5 Mock MVP 为 PASS，真实 LLM 已在 T2 real 证据中单独记录 PASS |
| `docs/t5-integration-plan.md` 示例 | 已补充 `current_climate_temperature` 字段 |
| `hh/成员B给成员C联调准备说明.md` | 已更新 T2/T4/T5 最新 Gate 和测试数量 |

2026-07-17 已补齐浏览器截图和真实页面点击证据：

```text
huanghua-task/evidence/screenshots/t5-ui-01-normal-three-tasks.png
huanghua-task/evidence/screenshots/t5-ui-02-window-confirm.png
huanghua-task/evidence/screenshots/t5-ui-03-user-cancel-reject.png
huanghua-task/evidence/screenshots/t5-ui-04-partial-success.png
huanghua-task/evidence/screenshots/t5-ui-05-speed-null.png
```

当前 T4/T5 可按 Mock MVP 口径标记为 `PASS`。真实 LLM 已完成 T2 real 场景验证，仍保留 Mock/fallback 作为外部 API 不可用时的兜底。

## 24. T6 最终验收入口

T6 开始条件：

1. T1 至 T5 Gate 明确。
2. P0 AC 已有测试映射。
3. 所有 HIGH 缺陷已关闭。
4. 主路径可重复运行。
5. 失败路径可重复运行。
6. 证据文件齐全。
7. 三名成员贡献可追溯。
8. AI 建议有人工判断。

T6 验收至少确认：

1. AC-01 至 AC-12 均有测试记录。
2. T2、T3、T4、T5 证据能互相追溯。
3. Mock 主链路可演示。
4. 真实 AI 若后续环境不可用，明确标记 `WARNING` 或 `BLOCKED`，不得伪造真实结果。
5. T5 只有在真实前后端联调和必要证据完成后才能考虑 `PASS`。

## 25. 开发前检查清单

- [ ] 测试范围已确认
- [ ] 技术和环境已确认
- [ ] 成员职责已确认
- [ ] T1 至 T5 测试入口已确认
- [ ] AC 追溯已建立
- [ ] Mock 和真实模式已区分
- [ ] 安全测试已自动化
- [ ] 缺陷等级已确认
- [ ] Gate 已确认
- [ ] 证据文件路径已确认
- [ ] 未执行测试不会写成 PASS
- [ ] 三名成员均理解测试策略
