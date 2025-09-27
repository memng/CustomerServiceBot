# Analytics 使用说明

本文档说明 `{API_PREFIX}/analytics/summary` 统计接口的权限要求、返回字段与示例。

## 概览
- 路由：`GET {API_PREFIX}/analytics/summary`
- 权限：需要管理员角色（`admin`）。
- 作用域：按当前租户聚合统计（基于 `X-Tenant-ID` 或 token 中的 `tid`）。

## 返回字段
- `counts`（对象）：各项总数
  - `conversations`：对话总数
  - `messages`：消息总数（通过关联会话按租户统计）
  - `knowledge_docs`：知识库文档总数
  - `tickets`：工单总数
  - `agents`：坐席总数
  - `users`：用户总数
- `ticket_by_status`（对象）：按工单状态分布（键为状态，值为计数），例如：
  - `pending`、`assigned`、`in_progress`、`resolved`、`closed`、`cancelled`

## 示例
```
GET {API_PREFIX}/analytics/summary
Headers: Authorization: Bearer <admin-token>, X-Tenant-ID: <tid>
```
响应：
```
{
  "counts": {
    "conversations": 12,
    "messages": 128,
    "knowledge_docs": 15,
    "tickets": 3,
    "agents": 2,
    "users": 5
  },
  "ticket_by_status": {
    "pending": 2,
    "assigned": 1
  }
}
```

## 错误与提示
- 401 未认证：缺少或无效的 Bearer token。
- 403 无权限：当前用户非管理员。

## 最佳实践
- 面板展示：可直接读取 `counts` 与 `ticket_by_status` 绘制概览卡片和状态分布饼图。
- 时间序列：如需趋势图，可在后续新增按日/周聚合接口，或在服务端预聚合缓存。

