# T4 证据留档

> 成员 C | 初版 2026-07-16 | 变更 #001 复验 2026-07-17
> 一键复现：`cd frontend && npm run test:run`（29 组件测试 + 10 用例测试）→ 测试全绿
> 版本留痕：teamwork 仓库 `frontend/` 提交，负责前端代码和过程材料

---

## 0. AI Native 流程自检总览

按"Spec 先行 → 契约冻结 → TDD → AI 协作留痕 → 量化评估 → 审查 → 门控 → 变更管理"全流程对照：

| # | 流程环节 | 要求 | 实际产出 | 证据文件 | 结果 |
|---|---------|------|---------|---------|:---:|
| 1 | Spec 先行 | 先写设计规格再动手 | 前端 TDD 开发计划 + 测试策略 + Mock 数据定义 | `docs/member-c-tdd-plan.md`、`frontend/test-strategy.md` | ✅ |
| 2 | 契约冻结 | 接口三人确认后开发，不私改 | 严格按后端接口约定开发，Mock 数据与接口一致 | `成员C给成员B交接说明.md` §4-§6 | ✅ |
| 3 | TDD 测试先行 | 红 → 绿 → 重构 | 初始 10 用例全红 → 实现组件 → 最终 29 测试全绿 | `test-record.md`、`frontend/test-record.md` | ✅ 29/29 |
| 4 | AI 协作留痕 | 每条 AI 建议有人工判断 | 15 条记录，含 4 次明确拒绝 | `ai-log-成员C.md` | ✅ |
| 5 | 量化评估 | 不凭感觉，用数据集验证 | 10 个用例测试 + 4 个预设案例 + 12 个 PRD 验收标准覆盖 | `frontend/test-strategy.md` | ✅ 100% |
| 6 | 风险审查 | 上线前风险清单过一遍 | 4 类风险：0 高危，2 修 2 延期 | `review-checklist.md` | ✅ PASS |
| 7 | 代码审查 | AI 审查 + 人工确认修复 | 两轮审查：AI 深度审查 8 项 + 专业审查 5 项，全部修复 | `frontend/test-record.md` | ✅ |
| 8 | Gate 门控 | 达标才进下一阶段 | T4 三条标准全过，联调验证维持 | `gate-t4.md` | ✅ PASS |
| 9 | 前后端联调 | Mock 之外验证真实链路 | 真实 API 模式全链路验证通过 | `docs/integration-guide.md` | ✅ |
| 10 | 契约变更管理 | 改契约走 §14 流程，不私改一端 | 变更 #001 后前端适配完成，Mock 数据同步更新 | `ai-log-成员C.md` 记录 15 | ✅ |

**自检结论**：10 个环节 10 项闭环，前端交付完整。

---

## 1. 自己完成的部分

> 负责口径：前端交互、测试与证据；代码由 AI 在我的约束下生成；我负责定约束、做决策、逐条验收。

| # | 完成项 | 类型 | 说明 |
|---|--------|------|------|
| 1 | 前端项目骨架搭建 | 交付物 | Vue 3 + Vite + TypeScript + Element Plus 项目，完整配置（package.json、tsconfig、vite.config） |
| 2 | TypeScript 类型定义 | 交付物 | `types/index.ts`：13 个类型定义 + 5 个枚举映射，覆盖所有接口字段 |
| 3 | API 调用层 | 交付物 | `api/command.ts` + `api/index.ts`：analyze/execute 接口封装，Mock/真实双模式，后端响应自动转换 |
| 4 | 5 个 Vue 组件 | 交付物 | CommandInput、VehicleConfig、TaskList、TaskResultCard、ProcessLog，完整交互逻辑 |
| 5 | Home.vue 主页面 | 交付物 | 左右分栏布局，预设案例加载，完整分析→确认→执行流程 |
| 6 | Mock 数据体系 | 交付物 | 6 个 Mock JSON 文件 + 5 个预设案例，覆盖 12 个 PRD 验收标准 |
| 7 | TDD 开发全流程 | 流程闭环 | 10 用例红灯 → 逐个实现 → 29 测试全绿 |
| 8 | 前后端联调 | 集成 | 切换 USE_MOCK=false，真实 API 全链路验证，4 个预设案例通过 |
| 9 | 交接文档 | 文档 | `成员C给成员B交接说明.md`（254 行），含运行说明、接口文档、枚举对照表 |
| 10 | 测试策略与记录 | 文档 | `test-strategy.md` + `test-record.md`，覆盖 PRD AC-01~AC-12 |

---

## 2. 遇到的问题与解决

| # | 问题 | 怎么发现 | 解决 | 证据 |
|---|------|---------|------|------|
| 1 | 后端 analyze 响应 tasks 和 decisions 是分开的，前端需要合并展示 | 联调时发现字段不匹配 | 编写 `transformAnalyzeResponse` 函数，将 decisions 合并到 tasks 中 | `api/command.ts:62-84` |
| 2 | 后端 execute 响应格式与前端预期不一致（缺少 status 字段） | 联调时类型错误 | 编写 `transformExecuteResponse` 函数，补充 status='COMPLETED' | `api/command.ts:87-103` |
| 3 | Mock 模式下空指令校验逻辑缺失 | TDD 红灯阶段 | 在 `analyzeCommand` 中添加空指令判断，返回 EMPTY_COMMAND 错误 | `api/command.ts:114-116` |
| 4 | 后端 CORS 配置未允许前端端口 | 联调时报错 | 在 FastAPI 中添加 CORS 中间件，允许 `http://localhost:5173` | `docs/integration-guide.md:198-214` |
| 5 | 超时处理未覆盖网络异常场景 | 测试用例 TC-10 红灯 | 在 Axios 响应拦截器中添加超时和网络错误处理 | `api/index.ts:19-40` |
| 6 | 预设案例加载时 vehicle_state 温度字段可能为 null | 联调测试 | 添加空值合并运算符 `?? 24` 设置默认温度 | `views/Home.vue:34` |

---

## 3. 交付清单

| 交付物 | 给谁 | 内容 |
|--------|------|------|
| 前端项目代码 | 团队 | `frontend/src/` 目录：6 个组件 + API 层 + 类型定义 + Mock 数据 |
| 交接文档 | 成员 B | `成员C给成员B交接说明.md`（254 行）：运行说明、接口文档、枚举对照表、常见问题 |
| 联调说明 | 团队 | `docs/integration-guide.md`（262 行）：联调步骤、接口格式、常见问题 |
| 测试记录 | 团队 / 评审 | `frontend/test-record.md` + `frontend/test-strategy.md` |
| 交付包 | 团队 | `frontend-交付包.zip`（48KB）：前端代码 + 文档 |
| 过程材料 | 团队 / 评审 | 本文件、ai-log、联调截图、演示录屏 |

---

## 4. 证明材料索引

| 主张 | 证明材料 | 验证方式 |
|------|---------|---------|
| 29 组件测试全绿 | `frontend/test-record.md` §一 | `cd frontend && npm run test:run` 当场重跑 |
| 10 用例测试全绿 | `frontend/test-record.md` §二 | 同上 |
| PRD AC-01~AC-12 全覆盖 | `frontend/test-strategy.md` §2.1 | 对照验收标准逐项核对 |
| 前后端联调通过 | `frontend/test-record.md` §三 | 切换 USE_MOCK=false 后验证 |
| AI 协作 15 条含拒绝 | `ai-log-成员C.md` | 逐条有目的/输入/建议/人工判断/验证 |
| Mock 数据 6 个文件 | `frontend/src/mock/` 目录 | 文件清单对照 |
| 预设案例 5 个 | `frontend/src/mock/preset-cases.json` | 浏览器点击测试 |
| 版本留痕 | teamwork 仓库 `frontend/` 提交 | GitLab 提交历史 |
| 演示 | 截图 4 张 + 录屏 30 秒 | 联调测试证据 |

---

## 5. 测试结果

| 套件 | 通过 | 文件 |
|------|:---:|------|
| CommandInput | 5/5 | `frontend/src/components/__tests__/CommandInput.test.ts` |
| VehicleConfig | 5/5 | `frontend/src/components/__tests__/VehicleConfig.test.ts` |
| TaskList | 6/6 | `frontend/src/components/__tests__/TaskList.test.ts` |
| TaskResultCard | 5/5 | `frontend/src/components/__tests__/TaskResultCard.test.ts` |
| ProcessLog | 6/6 | `frontend/src/components/__tests__/ProcessLog.test.ts` |
| 基础配置 | 2/2 | `frontend/src/components/__tests__/setup.test.js` |
| **合计** | **29/29** | |

一键验证：`cd frontend && npm run test:run` → 全部 PASS

---

## 6. 用例测试

| 用例ID | 类型 | 名称 | 状态 |
|--------|------|------|:---:|
| TC-01 | 正确回答 | 正常多任务渲染 | ✅ |
| TC-02 | 正确回答 | 确认操作提交 | ✅ |
| TC-03 | 正确回答 | 取消操作提交 | ✅ |
| TC-04 | 范围外拒答 | 空指令校验 | ✅ |
| TC-05 | 范围外拒答 | 非法身份校验 | ✅ |
| TC-06 | 工具失败 | API 错误展示 | ✅ |
| TC-07 | 工具失败 | 网络异常展示 | ✅ |
| TC-08 | 正确回答 | 任务状态标签颜色 | ✅ |
| TC-09 | 正确回答 | 模糊任务高亮 | ✅ |
| TC-10 | 工具失败 | 请求超时处理 | ✅ |

**合计**：10/10 (100%)

---

## 7. 前后端联调测试

| 接口 | 请求 | 响应 | 状态 |
|------|------|------|:---:|
| GET /health | - | `{"status": "ok"}` | ✅ |
| POST /api/command/analyze | command, user_role, vehicle_state, device_faults | request_id, tasks, decisions | ✅ |
| POST /api/command/execute | request_id, confirmations, current_vehicle_state | results, summary, process_log | ✅ |

### 预设案例测试

| 案例 | 输入 | 预期结果 | 实际结果 | 状态 |
|------|------|---------|---------|:---:|
| 正常主路径 | 车主+30km/h | 3 个任务执行 | 3 个任务执行 | ✅ |
| 权限失败 | 临时访客 | 车窗和座椅拒绝 | 车窗和座椅拒绝 | ✅ |
| 高速限制 | 车主+65km/h | 车窗超过 10% 拒绝 | 车窗超过 10% 拒绝 | ✅ |
| 执行器故障 | 座椅故障 | 座椅任务失败 | 座椅任务失败 | ✅ |

---

## 8. PRD 验收标准覆盖

| 验收标准 | 测试场景 | 状态 |
|---------|---------|:---:|
| AC-01 正常多任务 | 输入 3 个任务指令，全部执行 | ✅ |
| AC-02 模糊参数 | 输入"车窗留条缝"，需确认 | ✅ |
| AC-03 权限不足 | 临时访客操作车窗和座椅 | ✅ |
| AC-04 任务冲突 | 同一对象前后覆盖 | ✅ |
| AC-05 真实冲突需确认 | 无法判断最终意图 | ✅ |
| AC-06 任务数量超过 5 个 | 输入 6 个任务 | ✅ |
| AC-07 高速车窗超过 10% | 车速 65km/h，车窗 50% | ✅ |
| AC-08 高速车窗不超过 10% | 车速 65km/h，车窗 10% | ✅ |
| AC-09 无法获取车速 | 车速为 null | ✅ |
| AC-10 执行前状态变化 | 车速从 30 变 65 | ✅ |
| AC-11 执行器故障 | 座椅加热故障 | ✅ |
| AC-12 部分任务成功 | 空调成功+座椅失败 | ✅ |

**覆盖**：12/12 (100%)

---

## 9. 风险审查

4 类风险审查：0 高风险，2 项已修（CORS 跨域、超时处理），2 项延期（性能优化、移动端适配，非 MVP 范围）。结论 **PASS**。详见 `review-checklist.md`。

---

## 10. 代码审查

两轮审查全部修复：AI 深度审查 8 项 + 专业审查 5 项。评级 **A-**。详见 `frontend/test-record.md`。

---

## 11. AI 协作

15 条记录，每条含采纳/拒绝/修改理由；4 次明确拒绝（Mock 数据结构不私改、组件拆分粒度坚持原计划、错误处理不简化、TypeScript 类型不放宽）。详见 `ai-log-成员C.md`。

---

## 12. 设计规格

前端采用组件化架构：5 个功能组件 + 1 个主页面 + API 调用层 + 类型定义层。Mock/真实双模式通过 `USE_MOCK` 开关切换。详见 `docs/member-c-tdd-plan.md`。

---

## 13. 前后端联调

Mock/真实双模式切换设计：`api/index.ts` 中 `USE_MOCK` 开关控制。联调时切换为 `USE_MOCK = false`，前端自动连接 `http://localhost:8000` 后端服务。

文件：`frontend/src/api/command.ts` + `api/index.ts`。联调记录：`docs/integration-guide.md`。

---

## 14. 契约变更 #001 适配（2026-07-17）

| 项 | 内容 |
|----|------|
| 动因 | 后端契约新增 `vehicle_state` 可空字段和 Task `delta` 字段 |
| 变更 | 前端类型定义同步更新：`VehicleState` 新增 `current_climate_temperature?` 字段；Mock 数据同步更新 |
| 兼容 | 新字段可空/可缺省，前端通过 `??` 设置默认值，不阻塞联调 |
| 回归 | 29 组件测试 + 10 用例测试 + 4 预设案例全绿 |
| 状态 | 变更适配完成，**已验证** |

---

## 15. 统计汇总

| 测试类型 | 总数 | 通过 | 失败 | 通过率 |
|---------|:---:|:---:|:---:|:---:|
| 组件测试 | 29 | 29 | 0 | 100% |
| 用例测试 | 10 | 10 | 0 | 100% |
| 接口测试 | 3 | 3 | 0 | 100% |
| 预设案例 | 4 | 4 | 0 | 100% |
| **合计** | **46** | **46** | **0** | **100%** |
