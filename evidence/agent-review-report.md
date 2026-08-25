# Agent Review Report

## 1. 审查对象

项目：AI 智能座舱语音任务编排与安全确认 MVP  
工作区：`D:\hh\day5`  
审查范围：本次按模板重新审查 T6 最终验收材料、真实 API 页面联调路径、CORS 配置、测试记录和 `src` 产出代码副本。

本次只处理本人选中的问题 1：本地前端地址 `http://127.0.0.1:5173` 与后端 CORS 放行地址不一致，可能导致浏览器真实联调出现 `Network Error`。

## 2. 三维审查表

### 需求符合性

| 项目 | 内容 |
|---|---|
| 检查对象 | `backend/app/main.py`、`backend/tests/test_api_smoke.py`、`src/backend/` 对应副本 |
| 任务要求 | 前端真实页面必须能稳定调用后端 API，支持本地演示和成员联调 |
| 实际行为 | 修改前，后端只放行 `http://localhost:5173`，但历史运行和证据中也使用过 `http://127.0.0.1:5173` |
| 判断依据 | 真实页面曾出现 `Network Error`，且 Vite 本地地址常见为 `localhost` 或 `127.0.0.1` 两种形式 |

### 变更范围与复杂度

| 项目 | 内容 |
|---|---|
| 范围定位 | FastAPI CORS 配置和 API smoke 测试 |
| 无关内容 | 不修改 T2 parser、T3 规则引擎、T5 执行逻辑、前端业务交互 |
| 复杂度判断 | 低复杂度，只增加一个本地允许源和两个参数化 CORS 测试 |
| 简化依据 | 本问题属于本地联调环境配置，不应改业务接口或规则判断 |

### 行为风险与验证证据

| 项目   | 内容                                                       |
| ---- | -------------------------------------------------------- |
| 风险场景 | 用户从 `http://127.0.0.1:5173` 打开前端，浏览器预检未被 CORS 放行         |
| 行为影响 | 前端显示 `Network Error` 或请求失败，影响真实页面演示证据补齐                  |
| 验证方法 | 新增 CORS 参数化测试，覆盖 `localhost:5173` 和 `127.0.0.1:5173`     |
| 证据状态 | 后端全量回归 `87 passed, 1 warning`；原始 T3 unittest `25 passed` |

## 3. 候选问题与人工判断

### 问题 1

问题：CORS 只允许 `http://localhost:5173`，未允许 `http://127.0.0.1:5173`。  
状态：必须处理。  
本人决定：修改。  
判断依据：项目 README、证据和实际启动历史中同时出现两种本地前端地址；用户曾在真实页面联调时遇到 `Network Error`。  
验证方法：新增 `test_cors_allows_local_frontend_origins()`，覆盖两个本地 Origin。

### 问题 2

问题：真实 LLM 响应耗时约 10 至 19 秒，页面可能等待较久。  
状态：重要但非阻塞。  
本人决定：暂缓，不在本轮继续修改。  
判断依据：前端已将默认 timeout 调整为 30 秒，并支持 `VITE_API_TIMEOUT_MS` 配置；该问题属于外部模型响应性能，不影响 Mock 兜底演示。

### 问题 3

问题：Vite build 存在 chunk size warning。  
状态：非阻塞 warning。  
本人决定：暂缓。  
判断依据：构建已通过，warning 不影响 MVP 主流程和答辩演示。

## 4. 最终问题选择

最终选择问题 1。

优先级最高的原因：

1. 直接影响浏览器真实联调和截图取证。
2. 与用户已经遇到过的 `Network Error` 现象一致。
3. 修复范围小，不触碰 T2/T3/T5 业务边界。
4. 可以通过自动化测试稳定覆盖。

根因：后端 CORS 放行列表只包含 `localhost`，而本地开发和演示可能从 `127.0.0.1` 打开前端。

## 5. 修改前后代码对比

### 修改前代码

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

### 修改后代码

```python
LOCAL_FRONTEND_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=LOCAL_FRONTEND_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

### 新增测试

```python
@pytest.mark.parametrize("origin", ["http://localhost:5173", "http://127.0.0.1:5173"])
def test_cors_allows_local_frontend_origins(origin):
    response = client.options(
        "/health",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == origin
```

### 修改说明

本次只放行同一 Vite 本地前端端口的两种常见主机名，不扩大到通配符 `*`，也不改变后端业务接口。

同步修改了 `src/backend/` 中的产出代码副本，保证提交/归档材料与实际运行目录一致。

## 6. 三项验证

| 验证项 | 命令或方法 | 修改后证据 | 状态 |
|---|---|---|---|
| V1 目标问题 | CORS 参数化测试 | `localhost:5173` 和 `127.0.0.1:5173` 均返回对应 `access-control-allow-origin` | PASS |
| V2 核心回归 | `python -m pytest backend/tests -q` | `87 passed, 1 warning` | PASS |
| V3 T3 保护 | `python -m unittest discover -s tests -p "test_*.py"` | `Ran 25 tests`，`OK` | PASS |

完整验证记录：

| 命令 | 结果 | 状态 |
|---|---|---|
| `python -m pytest backend/tests -q` | `87 passed, 1 warning` | PASS |
| `python -m unittest discover -s tests -p "test_*.py"` | `25 passed` | PASS |

## 7. 未处理问题

问题 2：真实 LLM 响应耗时波动。  
保留原因：已有前端 timeout 配置和 Mock 兜底，属于演示策略和外部服务性能问题。

问题 3：Vite chunk size warning。  
保留原因：构建通过，不影响本次 MVP 验收。

## 8. 书面总结

本次重新审查后，选择处理 CORS 本地地址不一致问题。它不属于业务规则缺陷，但会直接影响真实页面联调和截图证据获取，且与历史 `Network Error` 现象一致。修复采用最小范围方式：后端同时允许 `localhost:5173` 与 `127.0.0.1:5173`，并新增自动化测试锁定该行为。

该修改没有改变 T2 的解析职责、T3 的最终安全判断，也没有改变 T5 的执行前复查与模拟执行逻辑。后端全量和原始 T3 回归均通过。

## 9. 最终结论

最终状态：`PASS`。

通过条件确认：

1. 问题 1 已确认并修复。
2. 修改范围清晰，未触碰 T3 核心规则。
3. 新增 CORS 测试有效。
4. 后端全量回归通过。
5. 原始 T3 unittest 通过。
6. `src` 代码汇总副本已同步。
7. 未新增依赖。
8. 未记录或暴露真实 API Key。
