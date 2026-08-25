# 成员 C 给成员 B 的前端交接说明

## 1. 交付物清单

| 文件 | 说明 |
|------|------|
| `frontend-交付包.zip` | 前端代码 + 文档（48KB） |
| 截图（4张） | 联调测试证据 |
| 录屏（1个） | 30秒演示视频 |

## 2. 如何运行前端

### 2.1 解压交付包

```bash
# 解压到项目目录
# 假设你的项目在 D:\hh\day5
```

### 2.2 安装依赖

```bash
cd D:\hh\day5\frontend
npm install
```

### 2.3 启动前端

```bash
npm run dev
```

访问：http://localhost:5173

### 2.4 连接后端

确保你的后端服务已启动（http://127.0.0.1:8000），前端会自动调用后端 API。

如果需要切换 Mock 模式，修改 `src/api/index.ts`：

```typescript
export const USE_MOCK = true  // 改为 true 使用 Mock
export const USE_MOCK = false // 改为 false 使用真实 API
```

## 3. 前端项目结构

```
frontend/
├── src/
│   ├── api/                    # API 调用层
│   │   ├── index.ts            # Axios 客户端配置
│   │   └── command.ts          # analyze/execute 接口
│   ├── components/             # 5 个 Vue 组件
│   │   ├── CommandInput.vue    # 指令输入
│   │   ├── VehicleConfig.vue   # 车辆配置（身份/车速/故障/空调温度）
│   │   ├── TaskList.vue        # 任务列表展示
│   │   ├── TaskResultCard.vue  # 结果卡片
│   │   └── ProcessLog.vue      # 过程记录时间线
│   ├── views/
│   │   └── Home.vue            # 主页面
│   ├── types/
│   │   └── index.ts            # TypeScript 类型定义
│   ├── mock/                   # Mock 数据
│   └── __tests__/              # 测试文件
├── package.json
├── tsconfig.json
└── vite.config.ts
```

## 4. 前端调用的 API 接口

### 4.1 分析指令

```
POST /api/command/analyze
```

**请求格式**：

```json
{
  "command": "把车窗留条缝，空调调到22度",
  "user_role": "OWNER",
  "vehicle_state": {
    "speed_kmh": 30,
    "current_climate_temperature": 24
  },
  "device_faults": []
}
```

**响应格式**：

```json
{
  "request_id": "req-xxx",
  "tasks": [...],
  "decisions": [...]
}
```

### 4.2 执行命令

```
POST /api/command/execute
```

**请求格式**：

```json
{
  "request_id": "req-xxx",
  "confirmations": [
    {"task_id": "task-01", "confirmed": true}
  ],
  "current_vehicle_state": {
    "speed_kmh": 30,
    "current_climate_temperature": 24
  }
}
```

**响应格式**：

```json
{
  "request_id": "req-xxx",
  "status": "COMPLETED",
  "results": [...],
  "summary": {...},
  "process_log": [...]
}
```

## 5. 前端需要的字段

### 5.1 分析响应中需要的字段

| 字段 | 类型 | 说明 |
|------|------|------|
| request_id | string | 请求 ID |
| tasks | array | 任务列表 |
| tasks[].task_id | string | 任务 ID |
| tasks[].target | string | 控制对象（DRIVER_WINDOW/SEAT_HEATER/CLIMATE） |
| tasks[].action | string | 动作（OPEN/CLOSE/SET_LEVEL/SET_TEMPERATURE） |
| tasks[].value | number | 参数值 |
| tasks[].unit | string | 单位（PERCENT/LEVEL/CELSIUS/NONE） |
| tasks[].order | number | 顺序 |
| tasks[].ambiguous | boolean | 是否模糊 |
| tasks[].conflict | boolean | 是否冲突 |
| decisions | array | 判断结果 |
| decisions[].task_id | string | 任务 ID |
| decisions[].decision | string | 判断状态（EXECUTE/REQUIRE_CONFIRMATION/REJECT/FAILED） |
| decisions[].reason | string | 判断原因 |

### 5.2 执行响应中需要的字段

| 字段 | 类型 | 说明 |
|------|------|------|
| request_id | string | 请求 ID |
| status | string | 状态（COMPLETED） |
| results | array | 结果列表 |
| results[].task_id | string | 任务 ID |
| results[].final_status | string | 最终状态（EXECUTE/REJECT/FAILED） |
| results[].reason | string | 结果原因 |
| summary.total | number | 总任务数 |
| summary.success | number | 成功数 |
| summary.rejected | number | 拒绝数 |
| summary.failed | number | 失败数 |

## 6. 枚举值对照表

### 用户身份

| 前端 | 后端 |
|------|------|
| OWNER | OWNER |
| AUTHORIZED_USER | AUTHORIZED_USER |
| TEMPORARY_GUEST | TEMPORARY_GUEST |

### 控制对象

| 前端 | 后端 | 中文 |
|------|------|------|
| DRIVER_WINDOW | DRIVER_WINDOW | 主驾车窗 |
| SEAT_HEATER | SEAT_HEATER | 座椅加热 |
| CLIMATE | CLIMATE | 空调温度 |

### 动作

| 前端 | 后端 | 中文 |
|------|------|------|
| OPEN | OPEN | 打开 |
| CLOSE | CLOSE | 关闭 |
| SET_LEVEL | SET_LEVEL | 设置档位 |
| SET_TEMPERATURE | SET_TEMPERATURE | 设置温度 |

### 单位

| 前端 | 后端 | 中文 |
|------|------|------|
| PERCENT | PERCENT | 百分比 |
| LEVEL | LEVEL | 档位 |
| CELSIUS | CELSIUS | 摄氏度 |
| NONE | NONE | 无单位 |

### 判断状态

| 前端 | 后端 | 中文 |
|------|------|------|
| EXECUTE | EXECUTE | 直接执行 |
| REQUIRE_CONFIRMATION | REQUIRE_CONFIRMATION | 需确认 |
| REJECT | REJECT | 拒绝 |
| FAILED | FAILED | 失败 |

## 7. 测试用例

前端包含 30 个测试用例，可以通过以下命令运行：

```bash
cd D:\hh\day5\frontend
npm run test:run
```

## 8. 常见问题

### Q1: 前端启动后页面空白

检查：
1. 后端服务是否启动（http://127.0.0.1:8000/health）
2. 浏览器控制台是否有错误
3. 是否正确安装了依赖（npm install）

### Q2: 前端调用后端报 CORS 错误

确保后端 CORS 配置允许 http://localhost:5173

### Q3: 前端显示"网络连接失败"

检查后端服务是否正常运行。

### Q4: 如何切换 Mock 模式

修改 `src/api/index.ts`：

```typescript
export const USE_MOCK = true  // Mock 模式
export const USE_MOCK = false // 真实 API 模式
```

## 9. 联系方式

如有问题，请联系成员 C。
