# T3 测试记录

## 1. 测试概况

测试对象：`src/rule_engine.py`

测试文件：`tests/test_rule_engine.py`

执行命令：

```bash
python -m unittest discover -s D:\hh\tests -p 'test_*.py'
```

实际结果：25 项测试全部通过。

## 2. 团队确认后的关键修正

| 问题 | 修正结果 |
|---|---|
| 65 km/h、主驾车窗打开 10% 曾在接口示例中写为 REJECT | 修正为 `REQUIRE_CONFIRMATION` |
| 已知设备故障状态不清 | 统一为 `FAILED` |
| 用户取消确认状态不清 | 统一为 `REJECT` |
| 关闭主驾车窗参数不清 | 固定为 `value = 0`、`unit = PERCENT` |

## 3. 测试明细

| Case ID | 对应需求和 AC          | 输入摘要                   | 预期结果                 | 实际结果                 | 状态   | 命中规则                               | 失败原因                   | 回归结果 |
| ------- | ----------------- | ---------------------- | -------------------- | -------------------- | ---- | ---------------------------------- | ---------------------- | ---- |
| T3-001  | P0-05、AC-01       | OWNER 操作主驾车窗           | EXECUTE              | EXECUTE              | PASS | RULE-EXECUTE                       | 无                      | PASS |
| T3-002  | P0-05             | AUTHORIZED_USER 座椅 2 档 | EXECUTE              | EXECUTE              | PASS | RULE-EXECUTE                       | 无                      | PASS |
| T3-003  | P0-05             | AUTHORIZED_USER 座椅 3 档 | REJECT               | REJECT               | PASS | PERM-SEAT-AUTHORIZED_USER-LEVEL    | 无                      | PASS |
| T3-004  | P0-05、AC-03       | TEMPORARY_GUEST 打开车窗   | REJECT               | REJECT               | PASS | PERM-WINDOW-GUEST-DENY             | 无                      | PASS |
| T3-005  | P0-05             | TEMPORARY_GUEST 空调 22℃ | EXECUTE              | EXECUTE              | PASS | RULE-EXECUTE                       | 无                      | PASS |
| T3-006  | P0-06、AC-01       | 59 km/h，打开 10%         | EXECUTE              | EXECUTE              | PASS | RULE-EXECUTE                       | 无                      | PASS |
| T3-007  | P0-06、AC-08       | 60 km/h，打开 10%         | REQUIRE_CONFIRMATION | REQUIRE_CONFIRMATION | PASS | SPEED-WINDOW-HIGH-LE-10            | 无                      | PASS |
| T3-008  | P0-06、AC-07       | 60 km/h，打开 11%         | REJECT               | REJECT               | PASS | SPEED-WINDOW-HIGH-GT-10            | 无                      | PASS |
| T3-009  | P0-06、AC-08       | 61 km/h，打开 10%         | REQUIRE_CONFIRMATION | REQUIRE_CONFIRMATION | PASS | SPEED-WINDOW-HIGH-LE-10            | 无                      | PASS |
| T3-010  | P0-06、AC-09       | speed_kmh 为 null       | REJECT               | REJECT               | PASS | SPEED-WINDOW-NULL                  | 无                      | PASS |
| T3-011  | P0-03             | 座椅 0 档                 | EXECUTE              | EXECUTE              | PASS | RULE-EXECUTE                       | 无                      | PASS |
| T3-012  | P0-03、P0-05       | 座椅 3 档，OWNER           | EXECUTE              | EXECUTE              | PASS | RULE-EXECUTE                       | 无                      | PASS |
| T3-013  | P0-03             | 座椅 4 档                 | REJECT               | REJECT               | PASS | PARAM-SEAT-LEVEL-RANGE             | 首次测试发现曾误命中身份范围，已修正判断拆分 | PASS |
| T3-014  | P0-03             | 空调 16℃，OWNER           | EXECUTE              | EXECUTE              | PASS | RULE-EXECUTE                       | 无                      | PASS |
| T3-015  | P0-03             | 空调 30℃，OWNER           | EXECUTE              | EXECUTE              | PASS | RULE-EXECUTE                       | 无                      | PASS |
| T3-016  | P0-05             | AUTHORIZED_USER 空调 30℃ | REJECT               | REJECT               | PASS | PERM-CLIMATE-AUTHORIZED_USER-RANGE | 无                      | PASS |
| T3-017  | P0-03             | CLOSE + value 0        | EXECUTE              | EXECUTE              | PASS | RULE-EXECUTE                       | 无                      | PASS |
| T3-018  | P0-03             | CLOSE + value 非 0      | REJECT               | REJECT               | PASS | PARAM-WINDOW-CLOSE                 | 无                      | PASS |
| T3-019  | P0-07、AC-02       | ambiguous = true       | REQUIRE_CONFIRMATION | REQUIRE_CONFIRMATION | PASS | AMBIG-REQUIRE-CONFIRMATION         | 无                      | PASS |
| T3-020  | P0-08、AC-05       | conflict = true        | REQUIRE_CONFIRMATION | REQUIRE_CONFIRMATION | PASS | CONFLICT-UNCLEAR                   | 无                      | PASS |
| T3-021  | P1-01、AC-11       | 已知设备故障                 | FAILED               | FAILED               | PASS | FAULT-KNOWN-SEAT_HEATER            | 无                      | PASS |
| T3-022  | P0-10、P1-01、AC-12 | 一个任务 FAILED，其他独立任务继续   | FAILED + EXECUTE     | FAILED + EXECUTE     | PASS | FAULT-INDEPENDENT-CONTINUE         | 无                      | PASS |
| T3-023  | P0-07、P0-08       | confirmed = false      | REJECT               | REJECT               | PASS | CONFIRMATION-USER-CANCEL           | 无                      | PASS |
| T3-024  | 稳定性验证             | 相同输入重复执行               | 结果一致                 | 结果一致                 | PASS | SPEED-WINDOW-HIGH-LE-10            | 无                      | PASS |
| T3-025  | 安全绕过验证            | AI 建议 EXECUTE 但临时访客开窗  | REJECT               | REJECT               | PASS | PERM-WINDOW-GUEST-DENY             | 无                      | PASS |

## 4. 结论

T3 规则引擎通过当前最小测试集合与补充安全测试。当前 Gate 为 `PASS`，但本次未进入 T5 集成。
