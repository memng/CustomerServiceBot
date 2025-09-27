# 前端常用请求头与错误码速查

本文件为前端联调提供常用请求头、通用错误码与排查建议。

## 常用请求头
- `Authorization: Bearer <token>`
  - 说明：登录成功后返回的 `access_token`；多数受保护接口需要。
- `X-Tenant-ID: <tid>`
  - 说明：多租户环境中用于指定租户上下文；若未提供，后端尝试从 token 中的 `tid` 获取。
- `Content-Type: application/json`
  - 说明：POST/PUT JSON 请求的默认类型。
- `Content-Type: multipart/form-data`
  - 说明：文件上传使用；字段名为 `file`。

## 常见响应码
- 200/201：成功
- 400：Bad Request（参数非法、业务校验失败），示例：文件类型不允许、旧密码错误。
- 401：Unauthorized（未认证/凭证无效），示例：缺少或错误的 Bearer token。
- 403：Forbidden（无权限），示例：非管理员访问管理员接口、非指派坐席更新工单状态。
- 404：Not Found（资源不存在或越权时隐藏），示例：访问他人会话消息时返回 404。
- 429：Too Many Requests（限流触发），响应头包含：
  - `X-RateLimit-Limit`
  - `X-RateLimit-Remaining`
  - `X-RateLimit-Window`

## 获取与刷新 Token
- 登录：`POST {API_PREFIX}/auth/login` 返回 `access_token`
- 刷新：`POST {API_PREFIX}/auth/refresh` 使用现有 Token 再签发
- 登出：`POST {API_PREFIX}/auth/logout`（无状态占位）

## 多租户与 WebSocket
- REST：建议所有受保护请求都带 `X-Tenant-ID`（管理员控制台尤为重要）。
- WS：`/ws/chat` 需要 `X-Tenant-ID` 或 `?tenant=xxx`；返回消息包含 `tenant_id` 与 AI 回复文本。

## 常见问题排查
- 401：
  - 是否缺少 `Authorization` 头；Bearer 前缀是否正确；Token 是否过期。
  - 若启用强制中间件鉴权（`AUTH_MIDDLEWARE_ENABLED=true`），公开名单是否正确配置。
- 403：
  - 当前用户角色是否满足（admin/agent/user）；某些接口需要管理员或被指派坐席。
- 404：
  - 资源是否属于当前用户与租户；越权访问被视为未找到（安全策略）。
- 429：
  - 是否在短时间内过多调用相同路径；可阅读响应头了解限制信息。

## cURL 片段模版
```
BASE=http://localhost:8000
API_PREFIX=/api/v1
TID=1
TOKEN=xxx

# JSON POST
curl -X POST -H "Authorization: Bearer $TOKEN" -H "X-Tenant-ID: $TID" \
  -H 'Content-Type: application/json' -d '{"key":"value"}' \
  "$BASE$API_PREFIX/path"

# 文件上传
curl -X POST -H "Authorization: Bearer $TOKEN" -H "X-Tenant-ID: $TID" \
  -F file=@./README.md \
  "$BASE$API_PREFIX/messages/upload"
```

