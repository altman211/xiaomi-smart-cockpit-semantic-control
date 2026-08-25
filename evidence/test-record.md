# 测试执行总记录

 
记录日期：2026-07-17  
工作区：`D:\hh\day5`

## 1. 本轮目标

根据“ T2T3T4 正式联调并关闭 T5 ”提示词，对当前项目执行一次完整回归和本地联调验证，确认 T2 -> T3 -> T4 -> T5 主链路状态。

## 2. 后端测试

命令：

```text
python -m pytest backend/tests
```

结果：

```text
73 passed, 1 warning
```

拆分：

| 文件 | 用例数 | 通过 | 失败 |
|---|---:|---:|---:|
| `backend/tests/test_api_smoke.py` | 10 | 10 | 0 |
| `backend/tests/test_rule_engine.py` | 25 | 25 | 0 |
| `backend/tests/test_t2_integration.py` | 10 | 10 | 0 |
| `backend/tests/test_t2_parser.py` | 16 | 16 | 0 |
| `backend/tests/test_t5_service_flow.py` | 12 | 12 | 0 |

命令：

```text
python -m unittest discover -s tests -p "test_*.py"
```

结果：

```text
Ran 25 tests
OK
```

## 3. 前端测试

命令：

```text
npm run type-check
npm run test:run -- --reporter=verbose
npm run build
```

结果：

| 验证项 | 结果 |
|---|---|
| type-check | 通过 |
| Vitest | 7 个测试文件，21 个用例，21 passed |
| build | 通过 |

备注：build 存在 Vite chunk size warning，不影响功能验证。

## 4. 本地服务验证

| 项目 | 结果 |
|---|---|
| 后端 `/health` | HTTP 200，`status=ok` |
| CORS | `http://localhost:5173` 放行 |
| 前端页面 | HTTP 200，包含 `id="app"` |
| 后端地址 | `http://127.0.0.1:8000` |
| 前端地址 | `http://127.0.0.1:5173` |

## 5. T5 正式 HTTP 场景

命令：

```text
python .tmp\t5_formal_verify.py
```

结果：

```text
10 total
10 passed
0 failed
```

覆盖：

- 正常三任务。
- 模糊车窗确认。
- 用户取消后其他任务继续。
- 临时访客权限拒绝。
- 高速 10% 确认。
- 高速 11% 拒绝。
- 执行前速度变化复查。
- 设备故障和部分成功。
- 缺失车速拒绝。
- 当前温度 24℃ 时“空调调低一点”输出 23℃。

## 6. 浏览器人工证据

历史说明：上一轮浏览器插件无可用实例：

```text
agent.browsers.list() = []
```

2026-07-17 已使用本机 Microsoft Edge 和 CDP 自动点击真实页面补齐证据。

运行环境：

```text
前端：http://localhost:5173
后端：http://127.0.0.1:8000
AI_MODE=mock
VITE_USE_MOCK=false
VITE_API_BASE_URL=http://localhost:8000
```

| Case ID | 需求和 AC      | 输入                            | 预期                                                     | 实际                                                          | 状态   | 截图                                                        | 责任成员 |
| ------- | ----------- | ----------------------------- | ------------------------------------------------------ | ----------------------------------------------------------- | ---- | --------------------------------------------------------- | ---- |
| UI-01   | AC-01、AC-12 | 把主驾车窗打开10%，座椅加热调到2档，再把空调调到22度 | 三任务执行成功，summary success = 3，process_log 可见             | 页面展示 3 个执行成功、summary success = 3、process_log                | PASS | `huanghua-task/evidence/screenshots/t5-ui-01-normal-three-tasks.png` | B 黄华 |
| UI-02   | AC-02、AC-08 | 把主驾车窗留条缝                      | 页面展示需确认，确认后执行成功                                        | 页面展示 `REQUIRE_CONFIRMATION`，确认后 `EXECUTE`，process_log       | PASS | `huanghua-task/evidence/screenshots/t5-ui-02-window-confirm.png`     | B 黄华 |
| UI-03   | AC-02、AC-12 | 把主驾车窗留条缝                      | 用户取消后展示 `REJECT`，不得出现 `CANCELLED`                      | 页面展示 `REJECT` 和“用户取消确认”，未出现 `CANCELLED`                     | PASS | `huanghua-task/evidence/screenshots/t5-ui-03-user-cancel-reject.png` | B 黄华 |
| UI-04   | AC-11、AC-12 | 把空调调到22度，再把座椅加热调到2档，座椅故障      | 空调成功，座椅失败，summary 统计正确                                 | 页面展示空调 `EXECUTE`、座椅 `FAILED`，summary success = 1、failed = 1 | PASS | `huanghua-task/evidence/screenshots/t5-ui-04-partial-success.png`    | B 黄华 |
| UI-05   | AC-09       | 把主驾车窗打开10%，车速不可用              | 提交 `speed_kmh=null`，车窗 `REJECT`，命中 `SPEED-WINDOW-NULL` | 页面 process_log 显示 `speed_kmh=null`，最终 `REJECT`              | PASS | `huanghua-task/evidence/screenshots/t5-ui-05-speed-null.png`         | B 黄华 |
|         |             |                               |                                                        |                                                             |      |                                                           |      |

脚本报告：

```text
D:\hh\day5\.tmp\t4t5-browser-ui-report.json
```

## 7. 本轮结论

| 阶段 | Gate |
|---|---|
| T1 | `PASS` |
| T2 | `PASS` |
| T3 | `PASS` |
| T4 | `PASS` |
| T5 | `PASS` |
| T6 | `PASS` |

T4/T5 已补齐浏览器真实页面证据。2026-07-17 已补充 T2 real LLM 接入和 4 个真实 API 场景验证，T2 Mock 与 T2 Real LLM 均为 PASS；Mock/fallback 仍保留为外部 API 不可用时的兜底。

## 8. 2026-07-17 T2 真实 LLM 接入增量记录

本轮按“接入真实大模型 API 并保留 MockFallback”提示词完成后端真实 LLM callback 接入，并保留 `AI_MODE=mock` 与 fallback。

新增证据：
```text
huanghua-task/evidence/t2-real-integration-record.md
.tmp/t2-real-llm-report.json
.tmp/t2-real-fallback-report.json
```

环境状态：
| 项目 | 状态 |
|---|---|
| `AI_MODE=mock` | 默认可用，不调用外部 API |
| `AI_MODE=real` | 已完成真实 API 最小验证 |
| API Key | 已加载，未在日志和证据中输出值 |
| `LLM_BASE_URL` | 已加载或使用服务端默认值 |
| `LLM_MODEL` | 已加载 |

真实 API 最小验证：
| Case ID | 结果 |
|---|---|
| REAL-01 单任务：把主驾车窗打开10% | PASS，真实调用成功，未 fallback |
| REAL-02 多任务：车窗 + 座椅 + 空调 | PASS，真实调用成功，未 fallback |
| REAL-03 模糊表达：车窗留条缝 | PASS，真实调用成功，未 fallback |
| REAL-04 相对温度：空调调低一点 | PASS，真实调用成功，未 fallback |

fallback 验证：
| 场景 | 结果 |
|---|---|
| real callback 抛出 `LlmClientError` | PASS，`used_fallback=true`，服务正常，T3 继续执行 |

本轮回归：
| 项目 | 结果 |
|---|---|
| T2/LLM 局部 pytest | 28 passed |
| 后端全量 pytest | 85 passed，0 failed，1 warning |
| 原始 T3 unittest | 25 passed，0 failed |
| 前端 type-check | passed |
| 前端 Vitest | 7 个测试文件，21 passed |
| 前端 build | passed，存在 Vite chunk size warning |

最新 Gate：
| 阶段 | Gate |
|---|---|
| T2 Mock | `PASS` |
| T2 Real LLM | `PASS` |
| T3 | `PASS` |
| T4 | `PASS` |
| T5 | `PASS` |
| T6 | `PASS` |

剩余 WARNING：
- 真实模型响应耗时约 10-19 秒。
- 后端 pytest 保留 1 个 Starlette/FastAPI TestClient 环境 warning。
- Vite build 存在 chunk size warning。

## 9. 2026-07-17 T6 最终验收 Review 增量记录

本轮按“ T6 最终验收 Review 与证据汇总 ”提示词执行最终验收，不修改业务代码，只做 Review、证据汇总和 Gate 收口。

最新回归命令与结果：

| 项目 | 命令 | 结果 |
|---|---|---|
| 后端全量 pytest | `python -m pytest backend/tests -q` | 85 passed，1 warning |
| 原始 T3 unittest | `python -m unittest discover -s tests -p "test_*.py"` | 25 passed |
| 前端 type-check | `npm run type-check` | passed |
| 前端 Vitest | `npm run test:run -- --reporter=verbose` | 7 files，21 passed |
| 前端 build | `npm run build` | passed，存在 Vite chunk size warning |

T6 Review 结论：

| 项目 | 结论 |
|---|---|
| P0 问题 | 0 个未关闭 |
| P1 问题 | 0 个未关闭 |
| P2/WARNING | 真实 LLM 耗时波动、Starlette TestClient warning、Vite chunk size warning |
| 密钥检查 | 只记录环境变量名称和加载状态，不记录真实值 |
| 最终 Gate | T1、T2 Mock、T2 Real LLM、T3、T4、T5、T6 均为 PASS |

新增证据：

```text
huanghua-task/evidence/review-record.md
```

## 10. 2026-07-17 AI 审查模板复核与 CORS 修复记录

本轮参考 `D:\hh\day4\project3\agent_review_report_1.md` 的审查模板，重新按“候选问题、人工判断、最终选择、修改前后对比、三项验证”的方式做了一次 AI 审查。

本轮选中并修复的问题：

| 问题 | 处理 |
|---|---|
| 后端 CORS 只放行 `http://localhost:5173`，未放行 `http://127.0.0.1:5173` | 已修复 |

修改文件：

```text
backend/app/main.py
backend/tests/test_api_smoke.py
src/backend/app/main.py
src/backend/tests/test_api_smoke.py
huanghua-task/evidence/agent-review-report.md
```

新增验证：

| 项目 | 命令 | 结果 |
|---|---|---|
| 后端全量 pytest | `python -m pytest backend/tests -q` | 87 passed，1 warning |
| 原始 T3 unittest | `python -m unittest discover -s tests -p "test_*.py"` | 25 passed |

本轮结论：CORS 本地地址不一致问题已关闭，T3 规则未改动，项目总体 Gate 保持 `PASS`。
