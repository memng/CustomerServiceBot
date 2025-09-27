# 后端API架构设计文档

## 1. 项目结构设计

### 1.1 目录结构
```
chatbot-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI应用入口
│   ├── config.py              # 配置管理
│   ├── dependencies.py        # 依赖注入
│   ├── exceptions.py          # 自定义异常
│   ├── middleware/            # 中间件
│   │   ├── __init__.py
│   │   ├── auth.py           # 认证中间件
│   │   ├── tenant.py         # 多租户中间件
│   │   ├── cors.py           # CORS中间件
│   │   ├── logging.py        # 日志中间件
│   │   └── rate_limit.py     # 限流中间件
│   ├── api/                   # API路由
│   │   ├── __init__.py
│   │   ├── v1/               # API版本1
│   │   │   ├── __init__.py
│   │   │   ├── auth.py       # 认证相关API
│   │   │   ├── users.py      # 用户管理API
│   │   │   ├── tenants.py    # 租户管理API
│   │   │   ├── conversations.py  # 对话API
│   │   │   ├── messages.py   # 消息API
│   │   │   ├── knowledge.py  # 知识库API
│   │   │   ├── agents.py     # 客服管理API
│   │   │   ├── tickets.py    # 工单API
│   │   │   ├── analytics.py  # 统计分析API
│   │   │   └── admin.py      # 管理员API
│   │   └── websocket/        # WebSocket路由
│   │       ├── __init__.py
│   │       ├── chat.py       # 聊天WebSocket
│   │       └── notifications.py  # 通知WebSocket
│   ├── core/                 # 核心业务逻辑
│   │   ├── __init__.py
│   │   ├── auth/             # 认证授权
│   │   │   ├── __init__.py
│   │   │   ├── jwt.py        # JWT处理
│   │   │   ├── permissions.py # 权限管理
│   │   │   └── security.py   # 安全工具
│   │   ├── ai/               # AI核心功能
│   │   │   ├── __init__.py
│   │   │   ├── agent.py      # AI Agent
│   │   │   ├── memory.py     # 记忆管理
│   │   │   ├── rag.py        # RAG功能
│   │   │   ├── intent.py     # 意图识别
│   │   │   └── transfer.py   # 人工转接判断
│   │   ├── tenant/           # 多租户
│   │   │   ├── __init__.py
│   │   │   ├── manager.py    # 租户管理
│   │   │   └── isolation.py  # 数据隔离
│   │   └── utils/            # 工具类
│   │       ├── __init__.py
│   │       ├── cache.py      # 缓存工具
│   │       ├── email.py      # 邮件工具
│   │       ├── file.py       # 文件处理
│   │       └── validators.py # 验证器
│   ├── models/               # 数据模型
│   │   ├── __init__.py
│   │   ├── base.py           # 基础模型
│   │   ├── tenant.py         # 租户模型
│   │   ├── user.py           # 用户模型
│   │   ├── conversation.py   # 对话模型
│   │   ├── message.py        # 消息模型
│   │   ├── knowledge.py      # 知识库模型
│   │   ├── agent.py          # 客服模型
│   │   └── ticket.py         # 工单模型
│   ├── schemas/              # Pydantic模式
│   │   ├── __init__.py
│   │   ├── base.py           # 基础模式
│   │   ├── auth.py           # 认证模式
│   │   ├── user.py           # 用户模式
│   │   ├── tenant.py         # 租户模式
│   │   ├── conversation.py   # 对话模式
│   │   ├── message.py        # 消息模式
│   │   ├── knowledge.py      # 知识库模式
│   │   ├── agent.py          # 客服模式
│   │   └── ticket.py         # 工单模式
│   ├── services/             # 业务服务层
│   │   ├── __init__.py
│   │   ├── auth_service.py   # 认证服务
│   │   ├── user_service.py   # 用户服务
│   │   ├── tenant_service.py # 租户服务
│   │   ├── conversation_service.py  # 对话服务
│   │   ├── message_service.py       # 消息服务
│   │   ├── knowledge_service.py     # 知识库服务
│   │   ├── agent_service.py         # 客服服务
│   │   ├── ticket_service.py        # 工单服务
│   │   └── analytics_service.py     # 统计服务
│   ├── database/             # 数据库相关
│   │   ├── __init__.py
│   │   ├── connection.py     # 数据库连接
│   │   ├── session.py        # 会话管理
│   │   └── migrations/       # 数据库迁移
│   └── tests/                # 测试
│       ├── __init__.py
│       ├── conftest.py       # 测试配置
│       ├── test_auth.py      # 认证测试
│       ├── test_api/         # API测试
│       ├── test_services/    # 服务测试
│       └── test_core/        # 核心功能测试
├── requirements.txt          # 依赖包
├── pyproject.toml           # 项目配置
├── .env.example             # 环境变量示例
├── docker-compose.yml       # Docker配置
├── Dockerfile               # Docker镜像
└── README.md                # 项目说明
```

## 2. FastAPI应用配置

### 2.1 主应用入口 (main.py)
```python
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from app.config import settings
from app.middleware import (
    AuthMiddleware,
    TenantMiddleware,
    LoggingMiddleware,
    RateLimitMiddleware
)
from app.api.v1 import api_router
from app.api.websocket import websocket_router
from app.exceptions import CustomException
from app.database.connection import init_db, close_db

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时初始化
    await init_db()
    yield
    # 关闭时清理
    await close_db()

app = FastAPI(
    title="ChatBot SaaS API",
    description="智能客服系统API",
    version="1.0.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    lifespan=lifespan
)

# 中间件配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(LoggingMiddleware)
app.add_middleware(TenantMiddleware)
app.add_middleware(AuthMiddleware)

# 异常处理
@app.exception_handler(CustomException)
async def custom_exception_handler(request: Request, exc: CustomException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail, "code": exc.error_code}
    )

# 路由注册
app.include_router(api_router, prefix="/api/v1")
app.include_router(websocket_router, prefix="/ws")

# 健康检查
@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

### 2.2 配置管理 (config.py)
```python
from pydantic_settings import BaseSettings
from typing import List, Optional
import os

class Settings(BaseSettings):
    # 基础配置
    DEBUG: bool = False
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # 数据库配置
    DATABASE_URL: str
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    
    # Redis配置
    REDIS_URL: str
    REDIS_PASSWORD: Optional[str] = None
    
    # AI配置
    OPENAI_API_KEY: str
    OPENAI_BASE_URL: Optional[str] = None
    DEFAULT_AI_MODEL: str = "gpt-3.5-turbo"
    
    # 向量数据库配置
    VECTOR_DB_TYPE: str = "chroma"  # chroma, pinecone
    CHROMA_HOST: str = "localhost"
    CHROMA_PORT: int = 8000
    PINECONE_API_KEY: Optional[str] = None
    PINECONE_ENVIRONMENT: Optional[str] = None
    
    # 文件存储配置
    UPLOAD_DIR: str = "uploads"
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_FILE_TYPES: List[str] = [".pdf", ".docx", ".txt", ".md"]
    
    # 邮件配置
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USERNAME: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    
    # CORS配置
    ALLOWED_ORIGINS: List[str] = ["*"]
    
    # 限流配置
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 60  # 秒
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FILE: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
```

## 3. 中间件设计

### 3.1 认证中间件 (middleware/auth.py)
```python
from fastapi import Request, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.auth.jwt import decode_access_token
from app.services.user_service import UserService

class AuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self.security = HTTPBearer(auto_error=False)
        self.public_paths = {
            "/docs", "/redoc", "/openapi.json", "/health",
            "/api/v1/auth/login", "/api/v1/auth/register",
            "/api/v1/auth/refresh", "/api/v1/tenants/register"
        }
    
    async def dispatch(self, request: Request, call_next):
        # 跳过公开路径
        if request.url.path in self.public_paths:
            return await call_next(request)
        
        # 获取Authorization头
        authorization = request.headers.get("Authorization")
        if not authorization:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing authorization header"
            )
        
        try:
            # 解析JWT token
            scheme, token = authorization.split(" ")
            if scheme.lower() != "bearer":
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid authentication scheme"
                )
            
            # 验证token
            payload = decode_access_token(token)
            user_id = payload.get("sub")
            tenant_id = payload.get("tenant_id")
            
            # 获取用户信息
            user_service = UserService()
            user = await user_service.get_user_by_id(user_id)
            if not user or user.status != 1:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid user"
                )
            
            # 设置请求上下文
            request.state.current_user = user
            request.state.tenant_id = tenant_id
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        return await call_next(request)
```

### 3.2 多租户中间件 (middleware/tenant.py)
```python
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from app.services.tenant_service import TenantService

class TenantMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # 跳过不需要租户验证的路径
        if not hasattr(request.state, 'tenant_id'):
            return await call_next(request)
        
        tenant_id = request.state.tenant_id
        if tenant_id:
            # 验证租户状态
            tenant_service = TenantService()
            tenant = await tenant_service.get_tenant_by_id(tenant_id)
            
            if not tenant or tenant.status != 1:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Tenant is disabled or not found"
                )
            
            # 检查租户是否过期
            if tenant.expired_at and tenant.expired_at < datetime.utcnow():
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Tenant subscription expired"
                )
            
            request.state.current_tenant = tenant
        
        return await call_next(request)
```

### 3.3 限流中间件 (middleware/rate_limit.py)
```python
import time
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.utils.cache import get_redis_client
from app.config import settings

class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # 获取客户端IP
        client_ip = request.client.host
        if "X-Forwarded-For" in request.headers:
            client_ip = request.headers["X-Forwarded-For"].split(",")[0]
        
        # 构建缓存键
        cache_key = f"rate_limit:{client_ip}"
        
        # 检查限流
        redis_client = get_redis_client()
        current_requests = await redis_client.get(cache_key)
        
        if current_requests is None:
            # 首次请求
            await redis_client.setex(
                cache_key, 
                settings.RATE_LIMIT_WINDOW, 
                1
            )
        else:
            current_requests = int(current_requests)
            if current_requests >= settings.RATE_LIMIT_REQUESTS:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Rate limit exceeded"
                )
            await redis_client.incr(cache_key)
        
        return await call_next(request)
```

## 4. API路由设计

### 4.1 认证API (api/v1/auth.py)
```python
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from app.schemas.auth import (
    LoginRequest, LoginResponse, RegisterRequest, 
    RefreshTokenRequest, ChangePasswordRequest
)
from app.services.auth_service import AuthService
from app.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["认证"])

@router.post("/login", response_model=LoginResponse)
async def login(login_data: LoginRequest):
    """用户登录"""
    auth_service = AuthService()
    return await auth_service.login(login_data)

@router.post("/register", response_model=LoginResponse)
async def register(register_data: RegisterRequest):
    """用户注册"""
    auth_service = AuthService()
    return await auth_service.register(register_data)

@router.post("/refresh", response_model=LoginResponse)
async def refresh_token(refresh_data: RefreshTokenRequest):
    """刷新令牌"""
    auth_service = AuthService()
    return await auth_service.refresh_token(refresh_data.refresh_token)

@router.post("/logout")
async def logout(current_user = Depends(get_current_user)):
    """用户登出"""
    auth_service = AuthService()
    await auth_service.logout(current_user.id)
    return {"message": "Logged out successfully"}

@router.post("/change-password")
async def change_password(
    password_data: ChangePasswordRequest,
    current_user = Depends(get_current_user)
):
    """修改密码"""
    auth_service = AuthService()
    await auth_service.change_password(
        current_user.id, 
        password_data.old_password, 
        password_data.new_password
    )
    return {"message": "Password changed successfully"}
```

### 4.2 对话API (api/v1/conversations.py)
```python
from fastapi import APIRouter, Depends, Query, Path
from typing import List, Optional
from app.schemas.conversation import (
    ConversationCreate, ConversationResponse, 
    ConversationList, ConversationUpdate
)
from app.services.conversation_service import ConversationService
from app.dependencies import get_current_user, get_current_tenant

router = APIRouter(prefix="/conversations", tags=["对话管理"])

@router.post("/", response_model=ConversationResponse)
async def create_conversation(
    conversation_data: ConversationCreate,
    current_user = Depends(get_current_user),
    current_tenant = Depends(get_current_tenant)
):
    """创建新对话"""
    service = ConversationService()
    return await service.create_conversation(
        conversation_data, current_user.id, current_tenant.id
    )

@router.get("/", response_model=ConversationList)
async def get_conversations(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None),
    user_id: Optional[int] = Query(None),
    current_user = Depends(get_current_user),
    current_tenant = Depends(get_current_tenant)
):
    """获取对话列表"""
    service = ConversationService()
    return await service.get_conversations(
        current_tenant.id, page, size, status, user_id
    )

@router.get("/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: int = Path(...),
    current_user = Depends(get_current_user),
    current_tenant = Depends(get_current_tenant)
):
    """获取对话详情"""
    service = ConversationService()
    return await service.get_conversation(
        conversation_id, current_tenant.id
    )

@router.put("/{conversation_id}", response_model=ConversationResponse)
async def update_conversation(
    conversation_id: int = Path(...),
    conversation_data: ConversationUpdate = ...,
    current_user = Depends(get_current_user),
    current_tenant = Depends(get_current_tenant)
):
    """更新对话"""
    service = ConversationService()
    return await service.update_conversation(
        conversation_id, conversation_data, current_tenant.id
    )

@router.post("/{conversation_id}/transfer")
async def transfer_to_human(
    conversation_id: int = Path(...),
    current_user = Depends(get_current_user),
    current_tenant = Depends(get_current_tenant)
):
    """转接人工客服"""
    service = ConversationService()
    return await service.transfer_to_human(
        conversation_id, current_tenant.id
    )

@router.post("/{conversation_id}/close")
async def close_conversation(
    conversation_id: int = Path(...),
    current_user = Depends(get_current_user),
    current_tenant = Depends(get_current_tenant)
):
    """关闭对话"""
    service = ConversationService()
    return await service.close_conversation(
        conversation_id, current_tenant.id
    )
```

### 4.3 消息API (api/v1/messages.py)
```python
from fastapi import APIRouter, Depends, Query, Path, UploadFile, File
from typing import List, Optional
from app.schemas.message import (
    MessageCreate, MessageResponse, MessageList
)
from app.services.message_service import MessageService
from app.dependencies import get_current_user, get_current_tenant

router = APIRouter(prefix="/messages", tags=["消息管理"])

@router.post("/", response_model=MessageResponse)
async def send_message(
    message_data: MessageCreate,
    current_user = Depends(get_current_user),
    current_tenant = Depends(get_current_tenant)
):
    """发送消息"""
    service = MessageService()
    return await service.send_message(
        message_data, current_user.id, current_tenant.id
    )

@router.get("/conversations/{conversation_id}", response_model=MessageList)
async def get_messages(
    conversation_id: int = Path(...),
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=100),
    current_user = Depends(get_current_user),
    current_tenant = Depends(get_current_tenant)
):
    """获取对话消息"""
    service = MessageService()
    return await service.get_messages(
        conversation_id, current_tenant.id, page, size
    )

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    current_user = Depends(get_current_user),
    current_tenant = Depends(get_current_tenant)
):
    """上传文件"""
    service = MessageService()
    return await service.upload_file(
        file, current_user.id, current_tenant.id
    )

@router.delete("/{message_id}")
async def delete_message(
    message_id: int = Path(...),
    current_user = Depends(get_current_user),
    current_tenant = Depends(get_current_tenant)
):
    """删除消息"""
    service = MessageService()
    await service.delete_message(
        message_id, current_tenant.id
    )
    return {"message": "Message deleted successfully"}
```

## 5. WebSocket设计

### 5.1 聊天WebSocket (websocket/chat.py)
```python
from fastapi import WebSocket, WebSocketDisconnect, Depends
from typing import Dict, List
import json
import asyncio
from app.core.ai.agent import AIAgent
from app.services.conversation_service import ConversationService
from app.services.message_service import MessageService

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.user_connections: Dict[int, List[str]] = {}
    
    async def connect(self, websocket: WebSocket, session_id: str, user_id: int):
        await websocket.accept()
        self.active_connections[session_id] = websocket
        if user_id not in self.user_connections:
            self.user_connections[user_id] = []
        self.user_connections[user_id].append(session_id)
    
    def disconnect(self, session_id: str, user_id: int):
        if session_id in self.active_connections:
            del self.active_connections[session_id]
        if user_id in self.user_connections:
            self.user_connections[user_id].remove(session_id)
            if not self.user_connections[user_id]:
                del self.user_connections[user_id]
    
    async def send_message(self, session_id: str, message: dict):
        if session_id in self.active_connections:
            websocket = self.active_connections[session_id]
            await websocket.send_text(json.dumps(message))
    
    async def broadcast_to_user(self, user_id: int, message: dict):
        if user_id in self.user_connections:
            for session_id in self.user_connections[user_id]:
                await self.send_message(session_id, message)

manager = ConnectionManager()

@router.websocket("/chat/{session_id}")
async def websocket_chat(
    websocket: WebSocket,
    session_id: str,
    token: str,
    user_id: int = Depends(get_current_user_from_token)
):
    await manager.connect(websocket, session_id, user_id)
    
    # 初始化AI Agent
    ai_agent = AIAgent()
    conversation_service = ConversationService()
    message_service = MessageService()
    
    try:
        while True:
            # 接收用户消息
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # 保存用户消息
            user_message = await message_service.save_user_message(
                session_id, message_data["content"], user_id
            )
            
            # AI处理消息
            ai_response = await ai_agent.process_message(
                session_id, message_data["content"], user_id
            )
            
            # 保存AI回复
            ai_message = await message_service.save_ai_message(
                session_id, ai_response["content"], ai_response.get("metadata")
            )
            
            # 发送AI回复
            await manager.send_message(session_id, {
                "type": "ai_message",
                "message": ai_message.dict(),
                "metadata": ai_response.get("metadata", {})
            })
            
            # 检查是否需要转人工
            if ai_response.get("transfer_to_human"):
                await conversation_service.transfer_to_human(session_id)
                await manager.send_message(session_id, {
                    "type": "transfer_notification",
                    "message": "正在为您转接人工客服，请稍候..."
                })
    
    except WebSocketDisconnect:
        manager.disconnect(session_id, user_id)
    except Exception as e:
        await manager.send_message(session_id, {
            "type": "error",
            "message": "服务异常，请稍后重试"
        })
        manager.disconnect(session_id, user_id)
```

## 6. 依赖注入

### 6.1 通用依赖 (dependencies.py)
```python
from fastapi import Depends, HTTPException, status, Request
from app.models.user import User
from app.models.tenant import Tenant
from app.services.user_service import UserService
from app.services.tenant_service import TenantService

def get_current_user(request: Request) -> User:
    """获取当前用户"""
    if not hasattr(request.state, 'current_user'):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    return request.state.current_user

def get_current_tenant(request: Request) -> Tenant:
    """获取当前租户"""
    if not hasattr(request.state, 'current_tenant'):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tenant context required"
        )
    return request.state.current_tenant

def get_admin_user(current_user: User = Depends(get_current_user)) -> User:
    """获取管理员用户"""
    if current_user.role != 'admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user

def get_agent_user(current_user: User = Depends(get_current_user)) -> User:
    """获取客服用户"""
    if current_user.role not in ['admin', 'agent']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Agent access required"
        )
    return current_user
```

## 7. 响应格式规范

### 7.1 统一响应格式
```python
from typing import Generic, TypeVar, Optional, Any
from pydantic import BaseModel

T = TypeVar('T')

class APIResponse(BaseModel, Generic[T]):
    """统一API响应格式"""
    success: bool = True
    data: Optional[T] = None
    message: str = "Success"
    code: int = 200
    timestamp: int
    request_id: Optional[str] = None

class PaginationMeta(BaseModel):
    """分页元数据"""
    page: int
    size: int
    total: int
    pages: int
    has_next: bool
    has_prev: bool

class PaginatedResponse(BaseModel, Generic[T]):
    """分页响应格式"""
    items: List[T]
    meta: PaginationMeta

class ErrorResponse(BaseModel):
    """错误响应格式"""
    success: bool = False
    error: str
    code: int
    details: Optional[Any] = None
    timestamp: int
    request_id: Optional[str] = None
```

## 8. API文档配置

### 8.1 OpenAPI配置
```python
from fastapi.openapi.utils import get_openapi

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="ChatBot SaaS API",
        version="1.0.0",
        description="智能客服系统API文档",
        routes=app.routes,
    )
    
    # 添加安全定义
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }
    }
    
    # 添加全局安全要求
    openapi_schema["security"] = [{"BearerAuth": []}]
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi
```

## 9. 错误处理

### 9.1 自定义异常 (exceptions.py)
```python
class CustomException(Exception):
    """自定义异常基类"""
    def __init__(self, detail: str, status_code: int = 400, error_code: str = None):
        self.detail = detail
        self.status_code = status_code
        self.error_code = error_code or "GENERAL_ERROR"

class AuthenticationError(CustomException):
    """认证错误"""
    def __init__(self, detail: str = "Authentication failed"):
        super().__init__(detail, 401, "AUTH_ERROR")

class AuthorizationError(CustomException):
    """授权错误"""
    def __init__(self, detail: str = "Access denied"):
        super().__init__(detail, 403, "ACCESS_DENIED")

class ValidationError(CustomException):
    """验证错误"""
    def __init__(self, detail: str = "Validation failed"):
        super().__init__(detail, 422, "VALIDATION_ERROR")

class NotFoundError(CustomException):
    """资源不存在错误"""
    def __init__(self, detail: str = "Resource not found"):
        super().__init__(detail, 404, "NOT_FOUND")

class BusinessError(CustomException):
    """业务逻辑错误"""
    def __init__(self, detail: str, error_code: str = "BUSINESS_ERROR"):
        super().__init__(detail, 400, error_code)
```

## 10. 性能优化

### 10.1 数据库连接池
```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.config import settings

# 创建异步引擎
engine = create_async_engine(
    settings.DATABASE_URL,
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
    pool_pre_ping=True,
    echo=settings.DEBUG
)

# 创建会话工厂
AsyncSessionLocal = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

async def get_db_session():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
```

### 10.2 缓存策略
```python
import redis.asyncio as redis
from app.config import settings

class CacheManager:
    def __init__(self):
        self.redis_client = None
    
    async def init_redis(self):
        self.redis_client = redis.from_url(
            settings.REDIS_URL,
            password=settings.REDIS_PASSWORD,
            decode_responses=True
        )
    
    async def get(self, key: str):
        return await self.redis_client.get(key)
    
    async def set(self, key: str, value: str, expire: int = 3600):
        return await self.redis_client.setex(key, expire, value)
    
    async def delete(self, key: str):
        return await self.redis_client.delete(key)
    
    async def exists(self, key: str):
        return await self.redis_client.exists(key)

cache_manager = CacheManager()
```

这个后端API架构设计提供了完整的FastAPI应用结构，包括认证授权、多租户支持、WebSocket实时通信、错误处理、性能优化等核心功能。架构采用分层设计，便于维护和扩展。