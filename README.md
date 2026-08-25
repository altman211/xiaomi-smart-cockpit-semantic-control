# 小米智能座舱语义控制

## 项目说明

本项目由本人主导完成，当前仓库按个人项目交付版本整理。仓库中的过程性材料用于记录开发与验证过程。

## 服务端

```bash
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

访问：

```text
http://127.0.0.1:8000/docs
http://127.0.0.1:8000/health
```

运行测试：

```bash
python -m pytest backend/tests
python -m unittest discover -s tests -p "test_*.py"
```

## 前端

```bash
cd frontend
npm install
npm run dev
```

访问：

```text
http://localhost:5173
```

## 开发顺序

1. 先启动服务端。
2. 再启动前端。
3. 默认使用 `AI_MODE=mock`。
4. 不提交 `.env` 或真实 API 密钥。
