# 后端接口路由清单

本项目为 FastAPI 应用，统一的 REST 前缀由环境变量 `API_PREFIX` 控制（默认 `/api/v1`）。

- 健康检查与实时通信（不受 `API_PREFIX` 影响）
  - GET `/health`
  - WebSocket `/ws/chat`（需要请求头 `X-Tenant-ID` 或查询参数 `tenant`）
  - WebSocket `/ws/notifications`
  - 静态文件 `/files/**`（映射 `UPLOAD_DIR`，示例：`/files/{tenant_id}/<filename>`）

以下路由真实路径均为：`{API_PREFIX} + <模块前缀> + <路径>`

## Auth（认证） prefix: `/auth`
- POST `{API_PREFIX}/auth/login`
- POST `{API_PREFIX}/auth/register`
- POST `{API_PREFIX}/auth/refresh`
- POST `{API_PREFIX}/auth/logout`
- POST `{API_PREFIX}/auth/change-password`
- GET `{API_PREFIX}/auth/me`

说明：除 `login` 外，其余接口需要 `Authorization: Bearer <token>`。

## Chat（对话） prefix: `/chat`
- GET `{API_PREFIX}/chat/conversations`
- POST `{API_PREFIX}/chat/conversations`
- GET `{API_PREFIX}/chat/conversations/{conversation_id}/messages`
- GET `{API_PREFIX}/chat/sessions/{session_id}/messages`
- POST `{API_PREFIX}/chat/conversations/{conversation_id}/messages`

## Knowledge（知识库） prefix: `/knowledge`
- POST `{API_PREFIX}/knowledge/docs`
- GET `{API_PREFIX}/knowledge/docs`
- GET `{API_PREFIX}/knowledge/docs/page`
- PUT `{API_PREFIX}/knowledge/docs/{doc_id}`
- DELETE `{API_PREFIX}/knowledge/docs/{doc_id}`
- POST `{API_PREFIX}/knowledge/reindex`
- POST `{API_PREFIX}/knowledge/docs/batch`
- POST `{API_PREFIX}/knowledge/upload`

## Agents（坐席/客服） prefix: `/agents`
- POST `{API_PREFIX}/agents/register`
- GET `{API_PREFIX}/agents/list`
- POST `{API_PREFIX}/agents/status`

## Tickets（工单） prefix: `/tickets`
- POST `{API_PREFIX}/tickets/`
- GET `{API_PREFIX}/tickets/`
- POST `{API_PREFIX}/tickets/{ticket_id}/assign`
- POST `{API_PREFIX}/tickets/{ticket_id}/status`

## Tenants（租户） prefix: `/tenants`
- POST `{API_PREFIX}/tenants/`
- GET `{API_PREFIX}/tenants/`
- GET `{API_PREFIX}/tenants/{tenant_id}`
- PUT `{API_PREFIX}/tenants/{tenant_id}`

## Admin（租户管理员） prefix: `/admin`
- GET `{API_PREFIX}/admin/users`
- POST `{API_PREFIX}/admin/users/{user_id}/role`
- POST `{API_PREFIX}/admin/users/{user_id}/status`

## Analytics（统计） prefix: `/analytics`
- GET `{API_PREFIX}/analytics/summary`

## Messages（消息） prefix: `/messages`
- GET `{API_PREFIX}/messages/conversations/{conversation_id}` (page,size)
- POST `{API_PREFIX}/messages/` (conversation_id, content)
- DELETE `{API_PREFIX}/messages/{message_id}`
- POST `{API_PREFIX}/messages/upload` (UploadFile)

## 认证与多租户说明
- 认证：除 `GET /health` 与 `POST {API_PREFIX}/auth/login` 外，其余 REST 接口均需携带 `Authorization: Bearer <token>`。
- 多租户：
  - REST：可在请求头 `X-Tenant-ID` 指定（优先），未指定时使用 token 内的 `tid`。
  - WebSocket：使用请求头 `X-Tenant-ID` 或查询参数 `tenant`。
