# Agents 坐席管理与权限

本文档说明坐席注册、列表与状态管理接口及其在工单分配中的应用建议。

## 概览
- 模块前缀：`{API_PREFIX}/agents`
- 模型要点：每个用户最多一个坐席记录（按租户），字段包含 `name`、`status`（`available|away|busy`）。
- 鉴权：需登录；列表接口返回当前租户下所有坐席，便于管理员或分配逻辑查看。

## 接口列表
1) 注册坐席（每个用户仅一条）
```
POST {API_PREFIX}/agents/register
Headers: Authorization: Bearer <token>, X-Tenant-ID: <tid>
Body: {"name":"Alice"}
```
效果：若不存在则创建；已存在则返回现有记录。

2) 列出坐席（当前租户）
```
GET {API_PREFIX}/agents/list
Headers: Authorization: Bearer <token>, X-Tenant-ID: <tid>
```
返回：`[{ id, name, status }, ...]`

3) 更新坐席状态（本人）
```
POST {API_PREFIX}/agents/status
Headers: Authorization: Bearer <token>, X-Tenant-ID: <tid>
Body: {"status":"available"}  # available|away|busy
```

## 与工单分配的协同
- 指派接口：`POST {API_PREFIX}/tickets/{ticket_id}/assign`（管理员）
  - 在指派逻辑中，建议优先选择 `status=available` 的坐席。
  - 可按“当前承载量”或“轮询”扩展策略（当前模型未包含负载字段，可在后续扩展）。
- 坐席自我状态维护：坐席主动标记 `away` 或 `busy` 可避免被指派新的工单。

## cURL 示例
```
# 注册坐席
curl -X POST -H "Authorization: Bearer $TOKEN" -H "X-Tenant-ID: $TID" \
  -H 'Content-Type: application/json' -d '{"name":"Alice"}' \
  "$BASE{API_PREFIX}/agents/register"

# 更新状态
curl -X POST -H "Authorization: Bearer $TOKEN" -H "X-Tenant-ID: $TID" \
  -H 'Content-Type: application/json' -d '{"status":"busy"}' \
  "$BASE{API_PREFIX}/agents/status"

# 列表
curl -H "Authorization: Bearer $TOKEN" -H "X-Tenant-ID: $TID" \
  "$BASE{API_PREFIX}/agents/list"
```

## 最佳实践
- 权限控制：如需限制非管理员访问坐席列表，可在路由上增加 `require_roles("admin")`；当前默认允许租户内所有已登录用户查看。
- 状态一致性：前端在坐席进入接待/离开时及时更新状态，降低误指派。
- 审计与日志：在实际生产中可记录状态变更历史，便于排查和绩效分析。

