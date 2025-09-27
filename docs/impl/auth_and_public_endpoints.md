# 鉴权与公开端点配置（AuthMiddleware + OpenAPI）

本实现为后端提供统一的 Bearer 鉴权与“公开端点（无需鉴权）”配置能力，并将配置自动反映到 OpenAPI 文档中。

## 功能概览
- 全局 Bearer 安全定义：OpenAPI 中声明 `BearerAuth`，并默认对所有接口要求 Bearer。
- 公开端点豁免：对被标记为“公开”的路径/前缀，在 OpenAPI 中移除安全要求，调用无需携带 Bearer。
- 中间件层校验（可选）：启用 `AUTH_MIDDLEWARE_ENABLED` 时，对非公开端点在中间件层强制校验 JWT；未启用时，中间件仅解析 Token 并注入上下文，依赖层仍按原逻辑生效。

## 关键位置
- 中间件：`backend/app/middleware/auth.py`
- OpenAPI 定制：`backend/app/main.py`
- 配置：`backend/app/core/config.py`
- 示例环境：`backend/.env.example`

## 默认公开端点（内置）
- 完整路径：`/health`、`/openapi.json`、`/docs`、`/redoc`、`/ws/chat`、`/ws/notifications`
- 前缀：`{API_PREFIX}/auth/login`、`{API_PREFIX}/auth/register`
- 静态资源：`/files/**`

## 环境变量与配置项
在 `.env`（或环境变量）中可配置以下键：

- `AUTH_MIDDLEWARE_ENABLED`（默认 `false`）
  - 为 `true` 时，对非公开端点在中间件层强制 Bearer 校验；否则仅解析不强制。
- `AUTH_PUBLIC_PATHS`（逗号分隔，默认空）
  - 追加公开“完整路径”，例：`/health,/files`。
- `AUTH_PUBLIC_PREFIXES`（逗号分隔，默认空）
  - 追加公开“前缀”，例：`/api/v1/public,/api/v1/auth/verify`。

其他相关：
- `API_PREFIX`（默认 `/api/v1`），影响默认公开前缀。

## 工作机制
- AuthMiddleware：
  - 从 `Authorization: Bearer <token>` 解析 JWT，写入 `request.state.current_user`；如缺少 `X-Tenant-ID`，从 token 的 `tid` 回填 `request.state.tenant_id`。
  - 判断是否公开端点：先检查内置公开集，再合并 `AUTH_PUBLIC_PATHS` 与 `AUTH_PUBLIC_PREFIXES`。
  - 当 `AUTH_MIDDLEWARE_ENABLED=true` 且命中非公开端点时：无效/缺失 Token 将返回 `401`。
- OpenAPI：
  - 默认添加 `BearerAuth` 并全局要求。
  - 对公开路径/前缀的每个操作移除 `security` 要求，使其无需 Bearer。

## 使用示例
1) 开启中间件强制鉴权，并追加公开前缀：
```
AUTH_MIDDLEWARE_ENABLED=true
AUTH_PUBLIC_PREFIXES=/api/v1/public
```

2) 追加公开完整路径：
```
AUTH_PUBLIC_PATHS=/health,/files
```

3) 验证 OpenAPI：访问 `/openapi.json` 或调试 UI，
- 公开端点不再显示 Bearer 要求；
- 其他端点显示 Bearer 安全方案。

4) 运行验证（示例）：
- 公开：`curl -i http://localhost:8000/health`
- 受限：`curl -i http://localhost:8000/api/v1/chat/conversations` 应返回 401（在启用中间件时）

## 与依赖注入的关系
- 原有依赖（如 `get_current_user`）仍可独立工作。即使不启用中间件强制鉴权，依赖装饰的端点也会在进入路由时校验 Token。
- 推荐在生产环境开启 `AUTH_MIDDLEWARE_ENABLED=true`，并仅为必要资源添加公开名单，确保安全一致性。

## 常见问题
- “已配置公开但仍需鉴权”：检查是完整路径还是前缀；路径需与请求 URL 精确匹配（前缀匹配使用 `AUTH_PUBLIC_PREFIXES`）。
- “登录接口仍显示需要 Bearer”：确认 `API_PREFIX` 与 `AUTH_PUBLIC_PREFIXES` 是否一致（默认已包含 `{API_PREFIX}/auth/login` 与 `/auth/register`）。
- “静态文件无法访问”：确认 `UPLOAD_DIR` 目录存在（应用启动时会创建）且请求路径以 `/files/` 开头。

## 变更记录
- 新增：`auth_middleware_enabled`、`auth_public_paths`、`auth_public_prefixes` 配置项。
- 新增：AuthMiddleware；OpenAPI 自定义安全定义与公开端点豁免。

