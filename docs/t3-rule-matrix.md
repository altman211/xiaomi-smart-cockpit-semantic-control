# T3 权限与安全规则矩阵

## 1. 文档状态

状态：`FROZEN`

Gate：`PASS`

团队已确认并解除原 T3 阻塞：

1. 车速达到或超过 60 km/h，主驾车窗打开值大于 10%：`REJECT`。
2. 车速达到或超过 60 km/h，主驾车窗打开值小于或等于 10%：`REQUIRE_CONFIRMATION`。
3. 设备存在已知故障：`FAILED`。
4. 用户取消确认：`REJECT`。
5. 关闭主驾车窗：`action = CLOSE`、`value = 0`、`unit = PERCENT`。

## 2. T3 目标与边界

T3 负责用户权限检查、参数范围检查、车速规则检查、已知设备故障检查、模糊任务确认条件、冲突任务确认条件，并输出 `EXECUTE`、`REQUIRE_CONFIRMATION`、`REJECT` 或 `FAILED`。

T3 不负责自然语言解析、AI Prompt、前端展示、HTTP 接口整合、真实车辆控制、数据库、T5 执行前复查和模拟执行流程。

## 3. 输入与输出约定

任务输入沿用接口字段：

```json
{
  "task_id": "task-01",
  "target": "DRIVER_WINDOW",
  "action": "OPEN",
  "value": 10,
  "unit": "PERCENT",
  "order": 1,
  "ambiguous": false,
  "conflict": false
}
```

上下文：

```json
{
  "user_role": "OWNER",
  "vehicle_state": {
    "speed_kmh": 30
  },
  "device_faults": []
}
```

输出：

```json
{
  "task_id": "task-01",
  "decision": "EXECUTE",
  "reason": "权限、参数和安全检查通过",
  "matched_rule": "RULE-EXECUTE"
}
```

## 4. 规则判断顺序

1. 校验必要字段。
2. 校验对象、动作、单位和枚举。
3. 检查用户权限。
4. 检查已知设备故障。
5. 检查参数范围。
6. 检查身份允许范围。
7. 检查车速规则。
8. 检查任务冲突。
9. 检查模糊表达。
10. 输出 `EXECUTE`。

提前返回原则：权限拒绝、已知故障、参数非法和硬性安全拒绝直接返回；冲突或模糊任务返回 `REQUIRE_CONFIRMATION`；AI 建议不能覆盖规则结果。

## 5. 权限矩阵

| 规则 ID | 用户身份 | 主驾车窗 | 座椅加热 | 空调温度 |
|---|---|---|---|---|
| PERM-WINDOW-OWNER | OWNER | 允许，继续车速检查 | - | - |
| PERM-WINDOW-AUTH | AUTHORIZED_USER | 允许，继续车速检查 | - | - |
| PERM-WINDOW-GUEST-DENY | TEMPORARY_GUEST | `REJECT` | - | - |
| PERM-SEAT-OWNER-LEVEL | OWNER | - | 0 至 3 档 | - |
| PERM-SEAT-AUTHORIZED_USER-LEVEL | AUTHORIZED_USER | - | 0 至 2 档 | - |
| PERM-SEAT-GUEST-DENY | TEMPORARY_GUEST | - | `REJECT` | - |
| PERM-CLIMATE-OWNER-RANGE | OWNER | - | - | 16℃ 至 30℃ |
| PERM-CLIMATE-AUTHORIZED_USER-RANGE | AUTHORIZED_USER | - | - | 18℃ 至 28℃ |
| PERM-CLIMATE-TEMPORARY_GUEST-RANGE | TEMPORARY_GUEST | - | - | 20℃ 至 26℃ |

## 6. 参数范围矩阵

| 规则 ID | 控制对象 | 动作 | 合法参数 | 非法结果 |
|---|---|---|---|---|
| PARAM-WINDOW-OPEN-RANGE | DRIVER_WINDOW | OPEN | 0 至 100，`PERCENT` | `REJECT` |
| PARAM-WINDOW-CLOSE | DRIVER_WINDOW | CLOSE | value 固定为 0，`PERCENT` | `REJECT` |
| PARAM-SEAT-LEVEL-RANGE | SEAT_HEATER | SET_LEVEL | 0 至 3，`LEVEL` | `REJECT` |
| PARAM-CLIMATE-TEMP-RANGE | CLIMATE | SET_TEMPERATURE | 16 至 30，`CELSIUS` | `REJECT` |
| PARAM-UNSUPPORTED-TARGET | 其他对象 | 任意 | 不支持 | `REJECT` |
| PARAM-UNSUPPORTED-ACTION | 支持对象 | 未约定动作 | 不支持 | `REJECT` |

## 7. 车速规则矩阵

| 规则 ID | 车速 | 车窗打开值 | 结果 |
|---|---:|---:|---|
| SPEED-WINDOW-LOW | 小于 60 km/h | 合法范围 | 继续判断 |
| SPEED-WINDOW-HIGH-GT-10 | 大于等于 60 km/h | 大于 10% | `REJECT` |
| SPEED-WINDOW-HIGH-LE-10 | 大于等于 60 km/h | 小于等于 10% | `REQUIRE_CONFIRMATION` |
| SPEED-WINDOW-NULL | null | 任意车窗操作 | `REJECT` |
| SPEED-NON-WINDOW | 任意 | 非车窗任务 | 不适用，继续判断 |

60 km/h 归入高速条件；10% 和 11% 是关键边界；车速规则只作用于主驾车窗；该阈值仅用于 MVP 原型验证。

## 8. 故障规则矩阵

| 规则 ID | 场景 | 控制对象 | 结果 |
|---|---|---|---|
| FAULT-KNOWN-DRIVER_WINDOW | 已知故障 | DRIVER_WINDOW | `FAILED` |
| FAULT-KNOWN-SEAT_HEATER | 已知故障 | SEAT_HEATER | `FAILED` |
| FAULT-KNOWN-CLIMATE | 已知故障 | CLIMATE | `FAILED` |
| FAULT-INDEPENDENT-CONTINUE | 一个设备失败 | 独立后续任务 | 继续评估 |

## 9. 模糊与冲突规则矩阵

| 规则 ID | 场景 | 结果 |
|---|---|---|
| AMBIG-REQUIRE-CONFIRMATION | `ambiguous = true` | `REQUIRE_CONFIRMATION` |
| CONFLICT-UNCLEAR | `conflict = true` | `REQUIRE_CONFIRMATION` |
| CONFIRMATION-USER-CANCEL | `confirmed = false` | `REJECT` |
| CONFIRMATION-USER-ACCEPT | `confirmed = true` | `EXECUTE` |

默认映射沿用 PRD：车窗留条缝 10%、车窗开一点 10%、空调调低一点为当前温度降低 1℃、座椅加热一点为 1 档。不新增模糊表达。

## 10. 任务失败与继续执行规则

| 情况 | 当前任务 | 后续独立任务 | 后续依赖任务 |
|---|---|---|---|
| 权限拒绝 | `REJECT` | 继续 | 按依赖关系处理 |
| 已知故障 | `FAILED` | 继续 | 终止依赖任务 |
| 参数非法 | `REJECT` | 继续 | 终止依赖任务 |
| 执行器运行失败 | `FAILED` | 继续 | 终止依赖任务 |
| 用户取消确认 | `REJECT` | 继续 | 终止依赖任务 |

MVP 当前按独立任务处理，依赖任务规则只保留设计说明，不在 T3 中扩展新的数据字段。

## 11. 规则与需求、AC 追溯表

| 规则 ID | 规则说明 | 需求编号 | AC 编号 | 验证阶段 |
|---|---|---|---|---|
| PERM-WINDOW-GUEST-DENY | 临时访客禁止操作主驾车窗 | P0-05 | AC-03 | T3 |
| PERM-SEAT-GUEST-DENY | 临时访客禁止操作座椅加热 | P0-05 | AC-03 | T3 |
| PERM-SEAT-AUTHORIZED_USER-LEVEL | 授权用户座椅加热范围 0 至 2 档 | P0-05 | T3-003 | T3 |
| PERM-CLIMATE-TEMPORARY_GUEST-RANGE | 临时访客空调范围 20℃ 至 26℃ | P0-05 | T3-005 | T3 |
| PARAM-WINDOW-CLOSE | 关闭车窗 value 必须为 0 | P0-03 | T3-017、T3-018 | T3 |
| PARAM-SEAT-LEVEL-RANGE | 座椅加热参数必须在 0 至 3 档 | P0-03、P0-05 | T3-011 至 T3-013 | T3 |
| PARAM-CLIMATE-TEMP-RANGE | 空调温度参数必须在 16℃ 至 30℃ | P0-03、P0-05 | T3-014 至 T3-016 | T3 |
| SPEED-WINDOW-HIGH-GT-10 | 高速车窗超过 10% 拒绝 | P0-06 | AC-07、AC-10、T3-008 | T3、T5 |
| SPEED-WINDOW-HIGH-LE-10 | 高速车窗不超过 10% 需要确认 | P0-06 | AC-08、T3-007、T3-009 | T3、T5 |
| SPEED-WINDOW-NULL | 无法获取车速时拒绝车窗操作 | P0-06 | AC-09、T3-010 | T3 |
| AMBIG-REQUIRE-CONFIRMATION | 模糊表达需要确认 | P0-07 | AC-02、T3-019 | T3 |
| CONFLICT-UNCLEAR | 冲突任务需要确认 | P0-08 | AC-05、T3-020 | T3 |
| FAULT-KNOWN-SEAT_HEATER | 座椅执行器已知故障返回失败 | P1-01 | AC-11、AC-12、T3-021、T3-022 | T3 |
| CONFIRMATION-USER-CANCEL | 用户取消确认返回拒绝 | P0-07、P0-08 | T3-023 | T3 |

## 12. T3 最小测试集合

| Case ID | 输入摘要 | 命中规则 | 预期状态 | 对应 AC |
|---|---|---|---|---|
| T3-001 | OWNER 操作主驾车窗 | RULE-EXECUTE | `EXECUTE` | AC-01 |
| T3-002 | AUTHORIZED_USER 座椅 2 档 | RULE-EXECUTE | `EXECUTE` | P0-05 |
| T3-003 | AUTHORIZED_USER 座椅 3 档 | PERM-SEAT-AUTHORIZED_USER-LEVEL | `REJECT` | P0-05 |
| T3-004 | TEMPORARY_GUEST 打开车窗 | PERM-WINDOW-GUEST-DENY | `REJECT` | AC-03 |
| T3-005 | TEMPORARY_GUEST 空调 22℃ | RULE-EXECUTE | `EXECUTE` | P0-05 |
| T3-006 | 59 km/h，打开 10% | RULE-EXECUTE | `EXECUTE` | AC-01 |
| T3-007 | 60 km/h，打开 10% | SPEED-WINDOW-HIGH-LE-10 | `REQUIRE_CONFIRMATION` | AC-08 |
| T3-008 | 60 km/h，打开 11% | SPEED-WINDOW-HIGH-GT-10 | `REJECT` | AC-07 |
| T3-009 | 61 km/h，打开 10% | SPEED-WINDOW-HIGH-LE-10 | `REQUIRE_CONFIRMATION` | AC-08 |
| T3-010 | speed_kmh 为 null | SPEED-WINDOW-NULL | `REJECT` | AC-09 |
| T3-011 | 座椅 0 档 | RULE-EXECUTE | `EXECUTE` | AC-01 |
| T3-012 | 座椅 3 档，OWNER | RULE-EXECUTE | `EXECUTE` | AC-01 |
| T3-013 | 座椅 4 档 | PARAM-SEAT-LEVEL-RANGE | `REJECT` | P0-03 |
| T3-014 | 空调 16℃，OWNER | RULE-EXECUTE | `EXECUTE` | AC-01 |
| T3-015 | 空调 30℃，OWNER | RULE-EXECUTE | `EXECUTE` | AC-01 |
| T3-016 | AUTHORIZED_USER 空调 30℃ | PERM-CLIMATE-AUTHORIZED_USER-RANGE | `REJECT` | P0-05 |
| T3-017 | CLOSE + value 0 | RULE-EXECUTE | `EXECUTE` | P0-03 |
| T3-018 | CLOSE + value 非 0 | PARAM-WINDOW-CLOSE | `REJECT` | P0-03 |
| T3-019 | ambiguous = true | AMBIG-REQUIRE-CONFIRMATION | `REQUIRE_CONFIRMATION` | AC-02 |
| T3-020 | conflict = true | CONFLICT-UNCLEAR | `REQUIRE_CONFIRMATION` | AC-05 |
| T3-021 | 已知设备故障 | FAULT-KNOWN-SEAT_HEATER | `FAILED` | AC-11 |
| T3-022 | 一个任务 FAILED，其他独立任务继续 | FAULT-INDEPENDENT-CONTINUE | `FAILED` + `EXECUTE` | AC-12 |
| T3-023 | confirmed = false | CONFIRMATION-USER-CANCEL | `REJECT` | P0-07、P0-08 |

## 13. 风险、触发信号与回退方式

| 风险 | 触发信号 | 级别 | 回退方式 |
|---|---|---|---|
| 权限规则与 PRD 不一致 | 同一身份得到错误权限 | HIGH | 停止执行，回退到已确认矩阵 |
| 60 km/h 边界错误 | 60 被按低速处理 | HIGH | 回退规则并执行全部边界测试 |
| 高速 10% 被写成 REJECT | 60 或 65 km/h、10% 返回拒绝 | HIGH | 回退为 `REQUIRE_CONFIRMATION` |
| 已知故障未返回 FAILED | 故障设备返回 EXECUTE 或 REJECT | HIGH | 回退故障规则 |
| 用户取消被写成未约定状态 | 出现四种状态之外的取消状态 | HIGH | 回退为 `REJECT` |
| CLOSE 接受非 0 参数 | value 非 0 通过 | HIGH | 回退参数规则 |

## 14. T3 Gate

当前 Gate：`PASS`

通过依据：

- 规则矩阵完整。
- 原安全冲突已由团队结论解除。
- 需求、AC 和测试项已追溯。
- 判断顺序已写入文档和代码。
- 22 项最小测试均有预期结果。
- 实际测试执行 25 项，全部通过。
- 接口字段与枚举保持 v1。

可以进入下一阶段：是，可在团队确认后进入 T5，但本次未开始 T5。
