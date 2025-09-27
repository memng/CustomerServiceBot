# 角色与权限矩阵（Tenants/Admin/Agents/Tickets/Chat/Knowledge/Analytics/Messages）

本矩阵帮助快速确认不同角色在各模块的典型操作权限。具体以实现为准（必要时服务端会再次校验 Token、角色与资源归属）。

角色说明：
- admin：租户管理员
- agent：坐席（由用户在当前租户注册生成）
- user：普通用户
- public：无需鉴权（受 AuthMiddleware 与公开名单控制）

## 路由权限概览
- Auth（`{API_PREFIX}/auth`）
  - login/register：public
  - me/refresh/logout/change-password：user/agent/admin
- Tenants（`{API_PREFIX}/tenants`）：admin
- Admin（`{API_PREFIX}/admin`）：admin
- Analytics（`{API_PREFIX}/analytics`）：admin
- Agents（`{API_PREFIX}/agents`）：user/agent/admin
- Tickets（`{API_PREFIX}/tickets`）：
  - 创建与列表：user/agent/admin（同租户）
  - 指派：admin
  - 状态更新：admin 或 已指派的 agent
- Chat（`{API_PREFIX}/chat`）：user/agent/admin（仅限本人/本租户会话）
- Knowledge（`{API_PREFIX}/knowledge`）：user/agent/admin
- Messages（`{API_PREFIX}/messages`）：user/agent/admin（仅限本人/本租户会话/消息）
- WebSocket：
  - `/ws/chat`：public（需 `X-Tenant-ID` 或 `?tenant=`）
  - `/ws/notifications`：public（占位）
- 静态：
  - `/files/**`：public（映射 `UPLOAD_DIR`）

## 关键规则与实现细节
- 资源归属：
  - Chat/Message 会话与消息均需验证“同租户 + 本人拥有”后返回，越权访问表现为 404（防止枚举）。
- Tickets：
  - assign：`require_roles("admin")` 强制管理员权限。
  - status：管理员或被指派坐席可更新；校验 `assigned_agent_id` 与当前用户对应的 agent 身份。
- Agents：
  - register/status/list 需登录；默认允许租户内任意登录用户查看坐席列表，可按需改为仅管理员。
- AuthMiddleware（可选强制）：
  - `AUTH_MIDDLEWARE_ENABLED=true` 时，所有非公开端点必须携带有效 Bearer Token；公开名单可通过 `AUTH_PUBLIC_PATHS` 与 `AUTH_PUBLIC_PREFIXES` 扩展。

## 典型组合
- 后台控制台（管理员）：启用 Admin、Tenants、Analytics、Tickets 指派，前端统一带 `Authorization` 与 `X-Tenant-ID`。
- 坐席工作台：使用 Agents 状态切换与 Tickets 状态流转；Agents.list 用于可视化在线/忙碌状态。
- 用户门户：使用 Chat 与 Messages（以及 Knowledge 检索）完成自助问答与对话记录查看。

