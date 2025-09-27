# Tickets 工单处理流程（触发、指派与状态流转）

本文档说明工单从创建到结案的典型流程，以及相关接口与角色权限建议。

## 概览
- 模块前缀：`{API_PREFIX}/tickets`
- 触发来源：
  - 自动：Chat 发送消息时，启发式 `need_human_transfer()` 命中会创建工单（status=`pending`）。
  - 手动：调用 `POST {API_PREFIX}/tickets/` 主动创建工单。
- 权限：创建/查询需要登录；指派通常由管理员（admin）执行；状态更新允许管理员或已指派坐席。

## 数据模型要点
- 字段：`tenant_id`、`session_id`、`user_id`、`title`、`description`、`priority`、`status`、`assigned_agent_id` 等。
- 状态枚举：`pending | assigned | in_progress | resolved | closed | cancelled`。
- 优先级枚举：`low | medium | high | urgent`。

## 接口列表
1) 创建工单（手动）
```
POST {API_PREFIX}/tickets/
Headers: Authorization: Bearer <token>, X-Tenant-ID: <tid>
Body: {"session_id":"<session>","title":"人工请求","description":"...","priority":"high"}
```
响应：`{ id, session_id, title, status, priority, assigned_agent_id }`

2) 查询工单（可按状态/坐席过滤）
```
GET {API_PREFIX}/tickets/?status_filter=pending&assigned_agent_id=123
Headers: Authorization: Bearer <token>, X-Tenant-ID: <tid>
```

3) 指派工单（管理员）
```
POST {API_PREFIX}/tickets/{ticket_id}/assign
Headers: Authorization: Bearer <admin-token>, X-Tenant-ID: <tid>
Body: {"agent_id": 10}
```
效果：设置 `assigned_agent_id`，并将 `status` 置为 `assigned`。

4) 更新工单状态（管理员或被指派坐席）
```
POST {API_PREFIX}/tickets/{ticket_id}/status
Headers: Authorization: Bearer <token>, X-Tenant-ID: <tid>
Body: {"status":"in_progress"}
```
允许取值：`pending|assigned|in_progress|resolved|closed|cancelled`。

## 典型处理流程
1) 触发：Chat 侧检测到“转人工”需求，自动 `pending` 工单。
2) 指派：管理员分配给空闲坐席（`assigned`）。
3) 处理：坐席接手并开始处理（`in_progress`）。
4) 解决：问题解决（`resolved`），确认无误后可最终关闭（`closed`）。
5) 取消：若误触发或无效请求，可标记为 `cancelled`。

## cURL 示例
```
# 创建（手动）
curl -X POST -H "Authorization: Bearer $TOKEN" -H "X-Tenant-ID: $TID" \
  -H 'Content-Type: application/json' \
  -d '{"session_id":"'$SESSION'","title":"用户请求人工","priority":"high"}' \
  "$BASE{API_PREFIX}/tickets/"

# 指派（管理员）
curl -X POST -H "Authorization: Bearer $ADMIN_TOKEN" -H "X-Tenant-ID: $TID" \
  -H 'Content-Type: application/json' -d '{"agent_id":10}' \
  "$BASE{API_PREFIX}/tickets/$TIDK/assign"

# 更新状态（坐席或管理员）
curl -X POST -H "Authorization: Bearer $TOKEN" -H "X-Tenant-ID: $TID" \
  -H 'Content-Type: application/json' -d '{"status":"in_progress"}' \
  "$BASE{API_PREFIX}/tickets/$TIDK/status"
```

## 最佳实践
- 指派策略：结合 Agents 模块的坐席状态（available/away/busy）进行指派，避免超载。
- 审批与备注：如需更细致的处理记录，可扩展备注/日志表，记录状态变更人、时间与理由。
- 告警通知：可在指派与状态变更时通过通知通道（如 `/ws/notifications` 或外部 IM）通知相关人员。

