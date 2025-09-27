# 消息 API 使用说明（Messages）

本文介绍 `{API_PREFIX}/messages` 模块的接口、鉴权方式与示例，便于在前后端联调时快速调用。

## 总览
- 前缀：`{API_PREFIX}/messages`
- 鉴权：除公开端点外均需 `Authorization: Bearer <token>`；多租户建议携带 `X-Tenant-ID` 头。
- 与 Chat 模块区别：Messages 提供“通用的消息增删查与上传”，不会自动生成 AI 回复；如需带 AI 回复与工单联动，请使用 Chat 模块的发送接口。

## 接口列表
1) 分页获取对话消息
```
GET {API_PREFIX}/messages/conversations/{conversation_id}?page=1&size=50
Headers: Authorization: Bearer <token>, X-Tenant-ID: <tid>
```
响应：
```
{
  "items": [
    {"id": 1, "sender_type": "user", "content": "hi", "created_at": "..."},
    {"id": 2, "sender_type": "ai",   "content": "hello", "created_at": "..."}
  ],
  "total": 2
}
```

2) 发送消息（不会触发 AI 回复）
```
POST {API_PREFIX}/messages/
Headers: Authorization: Bearer <token>, X-Tenant-ID: <tid>
Body: {"conversation_id": 123, "content": "用户消息"}
```
响应：`MessageOut`

3) 删除消息（仅允许删除 sender_type = "user" 的消息）
```
DELETE {API_PREFIX}/messages/{message_id}
Headers: Authorization: Bearer <token>, X-Tenant-ID: <tid>
```
响应：`{"deleted": 1}` 或 `{"deleted": 0}`

4) 文件上传
```
POST {API_PREFIX}/messages/upload
Headers: Authorization: Bearer <token>, X-Tenant-ID: <tid>
Form: file=<UploadFile>
```
响应：
```
{
  "filename": "xxx.pdf",
  "stored_as": "xxx_1.pdf",
  "size": 1024,
  "content_type": "application/pdf",
  "tenant_id": 1,
  "url": "/files/1/xxx_1.pdf"
}
```

## cURL 示例
- 分页消息：
```
curl -H "Authorization: Bearer $TOKEN" \
     -H "X-Tenant-ID: $TID" \
     "$BASE{API_PREFIX}/messages/conversations/123?page=1&size=20"
```

- 发送消息（仅保存，不触发 AI）：
```
curl -X POST -H "Authorization: Bearer $TOKEN" \
     -H "X-Tenant-ID: $TID" -H "Content-Type: application/json" \
     -d '{"conversation_id":123,"content":"你好"}' \
     "$BASE{API_PREFIX}/messages/"
```

- 删除消息：
```
curl -X DELETE -H "Authorization: Bearer $TOKEN" \
     -H "X-Tenant-ID: $TID" \
     "$BASE{API_PREFIX}/messages/456"
```

- 上传文件：
```
curl -X POST -H "Authorization: Bearer $TOKEN" \
     -H "X-Tenant-ID: $TID" \
     -F file=@./README.md \
     "$BASE{API_PREFIX}/messages/upload"
```

## 错误与限制
- 401 未认证：未携带或携带无效的 Bearer token（或在中间件强制模式下访问受限端点）。
- 403 禁止删除：删除非用户消息（sender_type != "user"）。
- 404 资源不存在：`conversation_id` 不属于当前用户/租户或消息不存在。
- 400 文件不合法：类型不在白名单或超出 `MAX_FILE_SIZE`。

## 最佳实践
- 若需要 AI 自动回复或工单联动，请使用 Chat 模块：
  - `POST {API_PREFIX}/chat/conversations/{conversation_id}/messages`
- 上传后的访问路径：使用响应中的 `url`，服务端静态映射 `/files/**` 指向 `UPLOAD_DIR`。

