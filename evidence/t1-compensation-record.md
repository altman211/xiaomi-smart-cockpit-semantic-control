# T1 补偿任务记录

## 1. 为什么补做 T1

团队已完成技术栈冻结和 T3 权限与安全规则引擎，但前期并行开发时没有先搭建统一的 FastAPI、Vue、Pydantic、Mock、CORS 和本地运行骨架。为避免后续 T2、T4、T5 联调缺少统一载体，本次补做 T1。

## 2. 补做前项目状态

| 检查项 | 结果 |
|---|---|
| `frontend/` | 不存在 |
| `backend/` | 不存在 |
| T3 规则引擎 | `src/rule_engine.py` |
| T3 测试 | `tests/test_rule_engine.py` |
| Python 版本 | Python 3.13.9 |
| Vue/Vite/FastAPI 文件 | 不存在 |
| `.env`、`.gitignore`、README | 不存在 |
| T3 独立测试 | 25 项通过 |

## 3. 已保留的 T3 文件和测试

| 原位置 | 新位置 | 说明 |
|---|---|---|
| `src/rule_engine.py` | `backend/app/rule_engine.py` | 保留 T3 核心规则 |
| `tests/test_rule_engine.py` | `backend/tests/test_rule_engine.py` | 保留 T3 回归测试 |

T3 核心业务判断、规则顺序、规则 ID 和测试预期未重写。

## 4. 新增项目骨架

| 目录或文件 | 用途 |
|---|---|
| `backend/app/main.py` | FastAPI 入口、`/health`、两个业务接口 |
| `backend/app/schemas.py` | Pydantic 请求、任务、响应模型 |
| `backend/app/ai_parser.py` | Mock AI 解析入口 |
| `backend/app/adapters.py` | API 模型与 T3 字典结构转换 |
| `backend/app/executor.py` | 最小执行、确认和执行前复查 |
| `backend/app/store.py` | 内存保存 `request_id` 和任务状态 |
| `backend/tests/test_api_smoke.py` | API 烟雾测试 |
| `frontend/` | Vue 3 + Vite + TypeScript + Axios 最小骨架 |
| `.env.example` | 环境变量示例 |
| `.gitignore` | 排除 `.env`、缓存和构建产物 |
| `README.md` | 本地运行说明 |

## 5. 前端启动方法

```bash
cd frontend
npm install
npm run dev
```

当前环境未识别 `node` 和 `npm` 命令，因此本次未能实际启动 Vue。前端骨架、Axios 封装和 Mock 文件已创建，需在具备 Node/npm 的环境中补做启动截图或运行记录。

## 6. 服务端启动方法

```bash
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

## 7. FastAPI `/docs` 访问结果

服务端启动后访问 `http://127.0.0.1:8000/docs`，验证结果为 HTTP 200。

## 8. `/health` 结果

```json
{
  "status": "ok"
}
```

## 9. `/analyze` 示例

API 烟雾测试验证：返回 `request_id`、结构化任务，并且至少一个任务结果来自 T3，命中 `AMBIG-REQUIRE-CONFIRMATION`。

命令行真实 HTTP 验证时发现 PowerShell/urllib 中文 JSON 请求存在编码影响，Mock parser 可能未识别中文关键词。该问题不影响 TestClient 烟雾测试，但后续前端联调时需要用浏览器/Axios 再验证中文传输。

## 10. `/execute` 示例

用户确认时返回 `COMPLETED`，任务可进入 `EXECUTE`。用户取消确认时返回 `REJECT`，命中 `CONFIRMATION-USER-CANCEL`。

执行前车速从 30 km/h 变为 60 km/h 且车窗打开 50% 时，重新判断并返回 `REJECT`，命中 `SPEED-WINDOW-HIGH-GT-10`。

## 11. T3 回归测试结果

命令：

```bash
python -m unittest discover -s tests -p "test_*.py"
```

结果：25 项通过，0 项失败。

## 12. API 烟雾测试结果

命令：

```bash
python -m pytest backend/tests
```

结果：35 项通过，0 项失败。其中 API 烟雾测试 10 项通过，迁入后的 T3 回归测试 25 项通过。

## 13. CORS 联调结果

对 `http://127.0.0.1:8000/api/command/analyze` 发起 OPTIONS 预检：

```json
{
  "Status": 200,
  "AllowOrigin": "http://localhost:5173",
  "AllowMethods": "GET, POST"
}
```

## 14. 已知问题

1. 当前环境未安装或未识别 Node/npm，Vue 只能完成骨架创建，未能实际启动。
2. 命令行真实 HTTP 中文 JSON 请求存在编码影响，需在 Axios 前端联调时复核中文指令。
3. `AI_MODE=real` 尚未接入，当前仅实现 Mock 解析入口。

## 15. 当前 Gate

T1 Gate：`WARNING`

原因：后端、API、CORS、T3 回归和证据均已完成；但当前环境无法启动 Vue，前端真实运行证据待补。

T3 Gate：保持 `PASS`。

T5 状态：骨架阻塞已基本解除，但建议补齐 Vue 启动验证后再正式进入完整 T5。
