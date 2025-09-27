# Chat 模块使用说明（含 AI 回复与人工转接）

本说明覆盖 `{API_PREFIX}/chat` 相关接口与 `/ws/chat` WebSocket，用于对话创建、消息发送、AI 回复以及人工转接触发。

## 概览
- 前缀：`{API_PREFIX}/chat`
- 鉴权：除公开端点外需 `Authorization: Bearer <token>`；多租户建议携带 `X-Tenant-ID`。
- AI 回复：`POST {API_PREFIX}/chat/conversations/{conversation_id}/messages` 在保存用户消息后调用 AI 生成回复并保存。
- 人工转接：内部启发式 `need_human_transfer()` 命中后创建工单（`tickets` 表），状态初始为 `pending`。

## 接口列表
- 会话
  - `GET {API_PREFIX}/chat/conversations` 列出当前用户最近 20 个会话
  - `POST {API_PREFIX}/chat/conversations` 创建会话（返回 `id` 与 `session_id`）
- 消息
  - `GET {API_PREFIX}/chat/conversations/{conversation_id}/messages` 按会话列出消息
  - `GET {API_PREFIX}/chat/sessions/{session_id}/messages` 按 `session_id` 列出消息
  - `POST {API_PREFIX}/chat/conversations/{conversation_id}/messages` 发送消息（触发 AI 回复与可能的工单）
- WebSocket
  - `WS /ws/chat` 实时对话（需 `X-Tenant-ID` 或 `?tenant=`）

## cURL 示例
- 创建会话：
```
curl -X POST -H "Authorization: Bearer $TOKEN" \
  -H "X-Tenant-ID: $TID" -H "Content-Type: application/json" \
  -d '{"title":"新会话"}' \
  "$BASE{API_PREFIX}/chat/conversations"
```
- 发送消息并触发 AI 回复：
```
curl -X POST -H "Authorization: Bearer $TOKEN" \
  -H "X-Tenant-ID: $TID" -H "Content-Type: application/json" \
  -d '{"content":"你好，帮我查一下退货流程"}' \
  "$BASE{API_PREFIX}/chat/conversations/$CONV_ID/messages"
```
- 按会话获取消息：
```
curl -H "Authorization: Bearer $TOKEN" -H "X-Tenant-ID: $TID" \
  "$BASE{API_PREFIX}/chat/conversations/$CONV_ID/messages"
```
- WebSocket：
```
# 示例：使用 websocat / wscat
wscat -c "ws://localhost:8000/ws/chat?tenant=$TID"
> 你好
< {"tenant_id":"1","ai_response":"...AI 回复..."}
```

## 人工转接（工单）
- 触发：当 `need_human_transfer(用户消息)` 返回 True 时，会自动创建工单记录（`status=pending`）。
- 处理：管理员可通过 Tickets 接口指派/更新状态：
  - `POST {API_PREFIX}/tickets/{ticket_id}/assign`
  - `POST {API_PREFIX}/tickets/{ticket_id}/status`

## 错误码与说明
- 401 未认证：缺少或无效的 Bearer token。
- 403 无权限：越权访问他人会话。
- 404 未找到：会话不存在或不属于当前用户/租户。

## 最佳实践
- 使用 `X-Tenant-ID` 明确租户上下文；WS 必须提供租户（头或查询参数）。
- 需要更实时体验可优先使用 `/ws/chat`；REST 适合历史加载与可靠写入。
- 工单创建后可结合 Agents/Tickets 模块进行人工处理闭环。

