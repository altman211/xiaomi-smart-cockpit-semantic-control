# T2 证据留档

> 成员 A | 初版 2026-07-16 | 变更 #001 复验 2026-07-17
> 一键复现：`python run_all.py`（159 测试 + eval + demo）→ `results-all.txt`
> 版本留痕：teamwork 仓库 `liumengqing/` 提交 `936ec7f`（负责代码和过程材料，61 文件）

---

## 0. AI Native 流程自检总览

按"Spec 先行 → 契约冻结 → TDD → AI 协作留痕 → 量化评估 → 审查 → 门控 → 变更管理"全流程对照：

| # | 流程环节 | 要求 | 实际产出 | 证据文件 | 结果 |
|---|---------|------|---------|---------|:---:|
| 1 | Spec 先行 | 先写设计规格再动手 | 9 章设计规格，双层架构 + 降级路径 + 实现确认 | `spec/t2-ai-parser-v2.md` | ✅ |
| 2 | 契约冻结 | 接口三人确认后开发，不私改 | 未改 `shared/` 冻结区，新建 `ai_engine/`；字段差异有对照表 | `docs/field-mapping.md` | ✅ |
| 3 | TDD 测试先行 | 红 → 绿 → 重构 | 8 周期 + 变更 #001 增补 15 条，全程测试先行 | `docs/test-record.md` §4/§9 | ✅ 159/159 |
| 4 | AI 协作留痕 | 每条 AI 建议有人工判断 | 14 条记录，含 3 次明确拒绝（职责边界/MVP 范围/接口保护） | `ai-log.md` | ✅ |
| 5 | 量化评估 | 不凭感觉，用数据集验证 | 20 条 eval case，Mock LLM 与降级路径独立预期 | `ai_engine/tests/eval-cases.json` | ✅ 双路径 100% |
| 6 | 风险审查 | 上线前风险清单过一遍 | 6 类风险：0 高危，3 修 3 延期（非 MVP） | `review-checklist.md` | ✅ PASS |
| 7 | 代码审查 | AI 审查 + 人工确认修复 | 两轮：AI 深度审查 11 项 + 专业审查 7 项，全部修复 | `docs/test-record.md` §5/§6 | ✅ A- |
| 8 | Gate 门控 | 达标才进下一阶段 | T2 三条标准全过，变更 #001 后复验维持 | `gate-t2.md` | ✅ PASS |
| 9 | 真实 LLM 联调 | Mock 之外验证真实链路 | MiMo v2.5 接入，全链路 `used_fallback=False` | `docs/test-record1.md` | ✅ |
| 10 | 契约变更管理 | 改契约走 §14 流程，不私改一端 | 变更 #001：完整变更单 + 全量回归 + 文档三处同步 | 接口约定 §14.1、`ai-log.md` 记录 14 | ⚠️ 待 B/C 确认 |

**自检结论**：10 个环节 9 项闭环，1 项开放（变更 #001 变更单已按 §14 填写并标注"待 B、C 确认"，联调前需完成签字）。

---

## 1. 自己完成的部分

> 贡献口径（与 ai-log 一致）：算法代码由 AI 在我的约束下生成；我负责定约束、做决策、逐条验收、全绿放行。

| # | 完成项 | 类型 | 说明 |
|---|--------|------|------|
| 1 | T1 数据骨架 | 交付物 | `constants.py`（唯一枚举源）+ `models.py`（10 dataclass）+ 6 个 Mock JSON + 字段对照表，冻结后 B/C 并行开发的地基 |
| 2 | T2 AI 双层解析引擎 | 交付物 | `ai_engine/` 7 模块：LLM 语义提取（Layer 1）+ 确定性算法映射（Layer 2），Mock/真实/降级三态同一接口 |
| 3 | v1 问题发现 + v2 重构拍板 | 决策 | v1 输出不稳定是我实测发现并留档的；双层重构方案我评估后拍板采纳 |
| 4 | 降级路径 | **原创设计** | 契约只要求"预设解析结果兜底"（design.md §11），升级为"同一套 Layer 2 实时降级解析"是我提出的，eval 验证 100% |
| 5 | 无静默补全原则落地 | 原则落地 | PRD §7.5 职责边界 → 代码约束：认不出就 `value=null + ambiguous=true`，decision/reason 永远 None |
| 6 | 质量验收线 | 验收 | 拒绝/修正 AI 产出多次：BUG-2 不连坐、BUG-3 关键词碰撞、eval 预期修正 6 条、跨设备污染提问发现 |
| 7 | 真实 LLM 接入 | 集成 | 回调注入不改 parser；端点/模型名/max_tokens/timeout 逐项纠偏 |
| 8 | 契约变更 #001 主导 | 流程闭环 | 发现契约矛盾 → §14 变更单 → delta 实现 → 全量回归 → 待 B/C 确认 |

---

## 2. 遇到的问题与解决

| # | 问题 | 怎么发现 | 解决 | 证据 |
|---|------|---------|------|------|
| 1 | v1 让 LLM 直出 Task JSON，同一指令两次结果不一致 | 实测（失败记录留档） | v2 双层重构：LLM 只出 Intent 碎片，判断全部下沉到确定性代码 | spec §1、reflection.md |
| 2 | 一个不支持的设备连累整句（"开空调，调后视镜，加热座椅"全丢） | 验收时拒绝 AI 初版逻辑 | `continue` 跳过坏 intent，保留合法任务 + 错误记录，task_id 连续（BUG-2/CR-1） | ai-log 记录 4、test_parser |
| 3 | fallback 永久清空全局 LLM 回调 | TDD 测试红 | save/restore 模式（BUG-1） | ai-log 记录 5 |
| 4 | "加热"关键词跨语境碰撞（空调句被判成座椅） | 审查 | 从 SEAT_HEATER 词表移除（BUG-3） | ai-log 记录 1 |
| 5 | 契约 §9.2 承诺"调低一点→当前温度-1℃"，但请求缺当前温度、Task 缺方向，规则无法实现 | 契约走查 | 变更 #001：`vehicle_state` 加 2 个当前状态字段（可空）、Task 加 `delta`，走 §14 正式流程 | 契约 §14.1、ai-log 记录 14 |
| 6 | 模糊映射跨设备污染："座椅加热调低一点"产出 SEAT_HEATER + CELSIUS 脏数据 | 审查提问（"座椅有没有同款问题"）→ 实测坐实 | `FUZZY_AMOUNT_MAP` 按设备隔离 + 新增 `parse_delta`，增补 15 条测试 | ai-log 记录 14、test_layer2 |
| 7 | MiMo 接入三连坑：端点不对、模型名不对、首次响应 content 为空（reasoning 占满 1024 tokens） | 真实 API 联调 | 端点纠偏、`GET /v1/models` 探测模型、max_tokens 1024→4096、timeout 30→60s | test-record1.md、ai-log 记录 12 |
| 8 | Mock 与降级路径 unit 推断不一致（eval-04/13 双份预期） | eval 跑分对比 | mock 补模糊关键词，两路径行为与预期统一 | eval-cases.json、记录 14 |

---

## 3. 交付清单

| 交付物 | 给谁 | 内容 |
|--------|------|------|
| 数据骨架 | B、C | `shared/constants.py` + `models.py` + `mock/*.json`（冻结契约的代码形态） |
| AI 解析引擎 | B | `ai_engine/` 7 模块，`parse_command()` 返回 Task 前 9 字段（含 delta），`decision/reason` 留 B 填 |
| 真实 LLM 客户端 | B | `llm_client.py` + `.env.example` + `requirements.txt`，回调注入即用 |
| 联调说明 | B | `docs/handoff-a-to-b.md`（< 60 行，B 可独立跑通验证） |
| 过程材料 | 团队 / 评审 | spec、test-record ×2、ai-log、review-checklist、gate-t2、本文件 |
| 仓库提交 | teamwork 仓库 | `liumengqing/`（project + team，61 文件），提交 `936ec7f`"负责代码和过程材料" |

---

## 4. 证明材料索引

| 主张 | 证明材料 | 验证方式 |
|------|---------|---------|
| 159 测试全绿 | `results-all.txt`、`ai_engine/tests/results-*.txt` | `python run_all.py` 当场重跑 |
| eval 双路径 100% | `results-eval.json` / `results-eval.txt` | `python ai_engine/tests/run_eval.py` |
| TDD 8 周期 + 变更增补 | `docs/test-record.md` §4/§9 | 对照测试文件 |
| AI 协作 14 条含拒绝 | `ai-log.md` | 逐条有目的/输入/建议/人工判断/验证 |
| 真实 LLM 接通 | `docs/test-record1.md`（`used_fallback=False`） | 配 `.env.example` 可复跑 |
| 契约变更合规 | 接口约定 §14.1 变更单 | 对照 §14 模板逐项核对 |
| 版本留痕 | teamwork 仓库提交 `936ec7f` | GitLab 提交历史 |
| 演示 | `results-demo.txt` | `python ai_engine/tests/demo.py` |

---

## 5. 测试结果

| 套件 | 通过 | 文件 |
|------|:---:|------|
| engine_constants | 19/19 | `ai_engine/tests/results-engine_constants.txt` |
| layer2 | 72/72 | `ai_engine/tests/results-layer2.txt` |
| prompt | 10/10 | `ai_engine/tests/results-prompt.txt` |
| parser | 25/25 | `ai_engine/tests/results-parser.txt` |
| mock + fallback | 8/8 | `ai_engine/tests/results-mock_fallback.txt` |
| 集成测试 | 25/25 | `ai_engine/tests/results-integration.txt` |
| **合计** | **159/159** | |

一键验证：`python run_all.py` → `results-all.txt`（8/8 通过）

---

## 6. Eval 评估

| 路径 | Cases | Tasks |
|------|:-----:|:-----:|
| Mock LLM | 20/20 (100%) | 25/25 (100%) |
| 降级 | 20/20 (100%) | 25/25 (100%) |

数据集：`ai_engine/tests/eval-cases.json`（变更 #001 后 eval-04/13/20 更新为 delta 语义，两路径预期统一）
跑分：`python ai_engine/tests/run_eval.py` → `results-eval.txt` / `results-eval.json`

---

## 7. 演示

Mock LLM + 降级两路对比，8 个 AC 场景。`python ai_engine/tests/demo.py` → `results-demo.txt`

---

## 8. AC 覆盖

解析侧覆盖 12 个验收场景中的 10 个（"无车速""执行前复查"属规则/执行侧，由 B 的测试覆盖），详见 `docs/test-record.md` §3。

---

## 9. 风险审查

6 类风险审查：0 高风险，3 项已修（Prompt 注入、ReDoS、长度限制），3 项延期（非 MVP 范围）。结论 **PASS**。详见 `review-checklist.md`。

---

## 10. 代码审查

两轮审查全部修复：AI 深度审查 11 项（BUG-1 ~ LOW-11）+ 专业审查 7 项（CR-1 ~ CR-7）。评级 **A-**。详见 `docs/test-record.md` §5/§6。

---

## 11. AI 协作

14 条记录，每条含采纳/拒绝/修改理由；3 次明确拒绝（冲突类型裁决属 B 职责、不无限扩关键词表、全局回调不改参数注入）。详见 `ai-log.md`。

---

## 12. 设计规格

双层架构（LLM 语义提取 → 确定性算法映射）+ 降级路径（同一 Layer 2 换输入源）。`spec/t2-ai-parser-v2.md`。

---

## 13. 真实 LLM 集成

MiMo v2.5（OpenAI 兼容协议）通过回调注入接入，不改 parser 源码；LLM 不可用自动降级。
文件：`ai_engine/llm_client.py` + `ai_engine/.env.example` + `requirements.txt`。测试记录：`docs/test-record1.md`（全链路 `used_fallback=False`）。

---

## 14. 契约变更 #001（2026-07-17）

| 项 | 内容 |
|----|------|
| 动因 | §9.2"调低一点→当前温度降低1℃"缺数据支撑无法实现；模糊映射跨设备污染（座椅+CELSIUS） |
| 变更 | `vehicle_state` 加 `climate_celsius`/`seat_heater_level`（可空）；Task 加 `delta`；模糊映射按设备隔离 |
| 兼容 | 新字段可空/可缺省，缺省走原确认兜底流程，不阻塞并行开发 |
| 回归 | 159 测试 + 20 eval 双路径 100% 全绿；`decision/reason` 仍始终 None |
| 状态 | 变更单见接口约定 §14.1，**待 B、C 确认** |
