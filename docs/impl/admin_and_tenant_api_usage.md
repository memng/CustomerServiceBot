# Admin 与 Tenants API 使用说明

本文给出管理员与租户相关 API 的使用方式与示例。注意：以下大部分接口要求当前登录用户具备 `admin` 角色。

## 前置说明
- 认证：`Authorization: Bearer <token>`，多租户建议携带 `X-Tenant-ID`。
- 管理员角色：
  - 初次接入时，系统不会自动创建管理员。可通过两种方式获得 admin 身份：
    1) 直接在数据库中将某个用户的 `role` 字段改为 `admin`；
    2) 已有管理员后，通过下文“用户角色变更”接口赋予其他用户管理员角色。

## Tenants（租户）
前缀：`{API_PREFIX}/tenants`

1) 创建租户（管理员）
```
POST {API_PREFIX}/tenants/
Headers: Authorization: Bearer <admin-token>
Body: {"code": "acme", "name": "ACME Inc"}
```
响应：`{ "id": 1, "code": "acme", "name": "ACME Inc", "status": 1 }`

2) 分页查询租户（管理员）
```
GET {API_PREFIX}/tenants/?q=&page=1&size=10
Headers: Authorization: Bearer <admin-token>
```
响应：`{ "items": [ ... ], "total": 1 }`

3) 查询租户详情（管理员）
```
GET {API_PREFIX}/tenants/{tenant_id}
Headers: Authorization: Bearer <admin-token>
```

4) 更新租户（管理员）
```
PUT {API_PREFIX}/tenants/{tenant_id}
Headers: Authorization: Bearer <admin-token>
Body: {"name": "New Name", "status": 1}
```

## Admin（租户管理员）
前缀：`{API_PREFIX}/admin`

1) 列出当前租户的用户（管理员）
```
GET {API_PREFIX}/admin/users
Headers: Authorization: Bearer <admin-token>, X-Tenant-ID: <tid>
```

2) 变更用户角色（管理员）
```
POST {API_PREFIX}/admin/users/{user_id}/role
Headers: Authorization: Bearer <admin-token>, X-Tenant-ID: <tid>
Body: {"role": "admin"}  # 取值: admin|agent|user
```
响应：`{ "id": 2, "username": "bob", "role": "admin", "status": 1 }`

3) 启用/禁用用户（管理员）
```
POST {API_PREFIX}/admin/users/{user_id}/status
Headers: Authorization: Bearer <admin-token>, X-Tenant-ID: <tid>
Body: {"status": 1}  # 1: 启用, 0: 禁用
```

## 快速演示流程（示例）
1) 普通用户登录（或注册并登录）获取 token：
```
TOKEN=$(curl -s -X POST -H 'Content-Type: application/json' \
  -d '{"username":"alice","password":"pass"}' \
  "$BASE{API_PREFIX}/auth/login" | jq -r .access_token)
```

2) 使用管理员（初始通过 DB 赋权或已有 admin）将 alice 升级为 admin：
```
# 先用管理员 token 列出用户，找到 alice 的 user_id
curl -H "Authorization: Bearer $ADMIN_TOKEN" -H "X-Tenant-ID: $TID" \
  "$BASE{API_PREFIX}/admin/users"
# 设置角色为 admin
curl -X POST -H "Authorization: Bearer $ADMIN_TOKEN" -H "X-Tenant-ID: $TID" \
  -H 'Content-Type: application/json' \
  -d '{"role":"admin"}' \
  "$BASE{API_PREFIX}/admin/users/$ALICE_ID/role"
```

3) 新建租户并在其下操作：
```
# 创建
curl -X POST -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"code":"acme","name":"ACME"}' \
  "$BASE{API_PREFIX}/tenants/"
# 列表
curl -H "Authorization: Bearer $ADMIN_TOKEN" \
  "$BASE{API_PREFIX}/tenants/?page=1&size=10"
```

## 错误与提示
- 401 未认证：缺少或无效的 Bearer token。
- 403 无权限：调用管理员端点，但当前 token 非 admin 角色。
- 404 不存在：目标租户/用户不存在。

## 最佳实践
- 租户隔离：调用管理员接口时建议明确传 `X-Tenant-ID`，以确保作用在期望的租户上。
- 最小权限：仅将 admin 角色授予需要的人员；日常运营可使用 agent 与 user 角色。

