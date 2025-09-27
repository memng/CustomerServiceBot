# 限流与缓存实现（Redis 优先 + 内存降级）

本文档说明后端的限流与缓存实现方式、配置项及使用建议。

## 功能概览
- 限流：固定时间窗计数（Fixed Window Counter），优先使用 Redis 计数，Redis 不可用时降级为进程内内存。
- 缓存：提供统一 `CacheManager`（Redis 优先，内存降级）以便后续扩展业务侧缓存。

## 代码位置
- 限流中间件：`backend/app/middleware/rate_limit.py`
- 缓存与 Redis 入口：`backend/app/core/cache.py`

## 配置项
- `RATE_LIMIT_REQUESTS`（每个窗口允许的请求数；为 0 表示禁用限流）
- `RATE_LIMIT_WINDOW`（窗口时长，秒）
- `REDIS_URL`（启用 Redis 功能的连接串，如 `redis://localhost:6379/0`）

示例（见 `backend/.env.example`）：
```
RATE_LIMIT_REQUESTS=60
RATE_LIMIT_WINDOW=60
REDIS_URL=redis://localhost:6379/0
```

## 工作机制
- 中间件初始化读取 `RATE_LIMIT_*` 和 `REDIS_URL`。
- 每次请求生成 key：`rl:{client_ip}:{path}`（可按需扩展维度，例如加入租户或用户）。
- 有 Redis：使用 `INCR` + 首次 `EXPIRE` 实现固定窗口计数。
- 无 Redis 或 Redis 故障：切回内存桶实现。
- 返回响应头（如启用限流）：
  - `X-RateLimit-Limit`
  - `X-RateLimit-Remaining`
  - `X-RateLimit-Window`
- 触发超限：返回 `429 Too Many Requests`。

## CacheManager（可用于业务缓存）
- `backend/app/core/cache.py` 暴露：
  - `get_redis()`：直接获取 Redis 客户端（可能为 None）。
  - `get_cache()`：获取 `CacheManager`（封装 get/set/delete/exists，自动降级）。
- 接口（异步）：
  - `await cache.get(key) -> Optional[str]`
  - `await cache.set(key, value, expire=None) -> bool`
  - `await cache.delete(key) -> int`
  - `await cache.exists(key) -> bool`

## 扩展与最佳实践
- 维度扩展：如需“按用户/租户/方法”限流，可修改 key 组合：`rl:{tenant}:{uid}:{method}:{path}`。
- 策略替换：可将固定窗口替换为滑动窗口、Token Bucket 等（需用 Lua 脚本保证原子性）。
- 多实例部署：建议启用 Redis，避免进程内计数在多副本下不一致。

## 快速验证
- 开启限流（示例）：将 `RATE_LIMIT_REQUESTS=2`, `RATE_LIMIT_WINDOW=10`。
- 连续访问同一路径 3 次：第 3 次应返回 429。
```
for i in 1 2 3; do curl -i http://localhost:8000/health; done
```

## 变更记录
- 新增：`RateLimitMiddleware` 支持 Redis + 内存回退。
- 新增：`CacheManager` 统一缓存入口。

