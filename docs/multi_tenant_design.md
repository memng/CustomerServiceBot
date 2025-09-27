# 多租户系统架构设计文档

## 1. 多租户架构概述

### 1.1 架构目标
- **数据隔离**: 确保租户间数据完全隔离，保障数据安全
- **资源共享**: 最大化资源利用率，降低运营成本
- **弹性扩展**: 支持租户数量和规模的动态扩展
- **个性化定制**: 支持租户级别的功能定制和配置
- **统一管理**: 提供统一的运营管理平台

### 1.2 多租户模式选择
采用**共享数据库，独立Schema**模式：
- 所有租户共享同一个数据库实例
- 每个租户拥有独立的数据表前缀或Schema
- 在应用层实现数据隔离
- 平衡了成本和隔离性

### 1.3 整体架构图
```
┌─────────────────────────────────────────────────────────────┐
│                    SaaS 多租户平台                          │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │   租户A     │  │   租户B     │  │   租户C     │         │
│  │  客服系统   │  │  客服系统   │  │  客服系统   │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
├─────────────────────────────────────────────────────────────┤
│                    API网关层                                │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  租户识别   │  │  路由分发   │  │  限流控制   │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
├─────────────────────────────────────────────────────────────┤
│                   应用服务层                                │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  用户服务   │  │  对话服务   │  │  知识库服务 │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  AI服务     │  │  工单服务   │  │  配置服务   │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
├─────────────────────────────────────────────────────────────┤
│                   数据访问层                                │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  租户路由   │  │  数据隔离   │  │  缓存管理   │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
├─────────────────────────────────────────────────────────────┤
│                   数据存储层                                │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │   MySQL     │  │    Redis    │  │   向量DB    │         │
│  │  (分表存储) │  │  (租户缓存) │  │ (知识隔离)  │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
└─────────────────────────────────────────────────────────────┘
```

## 2. 租户管理系统

### 2.1 租户模型设计
```python
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class Tenant(Base):
    """租户模型"""
    __tablename__ = 'tenants'
    
    id = Column(Integer, primary_key=True)
    tenant_code = Column(String(50), unique=True, nullable=False, comment='租户代码')
    tenant_name = Column(String(100), nullable=False, comment='租户名称')
    domain = Column(String(100), unique=True, comment='自定义域名')
    subdomain = Column(String(50), unique=True, comment='子域名')
    
    # 联系信息
    contact_name = Column(String(50), comment='联系人姓名')
    contact_email = Column(String(100), comment='联系人邮箱')
    contact_phone = Column(String(20), comment='联系人电话')
    
    # 状态管理
    status = Column(Integer, default=1, comment='状态：1-正常，2-暂停，3-禁用')
    plan_type = Column(String(20), default='basic', comment='套餐类型')
    
    # 配置信息
    config = Column(JSON, comment='租户配置')
    features = Column(JSON, comment='功能权限')
    limits = Column(JSON, comment='使用限制')
    
    # 时间字段
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    expired_at = Column(DateTime, comment='到期时间')
    
class TenantUser(Base):
    """租户用户关联模型"""
    __tablename__ = 'tenant_users'
    
    id = Column(Integer, primary_key=True)
    tenant_id = Column(Integer, nullable=False, comment='租户ID')
    user_id = Column(Integer, nullable=False, comment='用户ID')
    role = Column(String(20), default='member', comment='角色：admin,member,viewer')
    permissions = Column(JSON, comment='权限列表')
    
    status = Column(Integer, default=1, comment='状态：1-正常，2-禁用')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
class TenantConfig(Base):
    """租户配置模型"""
    __tablename__ = 'tenant_configs'
    
    id = Column(Integer, primary_key=True)
    tenant_id = Column(Integer, nullable=False, comment='租户ID')
    config_key = Column(String(100), nullable=False, comment='配置键')
    config_value = Column(Text, comment='配置值')
    config_type = Column(String(20), default='string', comment='配置类型')
    description = Column(String(200), comment='配置描述')
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
```

### 2.2 租户服务实现
```python
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException
import secrets
import string

class TenantService:
    """租户服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def create_tenant(self, tenant_data: Dict) -> Dict:
        """创建租户"""
        # 生成租户代码
        tenant_code = self._generate_tenant_code()
        
        # 创建租户记录
        tenant = Tenant(
            tenant_code=tenant_code,
            tenant_name=tenant_data['name'],
            subdomain=tenant_data.get('subdomain', tenant_code),
            contact_name=tenant_data.get('contact_name'),
            contact_email=tenant_data.get('contact_email'),
            contact_phone=tenant_data.get('contact_phone'),
            plan_type=tenant_data.get('plan_type', 'basic'),
            config=self._get_default_config(),
            features=self._get_default_features(),
            limits=self._get_default_limits()
        )
        
        self.db.add(tenant)
        self.db.commit()
        self.db.refresh(tenant)
        
        # 初始化租户数据
        await self._initialize_tenant_data(tenant.id)
        
        return {
            'id': tenant.id,
            'tenant_code': tenant.tenant_code,
            'tenant_name': tenant.tenant_name,
            'subdomain': tenant.subdomain,
            'status': tenant.status
        }
    
    async def get_tenant_by_code(self, tenant_code: str) -> Optional[Dict]:
        """根据租户代码获取租户信息"""
        tenant = self.db.query(Tenant).filter(
            Tenant.tenant_code == tenant_code,
            Tenant.status == 1
        ).first()
        
        if not tenant:
            return None
        
        return {
            'id': tenant.id,
            'tenant_code': tenant.tenant_code,
            'tenant_name': tenant.tenant_name,
            'domain': tenant.domain,
            'subdomain': tenant.subdomain,
            'config': tenant.config,
            'features': tenant.features,
            'limits': tenant.limits
        }
    
    async def get_tenant_by_domain(self, domain: str) -> Optional[Dict]:
        """根据域名获取租户信息"""
        tenant = self.db.query(Tenant).filter(
            (Tenant.domain == domain) | (Tenant.subdomain == domain),
            Tenant.status == 1
        ).first()
        
        if not tenant:
            return None
        
        return await self.get_tenant_by_code(tenant.tenant_code)
    
    async def update_tenant_config(self, tenant_id: int, config_key: str, 
                                 config_value: str) -> bool:
        """更新租户配置"""
        config = self.db.query(TenantConfig).filter(
            TenantConfig.tenant_id == tenant_id,
            TenantConfig.config_key == config_key
        ).first()
        
        if config:
            config.config_value = config_value
            config.updated_at = datetime.utcnow()
        else:
            config = TenantConfig(
                tenant_id=tenant_id,
                config_key=config_key,
                config_value=config_value
            )
            self.db.add(config)
        
        self.db.commit()
        return True
    
    async def add_user_to_tenant(self, tenant_id: int, user_id: int, 
                               role: str = 'member') -> bool:
        """添加用户到租户"""
        # 检查是否已存在
        existing = self.db.query(TenantUser).filter(
            TenantUser.tenant_id == tenant_id,
            TenantUser.user_id == user_id
        ).first()
        
        if existing:
            existing.role = role
            existing.status = 1
            existing.updated_at = datetime.utcnow()
        else:
            tenant_user = TenantUser(
                tenant_id=tenant_id,
                user_id=user_id,
                role=role,
                permissions=self._get_role_permissions(role)
            )
            self.db.add(tenant_user)
        
        self.db.commit()
        return True
    
    def _generate_tenant_code(self) -> str:
        """生成租户代码"""
        while True:
            code = ''.join(secrets.choice(string.ascii_lowercase + string.digits) 
                          for _ in range(8))
            if not self.db.query(Tenant).filter(Tenant.tenant_code == code).first():
                return code
    
    def _get_default_config(self) -> Dict:
        """获取默认配置"""
        return {
            'theme': 'default',
            'language': 'zh-CN',
            'timezone': 'Asia/Shanghai',
            'ai_model': 'gpt-3.5-turbo',
            'max_sessions': 1000,
            'session_timeout': 3600
        }
    
    def _get_default_features(self) -> Dict:
        """获取默认功能权限"""
        return {
            'ai_chat': True,
            'knowledge_base': True,
            'human_transfer': True,
            'analytics': True,
            'api_access': False,
            'custom_domain': False,
            'white_label': False
        }
    
    def _get_default_limits(self) -> Dict:
        """获取默认使用限制"""
        return {
            'max_users': 10,
            'max_sessions_per_month': 10000,
            'max_messages_per_session': 100,
            'max_knowledge_docs': 1000,
            'storage_limit_mb': 1024
        }
    
    def _get_role_permissions(self, role: str) -> List[str]:
        """获取角色权限"""
        permissions_map = {
            'admin': [
                'tenant.manage', 'user.manage', 'config.manage',
                'chat.view', 'chat.manage', 'knowledge.manage',
                'analytics.view', 'export.data'
            ],
            'member': [
                'chat.view', 'chat.manage', 'knowledge.view',
                'analytics.view'
            ],
            'viewer': [
                'chat.view', 'analytics.view'
            ]
        }
        return permissions_map.get(role, [])
    
    async def _initialize_tenant_data(self, tenant_id: int):
        """初始化租户数据"""
        # 创建默认知识库
        # 创建默认配置
        # 初始化AI Agent配置
        pass
```

## 3. 数据隔离策略

### 3.1 数据库层隔离
```python
from sqlalchemy import event
from sqlalchemy.orm import Session
from contextlib import contextmanager

class TenantDataManager:
    """租户数据管理器"""
    
    def __init__(self):
        self.current_tenant_id = None
    
    def set_tenant_context(self, tenant_id: int):
        """设置租户上下文"""
        self.current_tenant_id = tenant_id
    
    def get_tenant_context(self) -> Optional[int]:
        """获取当前租户上下文"""
        return self.current_tenant_id
    
    @contextmanager
    def tenant_context(self, tenant_id: int):
        """租户上下文管理器"""
        old_tenant_id = self.current_tenant_id
        self.current_tenant_id = tenant_id
        try:
            yield
        finally:
            self.current_tenant_id = old_tenant_id

# 全局租户数据管理器
tenant_manager = TenantDataManager()

class TenantMixin:
    """租户混入类"""
    tenant_id = Column(Integer, nullable=False, comment='租户ID')
    
    @classmethod
    def __declare_last__(cls):
        """添加租户过滤器"""
        @event.listens_for(Session, 'before_bulk_insert')
        def receive_before_bulk_insert(insert_context):
            if hasattr(insert_context.mapper.class_, 'tenant_id'):
                tenant_id = tenant_manager.get_tenant_context()
                if tenant_id:
                    insert_context.values['tenant_id'] = tenant_id
        
        @event.listens_for(Session, 'before_bulk_update')
        def receive_before_bulk_update(update_context):
            if hasattr(update_context.mapper.class_, 'tenant_id'):
                tenant_id = tenant_manager.get_tenant_context()
                if tenant_id:
                    update_context.whereclause = update_context.whereclause & \
                        (update_context.mapper.class_.tenant_id == tenant_id)

# 应用租户混入到模型
class User(Base, TenantMixin):
    """用户模型（支持多租户）"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), nullable=False)
    email = Column(String(100), nullable=False)
    # ... 其他字段

class Conversation(Base, TenantMixin):
    """对话模型（支持多租户）"""
    __tablename__ = 'conversations'
    
    id = Column(Integer, primary_key=True)
    session_id = Column(String(100), nullable=False)
    user_id = Column(Integer, nullable=False)
    # ... 其他字段
```

### 3.2 应用层隔离
```python
from fastapi import Depends, HTTPException, Request
from typing import Optional

class TenantContext:
    """租户上下文"""
    
    def __init__(self, tenant_id: int, tenant_code: str, tenant_config: Dict):
        self.tenant_id = tenant_id
        self.tenant_code = tenant_code
        self.tenant_config = tenant_config

async def get_tenant_context(request: Request) -> TenantContext:
    """获取租户上下文依赖"""
    # 从请求头获取租户信息
    tenant_code = request.headers.get('X-Tenant-Code')
    
    # 从域名获取租户信息
    if not tenant_code:
        host = request.headers.get('host', '')
        domain = host.split(':')[0]  # 去除端口号
        
        # 检查是否为子域名
        if '.' in domain:
            subdomain = domain.split('.')[0]
            tenant_code = subdomain
    
    if not tenant_code:
        raise HTTPException(status_code=400, detail="租户信息缺失")
    
    # 获取租户信息
    tenant_service = TenantService(db=get_db())
    tenant_info = await tenant_service.get_tenant_by_code(tenant_code)
    
    if not tenant_info:
        raise HTTPException(status_code=404, detail="租户不存在")
    
    # 设置租户上下文
    tenant_manager.set_tenant_context(tenant_info['id'])
    
    return TenantContext(
        tenant_id=tenant_info['id'],
        tenant_code=tenant_info['tenant_code'],
        tenant_config=tenant_info['config']
    )

# 在API路由中使用
@app.post("/api/chat/send")
async def send_message(
    message_data: MessageRequest,
    tenant_context: TenantContext = Depends(get_tenant_context),
    current_user: User = Depends(get_current_user)
):
    """发送消息（支持多租户）"""
    # 在租户上下文中处理消息
    with tenant_manager.tenant_context(tenant_context.tenant_id):
        # 处理消息逻辑
        result = await chat_service.send_message(
            tenant_id=tenant_context.tenant_id,
            user_id=current_user.id,
            message=message_data.content
        )
        return result
```

### 3.3 缓存层隔离
```python
class TenantCache:
    """租户缓存管理"""
    
    def __init__(self, redis_client):
        self.redis = redis_client
    
    def _get_tenant_key(self, tenant_id: int, key: str) -> str:
        """生成租户专用缓存键"""
        return f"tenant:{tenant_id}:{key}"
    
    async def set(self, tenant_id: int, key: str, value: str, 
                 expire: int = 3600) -> bool:
        """设置租户缓存"""
        tenant_key = self._get_tenant_key(tenant_id, key)
        return await self.redis.setex(tenant_key, expire, value)
    
    async def get(self, tenant_id: int, key: str) -> Optional[str]:
        """获取租户缓存"""
        tenant_key = self._get_tenant_key(tenant_id, key)
        return await self.redis.get(tenant_key)
    
    async def delete(self, tenant_id: int, key: str) -> bool:
        """删除租户缓存"""
        tenant_key = self._get_tenant_key(tenant_id, key)
        return await self.redis.delete(tenant_key) > 0
    
    async def clear_tenant_cache(self, tenant_id: int) -> int:
        """清空租户所有缓存"""
        pattern = f"tenant:{tenant_id}:*"
        keys = await self.redis.keys(pattern)
        if keys:
            return await self.redis.delete(*keys)
        return 0
    
    async def get_tenant_cache_stats(self, tenant_id: int) -> Dict:
        """获取租户缓存统计"""
        pattern = f"tenant:{tenant_id}:*"
        keys = await self.redis.keys(pattern)
        
        total_keys = len(keys)
        total_memory = 0
        
        for key in keys:
            memory = await self.redis.memory_usage(key)
            if memory:
                total_memory += memory
        
        return {
            'total_keys': total_keys,
            'total_memory_bytes': total_memory,
            'total_memory_mb': round(total_memory / 1024 / 1024, 2)
        }
```

## 4. 权限管理系统

### 4.1 RBAC权限模型
```python
class Role(Base):
    """角色模型"""
    __tablename__ = 'roles'
    
    id = Column(Integer, primary_key=True)
    tenant_id = Column(Integer, nullable=False, comment='租户ID')
    role_name = Column(String(50), nullable=False, comment='角色名称')
    role_code = Column(String(50), nullable=False, comment='角色代码')
    description = Column(String(200), comment='角色描述')
    
    is_system = Column(Boolean, default=False, comment='是否系统角色')
    status = Column(Integer, default=1, comment='状态')
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Permission(Base):
    """权限模型"""
    __tablename__ = 'permissions'
    
    id = Column(Integer, primary_key=True)
    permission_code = Column(String(100), unique=True, nullable=False, comment='权限代码')
    permission_name = Column(String(100), nullable=False, comment='权限名称')
    resource = Column(String(50), nullable=False, comment='资源')
    action = Column(String(50), nullable=False, comment='操作')
    description = Column(String(200), comment='权限描述')
    
    created_at = Column(DateTime, default=datetime.utcnow)

class RolePermission(Base):
    """角色权限关联模型"""
    __tablename__ = 'role_permissions'
    
    id = Column(Integer, primary_key=True)
    role_id = Column(Integer, nullable=False, comment='角色ID')
    permission_id = Column(Integer, nullable=False, comment='权限ID')
    
    created_at = Column(DateTime, default=datetime.utcnow)

class UserRole(Base):
    """用户角色关联模型"""
    __tablename__ = 'user_roles'
    
    id = Column(Integer, primary_key=True)
    tenant_id = Column(Integer, nullable=False, comment='租户ID')
    user_id = Column(Integer, nullable=False, comment='用户ID')
    role_id = Column(Integer, nullable=False, comment='角色ID')
    
    created_at = Column(DateTime, default=datetime.utcnow)
    expired_at = Column(DateTime, comment='过期时间')
```

### 4.2 权限验证服务
```python
class PermissionService:
    """权限服务"""
    
    def __init__(self, db: Session, cache: TenantCache):
        self.db = db
        self.cache = cache
    
    async def check_permission(self, tenant_id: int, user_id: int, 
                             permission_code: str) -> bool:
        """检查用户权限"""
        # 先从缓存获取
        cache_key = f"user_permissions:{user_id}"
        cached_permissions = await self.cache.get(tenant_id, cache_key)
        
        if cached_permissions:
            permissions = json.loads(cached_permissions)
            return permission_code in permissions
        
        # 从数据库查询
        permissions = await self._get_user_permissions(tenant_id, user_id)
        
        # 缓存权限列表
        await self.cache.set(
            tenant_id, cache_key, 
            json.dumps(permissions), 
            expire=1800  # 30分钟
        )
        
        return permission_code in permissions
    
    async def _get_user_permissions(self, tenant_id: int, user_id: int) -> List[str]:
        """获取用户权限列表"""
        query = """
        SELECT DISTINCT p.permission_code
        FROM permissions p
        JOIN role_permissions rp ON p.id = rp.permission_id
        JOIN user_roles ur ON rp.role_id = ur.role_id
        WHERE ur.tenant_id = :tenant_id 
          AND ur.user_id = :user_id
          AND (ur.expired_at IS NULL OR ur.expired_at > NOW())
        """
        
        result = self.db.execute(query, {
            'tenant_id': tenant_id,
            'user_id': user_id
        })
        
        return [row[0] for row in result.fetchall()]
    
    async def assign_role_to_user(self, tenant_id: int, user_id: int, 
                                role_id: int, expired_at: Optional[datetime] = None) -> bool:
        """为用户分配角色"""
        # 检查角色是否存在
        role = self.db.query(Role).filter(
            Role.id == role_id,
            Role.tenant_id == tenant_id,
            Role.status == 1
        ).first()
        
        if not role:
            raise HTTPException(status_code=404, detail="角色不存在")
        
        # 检查是否已分配
        existing = self.db.query(UserRole).filter(
            UserRole.tenant_id == tenant_id,
            UserRole.user_id == user_id,
            UserRole.role_id == role_id
        ).first()
        
        if existing:
            existing.expired_at = expired_at
        else:
            user_role = UserRole(
                tenant_id=tenant_id,
                user_id=user_id,
                role_id=role_id,
                expired_at=expired_at
            )
            self.db.add(user_role)
        
        self.db.commit()
        
        # 清除用户权限缓存
        await self._clear_user_permission_cache(tenant_id, user_id)
        
        return True
    
    async def _clear_user_permission_cache(self, tenant_id: int, user_id: int):
        """清除用户权限缓存"""
        cache_key = f"user_permissions:{user_id}"
        await self.cache.delete(tenant_id, cache_key)

# 权限装饰器
def require_permission(permission_code: str):
    """权限验证装饰器"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            # 从依赖注入获取租户上下文和用户信息
            tenant_context = kwargs.get('tenant_context')
            current_user = kwargs.get('current_user')
            
            if not tenant_context or not current_user:
                raise HTTPException(status_code=401, detail="认证信息缺失")
            
            # 检查权限
            permission_service = PermissionService(get_db(), get_cache())
            has_permission = await permission_service.check_permission(
                tenant_context.tenant_id,
                current_user.id,
                permission_code
            )
            
            if not has_permission:
                raise HTTPException(status_code=403, detail="权限不足")
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator

# 使用示例
@app.post("/api/admin/users")
@require_permission("user.create")
async def create_user(
    user_data: UserCreateRequest,
    tenant_context: TenantContext = Depends(get_tenant_context),
    current_user: User = Depends(get_current_user)
):
    """创建用户（需要权限）"""
    # 创建用户逻辑
    pass
```

## 5. 资源限制与计费

### 5.1 资源使用监控
```python
class ResourceMonitor:
    """资源使用监控"""
    
    def __init__(self, db: Session, cache: TenantCache):
        self.db = db
        self.cache = cache
    
    async def track_usage(self, tenant_id: int, resource_type: str, 
                         amount: int = 1, metadata: Dict = None):
        """跟踪资源使用"""
        today = datetime.utcnow().date()
        cache_key = f"usage:{resource_type}:{today}"
        
        # 更新缓存中的使用量
        current_usage = await self.cache.get(tenant_id, cache_key)
        if current_usage:
            new_usage = int(current_usage) + amount
        else:
            new_usage = amount
        
        await self.cache.set(tenant_id, cache_key, str(new_usage), expire=86400)
        
        # 异步更新数据库
        await self._update_usage_db(tenant_id, resource_type, today, amount, metadata)
    
    async def check_limit(self, tenant_id: int, resource_type: str) -> Dict:
        """检查资源限制"""
        # 获取租户限制
        tenant_service = TenantService(self.db)
        tenant_info = await tenant_service.get_tenant_by_id(tenant_id)
        limits = tenant_info.get('limits', {})
        
        limit_key = f"max_{resource_type}"
        limit_value = limits.get(limit_key, 0)
        
        if limit_value <= 0:  # 无限制
            return {'allowed': True, 'usage': 0, 'limit': -1}
        
        # 获取当前使用量
        today = datetime.utcnow().date()
        cache_key = f"usage:{resource_type}:{today}"
        current_usage = await self.cache.get(tenant_id, cache_key)
        usage = int(current_usage) if current_usage else 0
        
        return {
            'allowed': usage < limit_value,
            'usage': usage,
            'limit': limit_value,
            'remaining': max(0, limit_value - usage)
        }
    
    async def get_usage_stats(self, tenant_id: int, 
                            start_date: date, end_date: date) -> Dict:
        """获取使用统计"""
        query = """
        SELECT resource_type, DATE(created_at) as usage_date, 
               SUM(amount) as total_amount
        FROM resource_usage
        WHERE tenant_id = :tenant_id
          AND DATE(created_at) BETWEEN :start_date AND :end_date
        GROUP BY resource_type, DATE(created_at)
        ORDER BY usage_date, resource_type
        """
        
        result = self.db.execute(query, {
            'tenant_id': tenant_id,
            'start_date': start_date,
            'end_date': end_date
        })
        
        stats = {}
        for row in result.fetchall():
            resource_type = row[0]
            usage_date = row[1]
            amount = row[2]
            
            if resource_type not in stats:
                stats[resource_type] = []
            
            stats[resource_type].append({
                'date': usage_date.isoformat(),
                'amount': amount
            })
        
        return stats

class ResourceUsage(Base):
    """资源使用记录模型"""
    __tablename__ = 'resource_usage'
    
    id = Column(Integer, primary_key=True)
    tenant_id = Column(Integer, nullable=False, comment='租户ID')
    resource_type = Column(String(50), nullable=False, comment='资源类型')
    amount = Column(Integer, default=1, comment='使用量')
    metadata = Column(JSON, comment='元数据')
    
    created_at = Column(DateTime, default=datetime.utcnow)
```

### 5.2 计费系统
```python
class BillingService:
    """计费服务"""
    
    def __init__(self, db: Session):
        self.db = db
        self.pricing_rules = {
            'basic': {
                'monthly_fee': 99,
                'message_price': 0.01,
                'storage_price_per_gb': 1.0,
                'ai_call_price': 0.02
            },
            'pro': {
                'monthly_fee': 299,
                'message_price': 0.008,
                'storage_price_per_gb': 0.8,
                'ai_call_price': 0.015
            },
            'enterprise': {
                'monthly_fee': 999,
                'message_price': 0.005,
                'storage_price_per_gb': 0.5,
                'ai_call_price': 0.01
            }
        }
    
    async def calculate_monthly_bill(self, tenant_id: int, 
                                   billing_month: date) -> Dict:
        """计算月度账单"""
        # 获取租户套餐
        tenant = self.db.query(Tenant).filter(Tenant.id == tenant_id).first()
        plan_type = tenant.plan_type
        pricing = self.pricing_rules.get(plan_type, self.pricing_rules['basic'])
        
        # 基础费用
        base_fee = pricing['monthly_fee']
        
        # 获取使用量
        start_date = billing_month.replace(day=1)
        if billing_month.month == 12:
            end_date = billing_month.replace(year=billing_month.year + 1, month=1, day=1)
        else:
            end_date = billing_month.replace(month=billing_month.month + 1, day=1)
        
        usage_stats = await self._get_monthly_usage(tenant_id, start_date, end_date)
        
        # 计算超量费用
        overage_fees = {
            'messages': max(0, usage_stats.get('messages', 0) - 10000) * pricing['message_price'],
            'storage': max(0, usage_stats.get('storage_gb', 0) - 10) * pricing['storage_price_per_gb'],
            'ai_calls': max(0, usage_stats.get('ai_calls', 0) - 5000) * pricing['ai_call_price']
        }
        
        total_overage = sum(overage_fees.values())
        total_amount = base_fee + total_overage
        
        return {
            'tenant_id': tenant_id,
            'billing_month': billing_month.isoformat(),
            'plan_type': plan_type,
            'base_fee': base_fee,
            'overage_fees': overage_fees,
            'total_overage': total_overage,
            'total_amount': total_amount,
            'usage_stats': usage_stats
        }
    
    async def _get_monthly_usage(self, tenant_id: int, 
                               start_date: date, end_date: date) -> Dict:
        """获取月度使用量"""
        query = """
        SELECT resource_type, SUM(amount) as total_amount
        FROM resource_usage
        WHERE tenant_id = :tenant_id
          AND created_at >= :start_date
          AND created_at < :end_date
        GROUP BY resource_type
        """
        
        result = self.db.execute(query, {
            'tenant_id': tenant_id,
            'start_date': start_date,
            'end_date': end_date
        })
        
        usage = {}
        for row in result.fetchall():
            resource_type = row[0]
            amount = row[1]
            usage[resource_type] = amount
        
        return usage
```

## 6. SaaS部署架构

### 6.1 部署架构图
```
┌─────────────────────────────────────────────────────────────┐
│                    负载均衡器 (Nginx)                       │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │   Web服务1  │  │   Web服务2  │  │   Web服务N  │         │
│  │ (FastAPI)   │  │ (FastAPI)   │  │ (FastAPI)   │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  AI服务集群 │  │  消息队列   │  │  定时任务   │         │
│  │ (LangChain) │  │  (Celery)   │  │ (Crontab)   │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │   MySQL     │  │    Redis    │  │   向量DB    │         │
│  │  主从集群   │  │   集群      │  │  (Chroma)   │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │   监控系统  │  │   日志系统  │  │   备份系统  │         │
│  │(Prometheus) │  │    (ELK)    │  │   (定时)    │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
└─────────────────────────────────────────────────────────────┘
```

### 6.2 环境配置
```python
# config/settings.py
from pydantic import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    """应用配置"""
    
    # 应用基础配置
    app_name: str = "ChatBot SaaS"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # 数据库配置
    database_url: str
    database_pool_size: int = 10
    database_max_overflow: int = 20
    
    # Redis配置
    redis_url: str
    redis_max_connections: int = 100
    
    # AI服务配置
    openai_api_key: str
    openai_base_url: Optional[str] = None
    
    # 多租户配置
    default_tenant_limits: dict = {
        "max_users": 10,
        "max_sessions_per_month": 10000,
        "max_messages_per_session": 100,
        "max_knowledge_docs": 1000,
        "storage_limit_mb": 1024
    }
    
    # 安全配置
    secret_key: str
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440
    
    # 文件存储配置
    upload_path: str = "./uploads"
    max_file_size_mb: int = 100
    
    # 邮件配置
    smtp_server: Optional[str] = None
    smtp_port: int = 587
    smtp_username: Optional[str] = None
    smtp_password: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
```

### 6.3 Docker部署配置
```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# 安装Python依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 创建非root用户
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```yaml
# docker-compose.yml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=mysql+pymysql://user:password@db:3306/chatbot
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - db
      - redis
    volumes:
      - ./uploads:/app/uploads
    restart: unless-stopped

  db:
    image: mysql:5.7
    environment:
      - MYSQL_ROOT_PASSWORD=rootpassword
      - MYSQL_DATABASE=chatbot
      - MYSQL_USER=user
      - MYSQL_PASSWORD=password
    volumes:
      - mysql_data:/var/lib/mysql
      - ./init.sql:/docker-entrypoint-initdb.d/init.sql
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - web
    restart: unless-stopped

volumes:
  mysql_data:
  redis_data:
```

这个多租户系统架构设计提供了完整的SaaS解决方案，包括租户管理、数据隔离、权限控制、资源监控、计费系统和部署架构。架构设计考虑了安全性、可扩展性和运营管理的需求，能够支持大规模的多租户客服系统部署。