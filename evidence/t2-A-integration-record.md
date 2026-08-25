# 成员 A T2 材料接入记录

## 1. 成员 A 压缩包文件名

```text
D:\hh\day5\for-member-B.7z
```

## 2. 解压后的文件列表

解压目录：

```text
D:\hh\day5\.tmp\member-a-t2\for-member-B
```

主要文件：

```text
backend/app/ai_parser.py
backend/app/ai_engine/__init__.py
backend/app/ai_engine/engine_constants.py
backend/app/ai_engine/fallback.py
backend/app/ai_engine/layer2.py
backend/app/ai_engine/mock_llm.py
backend/app/ai_engine/parser.py
backend/app/ai_engine/prompt.py
README.md
```

## 3. 实际接入的文件

| 文件 | 说明 |
|---|---|
| `backend/app/ai_parser.py` | 成员 A T2 统一解析入口 |
| `backend/app/ai_engine/` | 成员 A T2 解析包 |
| `backend/tests/test_t2_parser.py` | T2 单元测试 |
| `backend/tests/test_t2_integration.py` | T2 与 T3 集成测试 |

## 4. 未接入的文件及原因

未发现需要覆盖 T3、T5、Pydantic schema 或 FastAPI 入口的成员 A 文件。

成员 A README 只作为交接说明阅读，不直接覆盖项目 README；项目 README 已补充 T2 调用入口和限制。

## 5. 模型和枚举兼容方式

成员 A 原模块依赖：

```text
shared.models
shared.constants
```

当前项目冻结模型位于：

```text
backend/app/schemas.py
```

本次未创建第二套共享模型，而是修改成员 A 模块，使其复用当前 `StructuredTask`、冻结枚举字符串和现有接口字段。

## 6. 修复的兼容问题

| 问题                                       | 修复                                          |
| ---------------------------------------- | ------------------------------------------- |
| 依赖不存在的 `shared.models/constants`         | 改为复用当前 `schemas.py` 和 T2 内部常量               |
| `fallback.py` 复制 `_llm_callback` 值导致恢复风险 | 改为引用 parser 模块自身的 `_llm_callback`           |
| 关闭主驾车窗可能缺少 value/unit                    | 固定输出 `CLOSE`、`value=0`、`unit=PERCENT`       |
| 车窗留条缝/开一点                                | 输出 `OPEN`、`10`、`PERCENT`、`ambiguous=true`   |
| 座椅加热一点                                   | 输出 `SET_LEVEL`、`1`、`LEVEL`、`ambiguous=true` |
| 空调调低一点                                   | 团队已确认使用 `vehicle_state.current_climate_temperature`，输出当前温度降低 1℃ |
| 明确后一任务覆盖                                 | 保留最终有效任务，不无条件标冲突                            |
| 真正不确定表达                                  | 标记 `conflict=true` 和 `ambiguous=true`       |
| T2 异常进入 T3                               | `/analyze` 在 T2 errors 时直接返回 400            |

## 7. 正常三任务输出

输入：

```text
把主驾车窗打开 10%，座椅加热调到 2 档，再把空调调到 22 度
```

输出：

```text
DRIVER_WINDOW OPEN 10 PERCENT
SEAT_HEATER SET_LEVEL 2 LEVEL
CLIMATE SET_TEMPERATURE 22 CELSIUS
```

## 8. 模糊表达结果

| 输入 | 输出 |
|---|---|
| 车窗留条缝 | `OPEN 10 PERCENT ambiguous=true` |
| 车窗开一点 | `OPEN 10 PERCENT ambiguous=true` |
| 座椅加热一点 | `SET_LEVEL 1 LEVEL ambiguous=true` |
| 空调调低一点，当前温度 24℃ | `SET_TEMPERATURE 23 CELSIUS ambiguous=true` |

## 9. 关闭车窗结果

```text
target = DRIVER_WINDOW
action = CLOSE
value = 0
unit = PERCENT
ambiguous = false
```

## 10. fallback 验证结果

测试验证：

- LLM 不可用时进入 fallback。
- `parse_with_fallback()` 执行后恢复原 `_llm_callback`。
- 非法 JSON 不伪装成成功解析。

## 11. 冲突覆盖验证结果

明确覆盖场景：

```text
先打开主驾车窗 10%，然后关闭主驾车窗
```

结果：保留最终 `CLOSE value=0` 任务。

真正不确定场景：

```text
打开还是关闭主驾车窗
```

结果：标记 `conflict=true`。

## 12. T2 测试总数、通过数、失败数

| 测试 | 总数 | 通过 | 失败 |
|---|---:|---:|---:|
| T2 parser | 16 | 16 | 0 |
| T2 integration | 10 | 10 | 0 |
| T2 合计 | 26 | 26 | 0 |

## 13. T3 回归结果

原始 T3 unittest：

```text
25 passed, 0 failed
```

backend 中 T3 pytest：

```text
25 passed, 0 failed
```

## 14. API 测试结果

后端全量 pytest：

```text
73 passed, 0 failed
```

覆盖：

- API smoke
- T2 parser
- T2 integration
- T3 rule engine
- T5 service flow

## 15. 当前 T2 Gate

当前 T2 Gate：`PASS`

原因：

- 成员 A T2 材料已接入。
- 冻结字段和枚举已兼容。
- `/analyze` 已调用成员 A T2 模块。
- T2/T3/API/T5 回归均通过。
- 真实大模型 API 已于 2026-07-17 接入服务端 callback，并完成 REAL-01 至 REAL-04 真实 API 场景验证。
- 团队已确认 `vehicle_state.current_climate_temperature` 作为当前空调温度来源。

补充证据：
```text
huanghua-task/evidence/t2-real-llm-integration-record.md
```

## 16. 尚待团队确认的问题

1. 成员 C 前端是否展示 T2 errors 的具体错误信息。
2. 真实 LLM 响应耗时较长时，演示是否默认使用 `AI_MODE=mock`。
