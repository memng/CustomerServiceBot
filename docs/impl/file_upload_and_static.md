# 文件上传与静态资源映射

本文档说明消息上传接口与静态资源访问的实现方式与配置项。

## 功能概览
- 上传接口：`POST {API_PREFIX}/messages/upload`，接收 `UploadFile`，按租户隔离存储至 `UPLOAD_DIR/{tenant_id}/`。
- 静态映射：`/files/**` 映射到 `UPLOAD_DIR`，支持直接访问已上传文件（遵循租户子目录）。

## 代码位置
- 上传路由：`backend/app/api/messages.py`（`upload_file` 函数）
- 静态挂载：`backend/app/main.py`（`app.mount("/files", StaticFiles(...))`）

## 配置项
- `UPLOAD_DIR`（默认 `backend/data/uploads`）
- `MAX_FILE_SIZE`（默认 `10485760` 即 10MB）
- `ALLOWED_FILE_TYPES`（默认 `.pdf,.docx,.txt,.md`；可逗号分隔）

示例（见 `backend/.env.example`）：
```
UPLOAD_DIR=backend/data/uploads
MAX_FILE_SIZE=10485760
ALLOWED_FILE_TYPES=.pdf,.docx,.txt,.md
```

## 工作流程
1) 上传：
   - 校验扩展名是否在白名单（支持逗号分隔或列表配置）。
   - 校验文件大小不超过 `MAX_FILE_SIZE`。
   - 生成存储路径：`{UPLOAD_DIR}/{tenant_id}/{safe_filename}`，若重名则追加序号避免覆盖。
   - 返回 JSON，包含 `stored_as` 与可访问 `url`（形如 `/files/{tenant_id}/{stored_as}`）。
2) 访问：
   - 通过 `/files/**` 直接访问上传内容。

## 安全建议
- 访问控制：若需限制文件访问权限，可将 `/files` 替换为受控接口或签名 URL，而不是公共静态目录。
- 扩展名校验：生产环境建议仅开放需要的少量类型，降低风险。
- 文件扫描：可在保存后加入安全扫描或内容审查流程（队列异步处理）。

## 示例
```
# 上传
curl -F "file=@./README.md" \
  -H "Authorization: Bearer <token>" \
  -H "X-Tenant-ID: 1" \
  http://localhost:8000/api/v1/messages/upload

# 访问返回的 url（示例）
curl http://localhost:8000/files/1/README.md
```

## 变更记录
- 新增：上传接口与静态资源映射；文件类型、大小与目录均可通过环境变量配置。

