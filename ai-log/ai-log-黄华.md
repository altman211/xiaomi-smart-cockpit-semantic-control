# AI 协作记录

## AI 协作记录 1：解除 T3 阻塞并实现规则引擎

### 目的

请 AI 协助解除 T3 规则矩阵中的阻塞项，并实现权限与安全规则引擎及最小测试集合。

### 输入

向 AI 提供了 T3 规则矩阵、PRD、design、接口协作约定、团队已确认的四项规则结论，以及需要保留的 T3 边界。

### AI 的主要建议

AI 建议先冻结规则文档，再实现纯函数规则引擎，并使用最小测试集合覆盖权限、参数、车速、模糊、冲突、故障和取消确认。

### 黄华的人工判断

黄华确认采纳团队结论：65 km/h 且主驾车窗打开 10% 保持 `REQUIRE_CONFIRMATION`；已知设备故障统一为 `FAILED`；用户取消确认统一为 `REJECT`；关闭车窗固定 `value = 0`、`unit = PERCENT`。

### 采纳、修改或拒绝

采纳：规则引擎使用确定性纯函数，不接入 AI、数据库、HTTP 或前端。

修改：测试首次发现座椅 4 档误命中身份范围，人工判断后将通用参数范围与身份允许范围拆开。

拒绝：不扩展新的取消状态，不开始 T5 集成。

### 实际验证结果

在 `D:\hh\day5` 执行 T3 测试，25 项全部通过。

## AI 协作记录 2：冻结技术栈并同步设计工作流

### 目的

请 AI 协助在正式创建 T1 项目骨架前，冻结技术栈，并同步 `design.md`、`dev-workflow.md` 和接口协作约定。

### 输入

向 AI 提供了技术栈冻结提示词、PRD、design、dev-workflow、接口协作约定、T3 规则矩阵和已有测试结果。

### AI 的主要建议

AI 建议只做文档同步，不创建 Vue 或 FastAPI 项目，不安装依赖，不修改业务范围；同时将字段和枚举统一到冻结接口的大写枚举，并把 Gate 标记为 `READY_FOR_REVIEW`。

### 黄华的人工判断

黄华确认本阶段只冻结技术方案，不提前创建代码骨架。

### 采纳、修改或拒绝

采纳：补充完整技术实现约定、T1 至 T6 技术栈要求和接口运行约定。

修改：清理接口协作约定中旧取消状态的残留表述，统一为用户取消确认返回 `REJECT`。

拒绝：不创建业务代码，不安装依赖，不接入真实大模型 API，不引入数据库。

### 实际验证结果

完成后检查字段、枚举和安全规则一致，T3 测试 25 项全部通过。当前 Gate：`READY_FOR_REVIEW`。

## AI 协作记录 3：补做 T1 骨架并接入已通过 T3

### 目的

请 AI 协助补做 T1 项目骨架，为后续 T2、T4、T5 联调提供统一运行载体，同时保护已经通过测试的 T3 规则引擎。

### 输入

向 AI 提供了 T1 补偿任务提示词、PRD、design、dev-workflow、接口协作约定、T3 规则矩阵、已有 T3 代码和测试。

### AI 的主要建议

AI 建议先检查工作区现状和 T3 回归测试，再创建最小 FastAPI 后端、Vue/Vite 前端骨架、Pydantic schema、Mock parser、内存 store、executor、API 烟雾测试、README 和环境变量示例。

### 黄华的人工判断

黄华确认本次不重做 T3，不修改已经确认的权限、车速、故障和取消确认规则；T3 只迁入 backend 运行载体，并通过适配层与 FastAPI/Pydantic 连接。

### 采纳、修改或拒绝

采纳：复用 `src/rule_engine.py`，复制到 `backend/app/rule_engine.py`，并保留原始 T3 测试。

采纳：新增 `backend/app/adapters.py`，只做字段转换，不新增权限或安全判断。

采纳：新增 `/health`、`POST /api/command/analyze`、`POST /api/command/execute` 三个最小接口，其中 `/health` 只用于烟雾验证。

修改：API 测试首次发现导入路径和 store 上下文读取方式问题，修复后不改变 T3 业务规则。

拒绝：不接入真实车辆，不接入真实语音，不引入数据库，不实现复杂 UI，不开始完整 T5。

### 实际验证结果

- 原 T3 回归测试：25 项通过，0 项失败。
- 后端 pytest：35 项通过，0 项失败。
- FastAPI `/docs`：HTTP 200。
- `/health`：返回 `{"status":"ok"}`。
- `/api/command/analyze` 和 `/api/command/execute`：真实 HTTP 可调用。
- CORS 预检：允许 `http://localhost:5173`。
- Vue 骨架已创建，但当前环境未识别 Node/npm，前端启动验证待补。

当前 T1 Gate：`WARNING`

当前 T3 Gate：`PASS`

## AI 协作记录 4：补齐 Node 环境下的 Vue 启动验证

### 目的

请 AI 协助补齐 T1 中遗留的 Vue 启动验证问题，并确认前端页面可以在 Node 环境下运行。

### 输入

向 AI 提供了当前项目目录规则：成员 B 黄华的个人内容放在 `day5/hh/`，整体项目产出按需要另行同步；同时说明 evidence 暂时先不同步到项目根目录。

### AI 的主要建议

AI 建议先检查系统是否已有 Node/npm，再使用可用的 Node 运行时安装前端依赖、启动 Vite，并通过 HTTP 请求验证前端页面、后端 `/health`、业务接口和 CORS。

### 黄华的人工判断

黄华确认本次只补齐前端 Node/Vue 启动验证，不修改 T3 规则，不重做后端接口，不同步新的 evidence 到项目根目录。

### 采纳、修改或拒绝

采纳：使用当前环境中可用的 Node 运行时：

```text
C:\Users\radar\AppData\Local\OpenAI\Codex\runtimes\cua_node\03b1cdac8af3a530\bin
```

采纳：在 `frontend/` 下执行 npm 安装依赖。

修改：首次直接运行 Vite 时，npm 子进程找不到 `node`。人工判断后将上述 Node 运行时目录加入本次命令的 `PATH`，再启动 Vite。

拒绝：不安装新的全局 Node，不提交真实密钥，不新增业务功能，不同步 evidence 到项目根目录。

### 实际验证结果

依赖安装：

```text
npm install
added 64 packages
found 0 vulnerabilities
```

前端启动验证：

```text
http://127.0.0.1:5173
HTTP 200
页面包含 /src/main.ts
```

后端健康检查：

```text
GET http://127.0.0.1:8000/health
status = ok
```

CORS 预检：

```text
Origin = http://localhost:5173
access-control-allow-origin = http://localhost:5173
allow-methods = GET, POST
```

接口联通：

```text
POST /api/command/analyze
返回 request_id，decision = EXECUTE
```

结论：Vue/Vite 前端已能在当前 Node 运行时下启动，T1 前端启动阻塞解除。

当前 T1 Gate 建议从 `WARNING` 调整为 `PASS`，前提是团队接受使用当前 Node 运行时或后续在本机正式安装 Node。

## AI 协作记录 5：T5 集成前检查与最小服务端串联

### 目的

请 AI 协助完成 T5 集成前检查，并在 T2/T4 尚未完全 PASS 的情况下，使用 Mock 完成最小服务端串联验证。

### 输入

向 AI 提供了 T5 集成前检查提示词、PRD、design、dev-workflow、接口协作约定、T3 规则矩阵、现有 FastAPI/Vue 骨架、T3 代码和测试。

### AI 的主要建议

AI 建议先真实检查 T1、T2、T3、T4 状态，再补强 `store.py`、`executor.py` 和服务端测试。由于 T2 仍使用 Mock parser、T4 仍缺成员 C 完整交互证据，T5 只能标记为 `READY_FOR_INTEGRATION`，不能标记为 `PASS`。

### 黄华的人工判断

黄华确认本次不重做 T2、T3、T4，不修改 T3 核心规则；允许使用 Mock parser 完成服务端主链路验证，并保留 T5 不能 PASS 的边界说明。

### 采纳、修改或拒绝

采纳：增强内存 store，保存原始指令、结构化任务、初步判断、用户确认、最新车辆状态、最终结果和过程记录。

采纳：增强 executor，处理用户取消、执行前复查、确认边界风险后的模拟执行、已知故障、部分成功和 summary。

采纳：新增 `backend/tests/test_t5_service_flow.py`，覆盖 12 个 T5 服务端场景。

修改：summary 改为 `total`、`success`、`rejected`、`failed`、`confirmation_required`。

拒绝：不标记 T5 PASS，不接入真实车辆，不接入真实语音，不引入数据库，不把规则写入前端。

### 实际验证结果

- 后端 pytest：47 项通过，0 项失败。
- T5 service flow：12 项通过，0 项失败。
- 原始 T3 unittest：25 项通过，0 项失败。
- Vue 页面：HTTP 200。
- `/health`：`ok`。
- `/api/command/analyze`：60 km/h、车窗 10% 返回 `REQUIRE_CONFIRMATION`。
- `/api/command/execute`：用户确认后返回 `EXECUTE`。
- process log：6 步。
- CORS：允许 `http://localhost:5173`。

当前 T5 Gate：`READY_FOR_INTEGRATION`

仍需成员 A 提供真实 T2 AI 解析，成员 C 提供完整 T4 页面交互和联调证据。

## AI 协作记录 6：向成员 C 提供联调准备确认

### 目的

成员 C 要求确认成员 B 后端是否已经具备联调条件，并需要一份可用于前端联调准备的说明。

### 输入

向 AI 提供了成员 C 的要求截图，以及当前项目中的 T5 集成计划、T5 记录、后端测试和前端启动状态。

### AI 的主要建议

AI 建议先重新核验后端测试、Node/npm、前端依赖和 T5 Gate，再输出一份明确的联调说明，避免把 Mock 过渡误说成 T5 已经 PASS。

### 黄华的人工判断

黄华确认可以向成员 C 提供两个业务 API 和 Mock 联调环境，但需要说明当前 T2 仍是 Mock parser，T5 当前状态为 `READY_FOR_INTEGRATION`，不是 `PASS`。

### 采纳、修改或拒绝

采纳：重新执行后端测试，确认 47 项通过。

采纳：确认 Node v24.14.0、npm 11.9.0、`frontend/node_modules` 可用。

采纳：生成 `hh/成员B给成员C联调准备说明.md`，提供启动方式、接口示例、联调建议和当前限制。

拒绝：不把 T5 标记为 PASS，不把 Mock parser 说成真实 T2。

### 实际验证结果

- 后端 pytest：47 项通过。
- T3 unittest：25 项通过。
- 前端依赖存在。
- 当前可进入成员 C 前端联调准备。

## AI 协作记录 7：接入成员 A 的 T2 材料

### 目的

请 AI 协助接入成员 A 提交给成员 B 的 T2 压缩包，并验证 T2 输出能够进入当前 T3 规则引擎。

### 输入

向 AI 提供了 `for-member-B.7z`、当前 PRD、design、dev-workflow、T3 规则矩阵、T5 计划、当前后端代码和测试。

### AI 的主要建议

AI 建议先解压到临时目录，不直接覆盖现有项目；检查成员 A 模块依赖、统一入口、fallback、枚举和是否包含密钥；再只接入 T2 相关文件，保护 T3、T5、Pydantic schema 和 FastAPI 主入口。

### 黄华的人工判断

黄华确认成员 A 的模块可以接入，但必须以当前冻结接口为准，不能引入第二套模型，也不能让 T2 覆盖 T3 的最终判断。

### 采纳、修改或拒绝

采纳：接入 `backend/app/ai_parser.py` 和 `backend/app/ai_engine/`。

采纳：将成员 A 原本依赖的 `shared.models/constants` 改为兼容当前项目模型和冻结枚举。

采纳：修复 fallback 回调恢复问题。

采纳：新增 T2 parser 和 T2 integration 测试。

修改：空调“调低一点”因当前接口没有当前温度来源，返回错误并标记待团队确认。

拒绝：不覆盖 T3、不修改 T3 规则、不接入真实大模型 API、不创建第二套共享模型。

### 当时验证结果

- T2 parser：15 项通过（当时记录）。
- T2 integration：9 项通过（当时记录）。
- 后端全量 pytest：71 项通过，0 项失败（当时记录）。
- 原始 T3 unittest：25 项通过，0 项失败。
- `/api/command/analyze` 已调用成员 A 的 `parse_command()`。

当前 T2 Gate：`READY_FOR_INTEGRATION`

T3 Gate：保持 `PASS`

## AI 协作记录 8：补充当前空调温度字段并修复“空调调低一点”

### 背景

上一轮接入成员 A 的 T2 材料时，“空调调低一点”无法计算目标温度，因为冻结接口中没有当前空调温度来源。团队随后确认：可以在车辆状态中增加当前空调温度字段。

### 本次确认

团队确认新增字段：

```text
vehicle_state.current_climate_temperature
current_vehicle_state.current_climate_temperature
```

该字段用于“空调调低一点”等相对温度表达。

### 本次修改

- `VehicleState` 增加 `current_climate_temperature`。
- `/api/command/analyze` 调用 T2 时传入当前空调温度。
- T2 parser 支持 `parse_command(command, current_climate_temperature=...)`。
- “空调调低一点”在当前温度为 24℃ 时输出 23℃。
- 前端页面增加“当前空调温度 ℃”输入，并在 analyze/execute 请求中携带该字段。
- `design.md`、接口协作约定、README、T5 计划和 dev-workflow 已同步字段说明。
- 成员 B 的 T2 接入 evidence 已更新。

### 验证结果

- T2 parser：16 项通过。
- T2 integration：10 项通过。
- 后端全量 pytest：73 项通过，0 项失败。
- 原始 T3 unittest：25 项通过，0 项失败。

### 当前判断

“空调调低一点”不再是未修复问题。真实大模型 API 尚未配置，因此 T2 Gate 仍保持 `READY_FOR_INTEGRATION`，T3 Gate 保持 `PASS`。

## AI 协作记录 9：接入成员 C 前端并修复 T4 阻塞

### 目的

请 AI 协助接入成员 C 的前端交付包，修复 T4 阻塞问题，并完成前端独立验证和真实后端 HTTP 联调准备。

### 输入

向 AI 提供了“接入成员 C 前端并修复 T4”的提示词、成员 C 前端交付包 `D:\hh\day5\frontend-交付包(1).zip`，以及已归档到当前项目内的交接说明 `D:\hh\day5\hh\evidence\member-c-handoff.md`。同时提供了当前 PRD、design、dev-workflow、test-strategy、T3 矩阵、T5 计划、接口约定、前后端代码和 evidence。

### AI 的主要建议

AI 建议先解压到 `.tmp/member-c-frontend/`，不直接覆盖后端和 T3；保留当前 T1 已验证的 `index.html`、Vite 入口和依赖约定；只合并成员 C 有价值的 `src/api`、组件、类型、Mock 和测试，并修复 `CANCELLED`、高速 10% Mock、批量确认、无确认执行入口、用户取消展示、`process_log`、`speed_kmh=null` 和环境变量切换。

### 黄华的人工判断

黄华确认本次只处理 T4 前端接入，不改 T3 核心规则，不覆盖 T2/T5 服务端，不执行 Git 操作，不启动 T6 最终整理。成员 B evidence 仍放在 `hh/evidence/`。

### 采纳、修改或拒绝

采纳：接入成员 C 前端组件和测试结构，新增 Element Plus 依赖、前端类型、API 转换层、批量确认流程、无确认任务执行按钮、服务端 `process_log` 展示、`speed_kmh=null` 选项和 `.env.example`。

修改：后端当前仍返回 `tasks + decisions`，前端通过 `transformAnalyzeResponse()` 合并为 `tasks[]` 内含 `decision/reason/matched_rule` 的展示视图，不强行修改后端 Pydantic 模型。

拒绝：不保留 `CANCELLED`；不把用户取消直接从页面删除；不把成员 C 原始测试记录直接当作当前项目结论；不伪造截图或录屏；不把 T4/T5 标记为最终 `PASS`。

### 实际验证结果

- `npm install`：完成，0 vulnerabilities。
- `npm run type-check`：通过。
- `npm run test:run -- --reporter=verbose`：7 个测试文件，21 个用例，21 passed，0 failed，0 skipped。
- `npm run build`：通过，0 构建错误；存在 Vite chunk size warning，不影响 T4 验证。
- 真实后端 HTTP 联调：`/health`、CORS、正常三任务、模糊车窗、用户取消、临时访客拒绝、高速 10%、高速 11%、执行前状态变化、设备故障和部分成功、无车速数据、空调调低一点均通过。
- 截图 4 张和 30 秒录屏当前未找到。

当前 T4 Gate：`READY_FOR_INTEGRATION`。

T2 仍为 `READY_FOR_INTEGRATION`，真实 LLM 未配置；T3 保持 `PASS`；T5 保持 `READY_FOR_INTEGRATION`，不能标 `PASS`。

## AI 协作记录 10：T2T3T4 正式联调并重新确认 T5 Gate

### 目的

请 AI 按“ T2T3T4 正式联调并关闭 T5 ”提示词，在当前 `D:\hh\day5` 工作区重新执行后端、前端、本地 HTTP 和 T5 场景验证，并更新成员 B 的 evidence 和工作留痕。

### 输入

向 AI 提供了当前项目状态、成员 A T2 parser 已接入、成员 C 前端已接入、T3 受保护、T5 当前为 `READY_FOR_INTEGRATION` 的上下文，以及提示词文件 `D:\download\Codex提示词_T2T3T4正式联调并关闭T5(1).md`。

### AI 的主要建议

AI 建议以当前项目真实运行结果为准，重新执行后端全量 pytest、原始 T3 unittest、前端 type-check/Vitest/build、本地 FastAPI + Vue 可达性检查和 10 个 T5 HTTP 正式场景；同时尝试补齐浏览器人工证据，若浏览器不可用则如实标记 `NOT_RUN`，不把 T4/T5 写成最终 `PASS`。

### 黄华的人工判断

黄华确认本轮继续保护 T3 核心规则，不接入真实 LLM，不伪造浏览器截图或录屏；证据优先写入 `hh/evidence/` 和 `hh/ai-log.md`。

### 采纳、修改或拒绝

采纳：执行后端全量 pytest，结果 73 passed，0 failed，1 warning。

采纳：执行原始 T3 unittest，结果 25 passed，0 failed。

采纳：执行前端 type-check、Vitest 和 build，结果分别通过；Vitest 为 7 个测试文件、21 个用例全部通过。

采纳：新增临时脚本 `.tmp/t5_formal_verify.py`，执行 10 个 T5 正式 HTTP 场景，结果 10 passed，0 failed。

采纳：同步更新 `docs/t5-integration-plan.md`、`docs/dev-workflow.md`、`docs/test-strategy.md` 和 `hh/成员B给成员C联调准备说明.md` 中的旧口径，统一为成员 A T2 parser 已接入、真实 LLM 未配置、T4/T5 仍为 `READY_FOR_INTEGRATION`。

修改：将旧的 T5 证据文件更新为当前可读的正式联调记录，清理过时的 `Mock parser / WARNING` 口径，改为“成员 A T2 parser 已接入；真实 LLM 未配置；当前可用于联调，但不能标最终 PASS”。

拒绝：不标记 T4/T5 最终 `PASS`，因为当前环境浏览器列表为空，截图、录屏和真实页面点击证据为 `NOT_RUN`。

### 实际验证结果

- 后端 pytest：73 passed，0 failed，1 warning。
- 原始 T3 unittest：25 passed，0 failed。
- 前端 type-check：通过。
- 前端 Vitest：7 个测试文件，21 passed，0 failed。
- 前端 build：通过，存在 Vite chunk size warning。
- 本地后端：`http://127.0.0.1:8000/health` 返回 `status=ok`。
- CORS：`http://localhost:5173` 放行。
- 本地前端：`http://127.0.0.1:5173` HTTP 200。
- T5 正式 HTTP 场景：10 passed，0 failed。
- 浏览器人工证据：`agent.browsers.list() = []`，截图/录屏/页面点击为 `NOT_RUN`。

### 当前判断

T1：`PASS`。  
T2：`READY_FOR_INTEGRATION`，成员 A T2 parser 已接入，真实 LLM 未配置。  
T3：`PASS`。  
T4：`READY_FOR_INTEGRATION`，缺浏览器截图/录屏/人工点击证据。  
T5：`READY_FOR_INTEGRATION`，服务端和 HTTP 场景通过，但因 T4 人工证据缺失不能标最终 `PASS`。

## AI 协作记录 11：补齐浏览器人工联调证据并关闭 T4/T5

### 目的

按提示词补齐 T4/T5 的浏览器真实页面点击、确认、取消、结果展示和 process_log 展示证据，并依据真实结果重新判断 T4、T5 Gate。

### 输入

向 AI 提供了 `D:\download\Codex提示词_补齐浏览器人工联调证据并关闭T4T5.md`，以及当前 T1 PASS、T2 READY_FOR_INTEGRATION、T3 PASS、T4/T5 READY_FOR_INTEGRATION 的上下文。

### AI 的主要建议

AI 建议不重复大规模开发，不修改已经通过的 T3 和业务代码；优先启动真实 FastAPI 与 Vue 页面，再使用浏览器真实页面完成 5 个代表场景截图取证。

### 黄华的人工判断

黄华确认本轮只补浏览器证据。真实 LLM 未配置继续记录为 WARNING/NOT_RUN，但不阻止 Mock MVP 的 T4/T5 PASS。

### 实际执行

- 启动后端：`python -m uvicorn app.main:app --host 127.0.0.1 --port 8000`。
- 启动前端：`npm run dev`，并显式使用 `VITE_USE_MOCK=false`、`VITE_API_BASE_URL=http://localhost:8000`。
- 浏览器：Microsoft Edge，通过 CDP 自动点击真实页面。
- 新增临时脚本：`.tmp/t4t5_browser_ui_verify.py`。
- 脚本报告：`.tmp/t4t5-browser-ui-report.json`。

### 验证结果

5 个浏览器代表场景全部通过：

| Case ID | 场景 | 结果 |
|---|---|---|
| UI-01 | 正常三任务 | 3 个任务执行成功，summary success = 3，process_log 可见 |
| UI-02 | 模糊车窗确认 | 页面展示需确认，确认后执行成功 |
| UI-03 | 用户取消 | 页面展示服务端 `REJECT` 和“用户取消确认”，未出现 `CANCELLED` |
| UI-04 | 设备故障和部分成功 | 空调 `EXECUTE`，座椅 `FAILED`，summary success = 1、failed = 1 |
| UI-05 | speed_kmh = null | 页面提交 `speed_kmh=null`，命中 `SPEED-WINDOW-NULL`，最终 `REJECT` |

截图已保存：

```text
hh/evidence/screenshots/t5-ui-01-normal-three-tasks.png
hh/evidence/screenshots/t5-ui-02-window-confirm.png
hh/evidence/screenshots/t5-ui-03-user-cancel-reject.png
hh/evidence/screenshots/t5-ui-04-partial-success.png
hh/evidence/screenshots/t5-ui-05-speed-null.png
```

本轮未发现新的浏览器联调缺陷，未修改业务代码。

### 当前判断

T4：`PASS`。  
T5：`PASS`。  
真实 LLM：`NOT_RUN/WARNING`，不阻止 Mock MVP PASS。  
T6：`NOT_RUN`。

## AI 协作记录 12：修复前端设备故障勾选不生效

### 背景

浏览器人工联调后，黄华在 VS Code 本地运行前端页面时发现：设备故障区域点击“座椅加热故障”或“空调故障”后，页面没有出现勾选状态，影响手工验证执行器故障和部分成功场景。

### 问题现象

页面位置：

```text
设备故障
主驾车窗故障 / 座椅加热故障 / 空调故障
```

现象：

- 点击设备故障项后，checkbox 状态没有稳定更新。
- 影响手动选择 `SEAT_HEATER`、`CLIMATE` 等故障项。
- 后端规则未受影响，属于 T4 前端交互问题。

### AI 协助定位

AI 先检查 `frontend/src/components/VehicleConfig.vue`，发现设备故障使用 `el-checkbox-group + :value` 绑定；随后又根据页面仍不更新的现象，进一步定位到 `frontend/src/views/Home.vue` 中父组件用 `reactive const vehicleConfig` 直接做 `v-model`，对象更新链路在当前交互下不稳定。

### 人工判断

黄华确认该问题需要修复，但只允许最小改动前端交互，不修改 T3 规则、不修改后端接口、不改变业务枚举。

### 修复内容

修改文件：

```text
frontend/src/components/VehicleConfig.vue
frontend/src/views/Home.vue
```

修复方式：

- 将设备故障 checkbox 改为每个选项独立切换 `device_faults` 数组。
- 在 `Home.vue` 中取消对 `reactive const vehicleConfig` 的直接 `v-model` 整对象替换。
- 新增 `updateVehicleConfig()`，显式写回 `user_role`、`vehicle_state` 和 `device_faults`。

### 验证结果

已执行：

```text
npm run type-check
npm run test:run -- --reporter=verbose VehicleConfig
```

结果：

```text
type-check 通过
VehicleConfig 测试 1 个文件，2 passed，0 failed
```

### 当前结论

设备故障勾选不生效属于前端交互绑定问题，已完成最小修复并通过相关前端回归。T3 规则和后端接口未改动，T4/T5 的 Mock MVP PASS 结论不变。

## AI 协作记录 13：接入真实大模型 API 并保留 Mock/fallback

### 背景

黄华按提示词要求继续推进 T2 真实 LLM 接入。此前成员 A 的 T2 parser 已接入，但真实大模型 API 尚未完成服务端 callback 注册和真实场景验证。

### AI 的主要建议

AI 建议在不重写 T3 核心规则的前提下，新增服务端 `llm_client` 和配置层，通过 `AI_MODE=real` 注册真实 callback；同时保留 `AI_MODE=mock`、fallback 和现有 Pydantic/枚举结构。真实模型输出不得包含或覆盖 `decision`、`reason`、`matched_rule`，这些字段仍由 T3 生成。

### 人工判断

黄华确认本轮可以接入真实 API，但必须满足：

- 不输出、不复制、不记录 API Key 值。
- 不把密钥放入前端或 Vite 环境变量。
- 不修改 T3 已冻结的安全规则。
- Mock/fallback 主链路必须保持可用。
- 真实 LLM 只有在实际 API 场景通过后才能标记 PASS。

### 实际修改

修改和新增文件：

```text
backend/app/config.py
backend/app/ai_engine/llm_client.py
backend/app/ai_engine/prompt.py
backend/app/ai_engine/parser.py
backend/app/ai_engine/fallback.py
backend/app/main.py
backend/tests/test_llm_client.py
backend/tests/test_t2_parser.py
.tmp/t2_real_llm_verify.py
.tmp/t2_real_fallback_verify.py
huanghua-task/evidence/t2-real-llm-integration-record.md
huanghua-task/evidence/test-record.md
```

### 采纳与调整

采纳：新增 `AI_MODE=real` 真实 LLM callback，读取 `MINIMAX_API_KEY`、`LLM_BASE_URL`、`LLM_MODEL`、`LLM_TIMEOUT`、`LLM_MAX_RETRIES`。

采纳：保留 `AI_MODE=mock`，mock 模式不调用外部 API。

采纳：真实模型非法 JSON、空 tasks、未知枚举、HTTP 异常或缺 key 时进入 fallback。

调整：parser 同时兼容旧 `intents` 和新 `tasks`，避免破坏成员 A 已接入路径。

调整：旧测试中“非法 LLM JSON 直接报错”的预期改为“进入 fallback”，符合真实模型接入后的容错策略。

拒绝：不让 LLM 直接决定 `decision`、`reason`、`matched_rule`；即使模型输出这些字段，也由 T3 重新计算。

拒绝：不在任何证据或日志中写入 API Key 值。

### 验证结果

真实 API 场景：

| Case ID | 结果 |
|---|---|
| REAL-01 单任务 | PASS，真实调用成功，未 fallback |
| REAL-02 多任务 | PASS，真实调用成功，未 fallback |
| REAL-03 模糊表达 | PASS，真实调用成功，未 fallback |
| REAL-04 空调相对调低 | PASS，真实调用成功，未 fallback |

fallback 专项：

```text
used_fallback=true
服务正常
T3 继续执行
结果 PASS
```

自动化回归：

```text
T2/LLM 局部 pytest：28 passed
后端全量 pytest：85 passed
原始 T3 unittest：25 passed
前端 type-check：passed
前端 Vitest：7 files，21 passed
前端 build：passed
```

### 当前判断

T2 Mock：`PASS`。  
T2 Real LLM：`PASS`。  
T3：`PASS`。  
T4：`PASS`。  
T5：`PASS`。  
T6：`NOT_RUN`。

剩余 WARNING：真实模型响应耗时约 10-19 秒；后端 pytest 保留 1 个 Starlette/FastAPI TestClient 环境 warning；Vite build 有 chunk size warning。

## AI 协作记录 14：修复真实 LLM 前端页面请求超时

### 背景

黄华在前端页面使用真实 API 测试时，页面提示“请求超时，请重试”。

### 问题定位

AI 检查 `frontend/src/api/index.ts`，发现前端 axios timeout 固定为 `10000ms`。而本轮真实 LLM 验证中，模型响应耗时约 10-19 秒，因此前端可能在后端返回前先中断请求。

### 修复内容

修改文件：

```text
frontend/src/api/index.ts
```

修复方式：

- 将默认 API timeout 从 10 秒调整为 30 秒。
- 新增 `VITE_API_TIMEOUT_MS` 覆盖能力，便于真实 LLM 较慢时临时加长等待时间。

### 验证结果

已执行：

```text
npm run type-check
npm run test:run -- --reporter=verbose src/api/__tests__/command.test.ts
```

结果：

```text
type-check 通过
API 转换层测试 1 个文件，3 passed，0 failed
```

## AI 协作记录 15：补充 test-strategy 测试用例矩阵与演示路径

### 背景

黄华准备进入最终验收和答辩材料整理阶段，需要在测试策略中补齐可直接复现的测试用例矩阵和项目演示路径，方便说明 T2、T3、T4、T5 的职责边界、输入预期、证据路径和演示顺序。

### 输入

黄华提供提示词文件：

```text
D:\download\Codex提示词_补充test-strategy测试用例矩阵与演示路径.md
```

提示词明确要求本轮只修改：

```text
docs/test-strategy.md
```

并要求不修改业务代码、不重新执行测试、不改变当前 Gate。

### AI 的主要建议

AI 建议在原有测试分层之后新增“测试用例矩阵”，按 T2、Real LLM、T3、T4、T5 分组列出 Case ID、层级、需求或 AC、AI 模式、输入、车辆状态、预期 T2、预期 T3、确认动作、预期 Execute、summary/process_log、优先级和证据路径。

同时新增一条 5 至 8 分钟的项目演示路径，用于答辩时依次展示：

1. 真实 LLM 正常三任务。
2. 模糊表达和用户确认。
3. 高速安全边界。
4. 执行前状态变化复查。
5. 设备故障和部分成功。
6. 可选真实 LLM fallback。

### 人工判断

黄华确认本轮只补文档，不新增测试结果，不把测试策略写成执行记录；实际执行结果继续保留在 `huanghua-task/evidence/test-record.md` 和各专项 evidence 中。

### 实际修改

修改文件：

```text
docs/test-strategy.md
```

补充内容：

- 新增 `## 6. 测试用例矩阵`。
- 新增 40 条测试用例。
- 新增 P0/P1 优先级说明。
- 新增证据映射。
- 新增 `## 9. 项目演示路径`。
- 新增演示职责总结。
- 顺延后续章节编号，避免标题编号重复。

### 矩阵覆盖

```text
T2 用例数：8
Real LLM 用例数：5
T3 用例数：8
T4 用例数：7
T5 用例数：12
合计：40
P0 用例数：34
P1 用例数：6
```

覆盖范围：

- Mock 与真实 LLM。
- real fallback。
- 权限规则。
- 高速 10% / 11% 边界。
- `speed_kmh=null`。
- 执行前状态复查。
- 设备故障。
- 用户确认与取消。
- `task_id` 异常。
- process_log 与 summary。

### 验收判断

本轮未修改业务代码，未重新执行测试，未改变当前 Gate。

当前 Gate 保持：

```text
T1 PASS
T2 Mock PASS
T2 Real LLM PASS
T3 PASS
T4 PASS
T5 PASS
T6 NOT_RUN
```

## AI 协作记录 16：T6 最终验收 Review 与证据汇总

### 背景

黄华提供提示词文件：

```text
D:\download\Codex提示词_T6最终验收Review与证据汇总.md
```

要求在不新增业务功能、不重写已通过模块、不伪造证据的前提下，对 T1 至 T6 做最终验收 Review、证据汇总、测试与 AC 追踪，并形成答辩准备材料。

### AI 的主要建议

AI 建议先在最新代码状态下重新执行后端、原始 T3 和前端完整回归，确认上一次前端 timeout 修复之后没有引入回归；随后只更新 README、测试策略、测试记录、Review 证据和 ai-log，不改 T3 核心规则、不新增业务能力、不再次消耗真实 LLM API。

### 实际执行

回归命令与结果：

```text
python -m pytest backend/tests -q
结果：85 passed，1 warning

python -m unittest discover -s tests -p "test_*.py"
结果：25 passed

npm run type-check
结果：passed

npm run test:run -- --reporter=verbose
结果：7 files，21 passed

npm run build
结果：passed，存在 Vite chunk size warning
```

### 实际修改

修改文件：

```text
README.md
docs/test-strategy.md
huanghua-task/evidence/test-record.md
huanghua-task/evidence/review-record.md
huanghua-task/ai-log.md
```

主要内容：

- 新增 `huanghua-task/evidence/review-record.md`，记录 T6 Review 范围、已读文件、AC 追踪、T2/T3/T4/T5 Review、密钥检查、问题分级、最终 Gate 和答辩清单。
- 将 `docs/test-strategy.md` 中 T6 Gate 更新为 `PASS`。
- 将 `huanghua-task/evidence/test-record.md` 中 T6 Gate 更新为 `PASS`，并补充本轮最新回归结果。
- 将 README 更新为当前项目的运行、测试、演示、Gate 和证据入口说明。
- 将允许修改范围内的旧证据路径统一为实际目录 `huanghua-task/evidence`，并将真实 LLM 证据文件名统一为 `t2-real-integration-record.md`。

### 人工判断

采纳：T6 最终 Review 可标记为 `PASS`，因为当前 T1、T2 Mock、T2 Real LLM、T3、T4、T5 均已有可追溯证据，且最新回归通过。

修改：仅对文档和证据口径做收口，不修改业务代码，不重跑真实 LLM API，不伪造录屏或截图。

保留 WARNING：

- 真实 LLM 响应耗时曾记录约 10 到 19 秒，演示时建议保留 `AI_MODE=mock` 兜底。
- 后端 pytest 保留 1 个 Starlette/FastAPI TestClient 环境 warning。
- Vite build 存在 chunk size warning。

### 当前 Gate

```text
T1 PASS
T2 Mock PASS
T2 Real LLM PASS
T3 PASS
T4 PASS
T5 PASS
T6 PASS
```

## AI 协作记录 17：补充交给成员 A 的 T2/T3/T5 联调说明

### 背景

黄华发现前面缺少一份交给成员 A 的联调说明，需要补齐成员 B 视角下对 T2 parser、真实 LLM、Mock/fallback、T3/T5 消费边界和必测场景的说明材料。

### 实际修改

新增文件：

```text
huanghua-task/成员B给成员A联调说明.md
```

### 主要内容

- 当前 T2 Mock/fallback、T2 Real LLM、T3、T4、T5、T6 Gate 状态。
- 成员 A 需要关注的 T2 输出边界：T2 只负责结构化任务，不负责最终安全决策。
- `tasks` 字段契约：`task_id`、`target`、`action`、`value`、`unit`、`order`、`ambiguous`、`conflict`。
- `/api/command/analyze` 与 `/api/command/execute` 的请求/响应协作方式。
- `AI_MODE=mock` 与 `AI_MODE=real` 的联调边界和密钥安全要求。
- A 侧必测场景：正常单任务、多任务、模糊车窗、空调调低一点、关闭车窗、不支持设备、超过 5 个任务、真实 LLM fallback。
- B 侧 T3/T5 重点规则：权限、车速、故障、用户取消、执行前状态复查。
- 当前证据路径与最新回归结果。

### 人工判断

采纳：该文件作为补充交付材料，可直接发给成员 A 做联调对齐。

修改：仅新增说明文档和 ai-log 留痕，不修改业务代码、不改变当前 Gate。

拒绝：不在说明中写入 API Key，不让 T2 负责最终 `decision/reason/matched_rule`。


## AI 协作记录 19：T6 最终验收二次复核与证据更新

### 背景

黄华再次提供 `D:\download\Codex提示词_T6最终验收Review与证据汇总.md`。由于 T6 初次收口后又新增了真实 API 页面演示截图、交给成员 A 的联调说明和 `src` 产出代码汇总，本轮按 T6 提示词进行二次最终复核。

### 实际执行

重新执行回归：

```text
python -m pytest backend/tests -q
结果：85 passed，1 warning

python -m unittest discover -s tests -p "test_*.py"
结果：25 passed

npm run type-check
结果：passed

npm run test:run -- --reporter=verbose
结果：7 files，21 passed

npm run build
结果：passed，存在 Vite chunk size warning
```

补充复核内容：

```text
huanghua-task/evidence/screen-shot/
huanghua-task/成员B给成员A联调说明.md
src/
```

### 实际修改

修改文件：

```text
README.md
huanghua-task/evidence/test-record.md
huanghua-task/evidence/review-record.md
huanghua-task/ai-log.md
```

### 人工判断

采纳：真实 API 页面截图、成员 A 联调说明和 `src` 代码汇总均可纳入最终交付证据。

修改：将新增交付物和最新回归结果补入 `test-record`、`review-record` 和 README 证据入口。

拒绝：不修改业务代码，不重新接入新功能，不保存 API Key，不把运行缓存、`node_modules`、`dist` 或真实 `.env` 放入 `src`。

### 当前 Gate

```text
T1 PASS
T2 Mock PASS
T2 Real LLM PASS
T3 PASS
T4 PASS
T5 PASS
T6 PASS
项目总体 PASS
```

## AI 协作记录 20：参考模板重新进行 AI 审查并修复 CORS 本地地址问题

### 背景

黄华要求参考 `D:\hh\day4\project3\agent_review_report_1.md` 的模板重新思考并修改。该模板不是简单验收清单，而是要求列出候选问题、人工判断、最终选择、修改前后代码对比和验证证据。

### AI 的主要建议

AI 建议不要只把现有 T6 Review 重写成结论汇总，而是从真实联调风险中挑一个可验证的问题闭环处理。审查后发现：后端 CORS 原本只允许 `http://localhost:5173`，但项目历史启动、证据和用户本地页面中也使用过 `http://127.0.0.1:5173`，这会导致浏览器真实联调时出现 `Network Error`。

### 人工判断

采纳：将 CORS 本地 Origin 不一致作为本轮审查选中的问题处理。

修改：后端同时放行 `http://localhost:5173` 和 `http://127.0.0.1:5173`，并新增参数化 CORS 测试；同步更新 `src/backend/` 代码汇总副本和审查证据。

暂缓：真实 LLM 响应耗时波动、Vite chunk size warning 保留为非阻塞 warning，不在本轮扩展处理。

拒绝：不使用通配符 `*` 放开所有 Origin，不修改 T2 parser、T3 核心规则或 T5 执行逻辑。

### 实际修改

修改文件：

```text
backend/app/main.py
backend/tests/test_api_smoke.py
src/backend/app/main.py
src/backend/tests/test_api_smoke.py
README.md
huanghua-task/成员B给成员A联调说明.md
huanghua-task/evidence/agent-review-report.md
huanghua-task/evidence/test-record.md
huanghua-task/evidence/review-record.md
huanghua-task/ai-log.md
```

### 验证结果

```text
python -m pytest backend/tests -q
结果：87 passed，1 warning

python -m unittest discover -s tests -p "test_*.py"
结果：25 passed
```

### 当前 Gate

```text
T1 PASS
T2 Mock PASS
T2 Real LLM PASS
T3 PASS
T4 PASS
T5 PASS
T6 PASS
项目总体 PASS
```
