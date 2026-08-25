# Real API Demo Screenshots

记录人：成员 B 黄华
日期：2026-07-17
说明：本记录按 `docs/test-strategy.md` 的项目演示路径，通过前端页面调用当前 8000 后端 API 并保存截图。截图不展示 API Key。

- 前端：`http://localhost:5173/`
- 后端：`http://127.0.0.1:8000`
- 截图目录：`D:\hh\day5\huanghua-task\evidence\screen-shot`

| Case | 标题 | 操作 | 截图 |
|---|---|---|---|
| DEMO-01 | 真实 LLM 正常三任务 | execute | `demo-01-real-api-three-tasks.png` |
| DEMO-02 | 模糊表达和用户确认 | submit_confirmations | `demo-02-real-api-fuzzy-confirm.png` |
| DEMO-03 | 高速安全边界 11% 拒绝 | analyze_only | `demo-03-real-api-high-speed-11-reject.png` |
| DEMO-04 | 执行前状态变化复查 | execute | `demo-04-real-api-precheck-speed-change.png` |
| DEMO-05 | 设备故障和部分成功 | execute | `demo-05-real-api-device-fault-partial-success.png` |

## 注意

- 当前环境变量值未写入本记录。
- 若真实 LLM 输出与预期演示路径存在差异，以截图和 JSON 报告中的实际页面结果为准。
- `CANCELLED` 检查结果记录在 `real-api-demo-report.json`。
