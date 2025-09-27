# 客服机器人平台（MVP）

一个基于 FastAPI + Vue3（PrimeVue）的多租户客服系统最小可运行版本，包含登录注册、聊天、知识库、工单、租户与用户管理、分析看板等功能。

前后端均已集成深色主题；前端组件统一采用 PrimeVue 并结合项目配色做了样式融合。

## 功能特性

- 多租户与权限
  - `X-Tenant-ID` 头与 JWT 携带的 `tid` 识别租户
  - 角色：superadmin、admin（租户管理员）、agent（客服）、user
  - 超级管理员可创建租户，并在创建时一并创建租户管理员账号
- 聊天与 WebSocket 通知
  - 会话列表与消息记录，支持会话重命名
  - 新建会话后，首条用户消息触发“自动摘要命名”（LLM 可选，未配置时使用启发式摘要）
  - WebSocket 通知通道：`/ws/chat`、`/ws/notifications`
- 知识库
  - 新增/编辑/删除/批量导入
  - 文件上传（CSV/Markdown 等）与重建索引（RAG 可选）
- 工单与客服
  - 简化的工单创建与状态管理；将用户消息的“需要人工”作为触发条件示例
  - 升级用户为 agent 时自动补齐 Agent 记录
- 分析看板
  - 核心计数与工单状态汇总
- 任务队列（可选）
  - Celery + Redis 作为 broker/result backend，处理异步向量化等任务
  - 建议通过 Flower 监控任务状态

## 目录结构

- 后端：`backend/`（FastAPI 应用，代码位于 `backend/app/`）
- 前端：`frontend/`（Vue3 + Vite + PrimeVue）
- 文档：`docs/`

详细约定见 `AGENTS.md`。

## 快速开始

### 后端（FastAPI）

环境变量：复制 `backend/.env.example` 至 `backend/.env` 并按需修改。

安装依赖（任选其一）：

```bash
cd backend
# 使用 uv（推荐）
uv venv && . .venv/bin/activate
uv pip install -e .[dev]

# 或使用 pip
python -m venv .venv && . .venv/bin/activate
pip install -e .[dev]
```

初始化数据库（创建 system/root 超管与 demo/demo 示例租户与账号）：

```bash
python -m app.scripts.init_db
```

若是首次引入“租户基础信息”字段，请执行一次性迁移脚本：

```bash
python -m app.scripts.migrate_add_tenant_fields
```

启动 API：

```bash
uvicorn app.main:get_app --factory --reload --port 8000
```

日志：默认写入 `backend/data/logs`，可在 `backend/.env` 配置 LOG_DIR、LOG_LEVEL、LOG_RETENTION_DAYS。

### 前端（Vue 3 + Vite + PrimeVue）

```bash
cd frontend
npm install
npm run dev
```

打开 `http://localhost:5173`。

首次安装失败或找不到 `primevue/*` 组件时，请确保：
- Node 版本 ≥ 16
- `npm i primevue@^3 primeicons@^6` 已安装完成，并重启 dev server

## 关键配置与环境变量

- 数据库：`DATABASE_URL`（默认 SQLite：`backend/data/dev.db`）
- Redis：
  - Celery broker：`REDIS_URL`（例如 `redis://localhost:6379/0`）
  - Celery 结果：`CELERY_RESULT_BACKEND`（建议同指向 Redis）
- 邮件：`SMTP_*`（用于发送验证码；开发环境可降级为控制台输出）
- OpenAI（可选，用于更好回复与会话标题生成）：`OPENAI_API_KEY`、`OPENAI_BASE_URL`、`OPENAI_MODEL`
- 其他：`AUTH_PUBLIC_PATHS`、`AUTH_PUBLIC_PREFIXES`、`UPLOAD_DIR` 等见 `backend/app/core/config.py`

## 核心 API（节选）

- Auth
  - `POST /api/v1/auth/login` 登录
  - `POST /api/v1/auth/register/send-code` 发送验证码
  - `POST /api/v1/auth/register` 用户注册（默认需租户管理员审批）
  - `POST /api/v1/auth/tenant/register/send-code` / `POST /api/v1/auth/tenant/register` 租户自助注册（需超管审批）
- Chat
  - `GET /api/v1/chat/conversations` / `POST /api/v1/chat/conversations`
  - `GET /api/v1/chat/conversations/{id}/messages` / `POST .../messages`
  - `PUT /api/v1/chat/conversations/{id}/title` 修改会话名称（新增）
  - WebSocket：`/ws/chat`（连接参数：`?token=JWT&tenant=tid`）
- Knowledge
  - `POST /api/v1/knowledge/docs`、`PUT /api/v1/knowledge/docs/{id}`、`DELETE /api/v1/knowledge/docs/{id}`
  - `GET /api/v1/knowledge/docs/page?page=1&size=10&q=...`
  - `POST /api/v1/knowledge/upload` 文件上传
  - `POST /api/v1/knowledge/reindex` 重建索引
- Tenants（超级管理员）
  - `POST /api/v1/tenants/` 创建租户（支持基础信息：联系人/域名/描述，并创建租户管理员）
  - `PUT /api/v1/tenants/{id}` 更新名称/状态/基础信息
  - `GET /api/v1/tenants/?q=&status_filter=&page=&size=` 列表分页
- Admin（租户管理员）
  - `GET /api/v1/admin/users` 租户用户列表
  - `POST /api/v1/admin/users/{id}/role`、`POST /api/v1/admin/users/{id}/status`

## WebSocket 与多进程说明

当前项目内置进程内 WebSocket 连接管理（单 worker 正常）。如果需要多 worker/多实例广播通知，建议引入 Redis Pub/Sub（每个进程订阅频道，本进程仅转发给本地连接），或使用 Redis Streams 实现可回放事件。请按部署需要扩展 `backend/app/ws/manager.py`（目前未默认启用跨进程总线）。

## Celery 任务与监控（可选）

安装并启动 Worker：

```bash
cd backend
pip install -e .[worker]
set REDIS_URL=redis://localhost:6379/0          # Windows (PowerShell 用 $env:REDIS_URL)
set CELERY_RESULT_BACKEND=redis://localhost:6379/0
celery -A app.core.celery_app:celery_app worker -l info -E
```

监控（Flower）：

```bash
celery -A app.core.celery_app:celery_app flower --port=5555
```

在 FastAPI 接口中不要使用 `AsyncResult.get()` 阻塞等待，可通过“查询接口 + 轮询”的方式读取 `state/info/result`；或者在后台任务完成时通过 WebSocket 做实时推送（离线则由轮询兜底）。

## 前端 UI（PrimeVue 深色主题）

- 主题：`lara-dark-blue`，并在 `frontend/src/primevue-overrides.css` 做了色板融合
- 顶部导航：PrimeVue Menubar，按角色显示对应入口（聊天/知识库/管理员/工单/客服/租户/分析）
- 聊天页：
  - 左侧会话栏固定宽度，右侧消息区内部滚动，发送条吸底
  - 支持内联重命名；首条用户消息后自动生成标题
- 知识库：上传使用 PrimeVue FileUpload，表单与按钮统一风格
- 分析页：按钮与卡片统一深色风格

## 调试与常见问题

- PrimeVue 组件导入失败：
  - 确认安装 `primevue@^3`、`primeicons@^6` 并重启 Vite
  - 如某组件路径变更，请参考 PrimeVue 3 文档（例如 `Textarea` 取代旧的 `InputTextarea`）
- WebSocket 连接 401/403：确认前端在请求头携带 JWT 与 `X-Tenant-ID`，WS 连接参数携带 `token` 与 `tenant`
- Windows 路径/权限：若端口或文件锁冲突，重启 dev server 或以管理员权限运行

## 开发规范

- Python：Black（line length 100）+ isort（profile=black），类型提示优先
- 前端：Vue3 + TS，组件 PascalCase，变量 camelCase
- 测试：后端 `pytest`，尽量小而精的单测与关键流程集成测试

---

如需进一步扩展（例如引入 Redis Pub/Sub 实现跨进程 WS 广播、为 Celery 增加任务查询接口、或对移动端做适配），欢迎提 Issue 或直接提交 PR。
