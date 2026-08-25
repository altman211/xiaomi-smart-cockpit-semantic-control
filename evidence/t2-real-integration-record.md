# T2 真实大模型 API 接入记录

记录人：成员 B 黄华  
日期：2026-07-17  
工作区：`D:\hh\day5`

## 1. 接入目标

本轮按提示词接入成员 A 的真实 LLM client 思路，支持：

- `AI_MODE=mock`：不调用外部 API，继续使用现有 Mock/fallback 主链路。
- `AI_MODE=real`：服务端注册真实 LLM callback。
- 真实模型失败、超时、非法 JSON、未知枚举或空任务时进入 fallback。
- LLM 只负责 T2 结构化任务，`decision`、`reason`、`matched_rule` 始终由 T3 生成。

## 2. 实际修改文件

| 文件 | 说明 |
|---|---|
| `backend/app/config.py` | 新增环境变量加载与 LLM 配置读取，只记录加载状态，不输出密钥值。 |
| `backend/app/ai_engine/llm_client.py` | 新增真实 LLM HTTP client、重试、错误类型和调用统计。 |
| `backend/app/ai_engine/prompt.py` | 将 real Prompt 约束为只输出 T2 `tasks` JSON。 |
| `backend/app/ai_engine/parser.py` | 兼容旧 `intents` 与新 `tasks`，非法输出进入 fallback，并忽略模型安全结论。 |
| `backend/app/ai_engine/fallback.py` | fallback 入口支持 `current_climate_temperature`。 |
| `backend/app/main.py` | FastAPI 启动时按 `AI_MODE` 注册 callback。 |
| `backend/tests/test_llm_client.py` | 新增真实 client、fallback、日志脱敏和 T3 决策来源测试。 |
| `backend/tests/test_t2_parser.py` | 调整非法 LLM 输出场景为 fallback 口径。 |
| `.tmp/t2_real_llm_verify.py` | 真实 API 4 场景验证脚本。 |
| `.tmp/t2_real_fallback_verify.py` | 真实 callback 失败时 fallback 验证脚本。 |

## 3. 环境配置状态

| 项目 | 状态 |
|---|---|
| `AI_MODE` | 默认 `mock`，真实验证脚本临时设置为 `real` |
| `MINIMAX_API_KEY` | 已加载 |
| `LLM_BASE_URL` | 已加载或使用服务端默认值 |
| `LLM_MODEL` | `mimo-v2.5` |
| 密钥是否写入日志/证据 | 否 |

本记录不保存、不展示、不复制 API Key 值。

## 4. 真实 API 场景

脚本：
```text
$env:PYTHONPATH='D:\hh\day5\backend'; python .tmp\t2_real_llm_verify.py
```

报告：
```text
.tmp/t2-real-llm-report.json
```

| Case ID | 输入 | 是否真实调用 | fallback | T2 结果 | T3 结果 | 状态 |
|---|---|---:|---:|---|---|---|
| REAL-01 | 把主驾车窗打开10% | 是 | 否 | `DRIVER_WINDOW OPEN 10 PERCENT` | `EXECUTE / RULE-EXECUTE` | PASS |
| REAL-02 | 主驾车窗10% + 座椅2档 + 空调22度 | 是 | 否 | 3 个结构化任务，order 正确 | 3 个 `EXECUTE / RULE-EXECUTE` | PASS |
| REAL-03 | 把主驾车窗留条缝 | 是 | 否 | `DRIVER_WINDOW OPEN 10 PERCENT ambiguous=true` | `REQUIRE_CONFIRMATION / AMBIG-REQUIRE-CONFIRMATION` | PASS |
| REAL-04 | 空调调低一点，当前温度24℃ | 是 | 否 | `CLIMATE SET_TEMPERATURE 23 CELSIUS ambiguous=true` | `REQUIRE_CONFIRMATION / AMBIG-REQUIRE-CONFIRMATION` | PASS |

耗时记录：
- REAL-01：约 10.5s。
- REAL-02：约 19.1s。
- REAL-03：约 11.2s。
- REAL-04：约 10.7s。

## 5. fallback 验证

脚本：
```text
$env:PYTHONPATH='D:\hh\day5\backend'; python .tmp\t2_real_fallback_verify.py
```

报告：
```text
.tmp/t2-real-fallback-report.json
```

结果：
- 触发方式：模拟 real callback 抛出 `LlmClientError`。
- `used_fallback=true`。
- 服务未崩溃。
- fallback 后仍输出合法 T2 任务。
- T3 继续执行，结果为 `EXECUTE / RULE-EXECUTE`。
- 状态：PASS。

## 6. 自动化回归

| 项目 | 命令 | 结果 |
|---|---|---|
| T2/LLM 局部 | `python -m pytest backend/tests/test_t2_parser.py backend/tests/test_llm_client.py -q` | 28 passed |
| 后端全量 | `python -m pytest backend/tests -q` | 85 passed，1 warning |
| 原始 T3 | `python -m unittest discover -s tests -p "test_*.py"` | 25 passed |
| 前端 type-check | `npm run type-check` | passed |
| 前端 Vitest | `npm run test:run -- --reporter=verbose` | 7 files, 21 passed |
| 前端 build | `npm run build` | passed |

## 7. 发现与修复

| 问题 | 处理 |
|---|---|
| 旧 parser 只支持 `intents`，真实 Prompt 要求 `tasks` | parser 增加 `tasks` 输入兼容，并用当前 Pydantic Schema 校验。 |
| 旧非法 JSON 行为是直接报错 | 改为进入 fallback，满足真实 LLM 不稳定输出场景。 |
| 真实 LLM 可能输出 `decision/matched_rule` | parser 只读取 T2 字段，API 仍由 T3 重新生成决策。 |
| real callback 缺少当前空调温度上下文 | callback 支持 `current_climate_temperature`，fallback 同步支持。 |
| 前端回归命令找不到 `npm/node` | 使用 Codex Node runtime 绝对路径并临时设置 PATH 后通过。 |

## 8. Gate

| 阶段 | Gate | 依据 |
|---|---|---|
| T2 Mock | PASS | 后端全量 85 passed，Mock/fallback 主链路未破坏。 |
| T2 Real LLM | PASS | 真实 API 4/4 场景通过，fallback 失败场景通过，密钥未泄露。 |
| T3 回归 | PASS | 原始 T3 unittest 25 passed，T3 仍负责最终安全决策。 |
| T5 回归 | PASS | 后端 T5 测试随全量通过，前端 type-check/Vitest/build 通过。 |

## 9. 剩余 WARNING

- 真实模型响应耗时约 10-19 秒，演示时需要预留等待时间。
- 后端 pytest 保留 1 个 Starlette/FastAPI TestClient 环境 warning，不影响本轮功能。
- Vite build 有 chunk size warning，不影响功能验证。


