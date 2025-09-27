# 项目初始化和环境配置文档

## 1. 项目概述

本文档详细说明了客服系统AI Agent项目的环境配置、依赖安装和初始化步骤。

### 1.1 技术栈
- **后端**: Python 3.11+ + FastAPI + LangChain + LangGraph
- **前端**: Vue 3 + TypeScript + Vite + Tailwind CSS
- **数据库**: MySQL 5.7+
- **缓存**: Redis 6.0+
- **包管理**: Python使用uv，Node.js使用npm/yarn

### 1.2 系统要求
- Python 3.11+
- Node.js 18+
- MySQL 5.7+
- Redis 6.0+
- Git

## 2. 项目结构

```
ChatBot/
├── backend/                 # 后端代码
│   ├── app/                # FastAPI应用
│   │   ├── __init__.py
│   │   ├── main.py         # 应用入口
│   │   ├── core/           # 核心配置
│   │   │   ├── __init__.py
│   │   │   ├── config.py   # 配置管理
│   │   │   ├── database.py # 数据库连接
│   │   │   └── security.py # 安全配置
│   │   ├── models/         # 数据模型
│   │   │   ├── __init__.py
│   │   │   ├── base.py     # 基础模型
│   │   │   ├── tenant.py   # 租户模型
│   │   │   ├── user.py     # 用户模型
│   │   │   ├── chat.py     # 聊天模型
│   │   │   ├── ticket.py   # 工单模型
│   │   │   └── agent.py    # 客服模型
│   │   ├── api/            # API路由
│   │   │   ├── __init__.py
│   │   │   ├── deps.py     # 依赖注入
│   │   │   ├── auth.py     # 认证路由
│   │   │   ├── chat.py     # 聊天路由
│   │   │   ├── tickets.py  # 工单路由
│   │   │   ├── agents.py   # 客服路由
│   │   │   └── admin.py    # 管理路由
│   │   ├── services/       # 业务服务
│   │   │   ├── __init__.py
│   │   │   ├── ai_agent.py # AI Agent服务
│   │   │   ├── chat.py     # 聊天服务
│   │   │   ├── transfer.py # 转接服务
│   │   │   ├── queue.py    # 队列服务
│   │   │   └── quality.py  # 质量服务
│   │   ├── ai/             # AI相关
│   │   │   ├── __init__.py
│   │   │   ├── agent.py    # AI Agent
│   │   │   ├── memory.py   # 记忆管理
│   │   │   ├── rag.py      # RAG检索
│   │   │   └── workflows/  # LangGraph工作流
│   │   ├── utils/          # 工具函数
│   │   │   ├── __init__.py
│   │   │   ├── logger.py   # 日志工具
│   │   │   ├── redis.py    # Redis工具
│   │   │   └── helpers.py  # 辅助函数
│   │   └── middleware/     # 中间件
│   │       ├── __init__.py
│   │       ├── cors.py     # CORS中间件
│   │       ├── auth.py     # 认证中间件
│   │       └── tenant.py   # 租户中间件
│   ├── tests/              # 测试代码
│   ├── scripts/            # 脚本文件
│   │   ├── init_db.py      # 数据库初始化
│   │   └── seed_data.py    # 种子数据
│   ├── pyproject.toml      # Python项目配置
│   ├── uv.lock            # uv锁定文件
│   └── .env.example       # 环境变量示例
├── frontend/               # 前端代码
│   ├── src/               # 源代码
│   │   ├── main.ts        # 应用入口
│   │   ├── App.vue        # 根组件
│   │   ├── components/    # 组件
│   │   ├── views/         # 页面
│   │   ├── stores/        # 状态管理
│   │   ├── router/        # 路由配置
│   │   ├── api/           # API接口
│   │   ├── utils/         # 工具函数
│   │   └── types/         # TypeScript类型
│   ├── public/            # 静态资源
│   ├── package.json       # Node.js项目配置
│   ├── vite.config.ts     # Vite配置
│   ├── tailwind.config.js # Tailwind配置
│   └── tsconfig.json      # TypeScript配置
├── docs/                  # 文档
├── scripts/               # 项目脚本
│   ├── setup.sh          # 环境安装脚本
│   ├── start-dev.sh      # 开发环境启动
│   └── deploy.sh         # 部署脚本
└── README.md             # 项目说明
```

## 3. 环境配置

### 3.1 Python后端环境配置

#### 3.1.1 安装uv包管理器
```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# 或使用pip安装
pip install uv
```

#### 3.1.2 创建Python项目配置文件

**pyproject.toml**
```toml
[project]
name = "chatbot-backend"
version = "0.1.0"
description = "AI Customer Service System Backend"
authors = [{name = "Your Name", email = "your.email@example.com"}]
readme = "README.md"
requires-python = ">=3.11"

dependencies = [
    "fastapi>=0.104.0",
    "uvicorn[standard]>=0.24.0",
    "sqlalchemy>=2.0.0",
    "alembic>=1.12.0",
    "pymysql>=1.1.0",
    "redis>=5.0.0",
    "pydantic>=2.5.0",
    "pydantic-settings>=2.1.0",
    "python-jose[cryptography]>=3.3.0",
    "passlib[bcrypt]>=1.7.4",
    "python-multipart>=0.0.6",
    "langchain>=0.1.0",
    "langchain-community>=0.0.10",
    "langgraph>=0.0.20",
    "langchain-openai>=0.0.5",
    "langchain-chroma>=0.1.0",
    "sentence-transformers>=2.2.2",
    "tiktoken>=0.5.2",
    "websockets>=12.0",
    "celery>=5.3.0",
    "flower>=2.0.1",
    "structlog>=23.2.0",
    "httpx>=0.25.0",
    "aiofiles>=23.2.1",
    "python-dotenv>=1.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.4.0",
    "pytest-asyncio>=0.21.0",
    "pytest-cov>=4.1.0",
    "black>=23.0.0",
    "isort>=5.12.0",
    "flake8>=6.0.0",
    "mypy>=1.7.0",
    "pre-commit>=3.5.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.black]
line-length = 88
target-version = ['py311']
include = '\.pyi?$'

[tool.isort]
profile = "black"
line_length = 88

[tool.mypy]
python_version = "3.11"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
```

#### 3.1.3 环境变量配置

**.env.example**
```env
# 应用配置
APP_NAME=ChatBot AI Agent
APP_VERSION=0.1.0
DEBUG=true
ENVIRONMENT=development
SECRET_KEY=your-secret-key-here
API_V1_STR=/api/v1

# 数据库配置
DATABASE_URL=mysql+pymysql://username:password@localhost:3306/chatbot
DATABASE_ECHO=false

# Redis配置
REDIS_URL=redis://localhost:6379/0
REDIS_PASSWORD=

# JWT配置
JWT_SECRET_KEY=your-jwt-secret-key
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

# OpenAI配置
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-4
OPENAI_TEMPERATURE=0.7
OPENAI_MAX_TOKENS=2000

# 向量数据库配置
CHROMA_PERSIST_DIRECTORY=./data/chroma
EMBEDDING_MODEL=text-embedding-ada-002

# 文件存储配置
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=10485760  # 10MB

# 邮件配置
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
EMAILS_FROM_EMAIL=your-email@gmail.com
EMAILS_FROM_NAME=ChatBot System

# Celery配置
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# 日志配置
LOG_LEVEL=INFO
LOG_FILE=./logs/app.log

# CORS配置
ALLOWED_ORIGINS=["http://localhost:3000", "http://localhost:5173"]

# 限流配置
RATE_LIMIT_PER_MINUTE=60
RATE_LIMIT_BURST=10

# 监控配置
SENTRY_DSN=
PROMETHEUS_ENABLED=false
```

### 3.2 Vue3前端环境配置

#### 3.2.1 package.json
```json
{
  "name": "chatbot-frontend",
  "version": "0.1.0",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vue-tsc && vite build",
    "preview": "vite preview",
    "lint": "eslint . --ext .vue,.js,.jsx,.cjs,.mjs,.ts,.tsx,.cts,.mts --fix --ignore-path .gitignore",
    "format": "prettier --write src/",
    "type-check": "vue-tsc --noEmit"
  },
  "dependencies": {
    "vue": "^3.3.8",
    "vue-router": "^4.2.5",
    "pinia": "^2.1.7",
    "@vueuse/core": "^10.5.0",
    "axios": "^1.6.0",
    "socket.io-client": "^4.7.4",
    "@headlessui/vue": "^1.7.16",
    "@heroicons/vue": "^2.0.18",
    "tailwindcss": "^3.3.6",
    "@tailwindcss/forms": "^0.5.7",
    "@tailwindcss/typography": "^0.5.10",
    "dayjs": "^1.11.10",
    "lodash-es": "^4.17.21",
    "marked": "^9.1.6",
    "highlight.js": "^11.9.0",
    "chart.js": "^4.4.0",
    "vue-chartjs": "^5.2.0",
    "nprogress": "^0.2.0",
    "js-cookie": "^3.0.5"
  },
  "devDependencies": {
    "@types/node": "^20.9.0",
    "@types/lodash-es": "^4.17.12",
    "@types/js-cookie": "^3.0.6",
    "@types/nprogress": "^0.2.3",
    "@vitejs/plugin-vue": "^4.4.1",
    "@vue/eslint-config-prettier": "^8.0.0",
    "@vue/eslint-config-typescript": "^12.0.0",
    "@vue/tsconfig": "^0.4.0",
    "autoprefixer": "^10.4.16",
    "eslint": "^8.53.0",
    "eslint-plugin-vue": "^9.18.1",
    "postcss": "^8.4.31",
    "prettier": "^3.0.3",
    "typescript": "~5.2.2",
    "vite": "^4.5.0",
    "vue-tsc": "^1.8.22"
  }
}
```

#### 3.2.2 Vite配置

**vite.config.ts**
```typescript
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src'),
    },
  },
  server: {
    port: 3000,
    host: true,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
      },
      '/ws': {
        target: 'ws://localhost:8000',
        ws: true,
        changeOrigin: true,
      },
    },
  },
  build: {
    outDir: 'dist',
    sourcemap: false,
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ['vue', 'vue-router', 'pinia'],
          ui: ['@headlessui/vue', '@heroicons/vue'],
          utils: ['axios', 'dayjs', 'lodash-es'],
        },
      },
    },
  },
  optimizeDeps: {
    include: ['vue', 'vue-router', 'pinia', 'axios'],
  },
})
```

#### 3.2.3 TypeScript配置

**tsconfig.json**
```json
{
  "extends": "@vue/tsconfig/tsconfig.dom.json",
  "include": [
    "env.d.ts",
    "src/**/*",
    "src/**/*.vue"
  ],
  "exclude": [
    "src/**/__tests__/*"
  ],
  "compilerOptions": {
    "composite": true,
    "baseUrl": ".",
    "paths": {
      "@/*": ["./src/*"]
    },
    "types": [
      "node"
    ],
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noImplicitReturns": true,
    "skipLibCheck": true
  }
}
```

#### 3.2.4 Tailwind CSS配置

**tailwind.config.js**
```javascript
/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#eff6ff',
          500: '#3b82f6',
          600: '#2563eb',
          700: '#1d4ed8',
        },
        gray: {
          50: '#f9fafb',
          100: '#f3f4f6',
          200: '#e5e7eb',
          300: '#d1d5db',
          400: '#9ca3af',
          500: '#6b7280',
          600: '#4b5563',
          700: '#374151',
          800: '#1f2937',
          900: '#111827',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      animation: {
        'fade-in': 'fadeIn 0.5s ease-in-out',
        'slide-up': 'slideUp 0.3s ease-out',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        slideUp: {
          '0%': { transform: 'translateY(10px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
      },
    },
  },
  plugins: [
    require('@tailwindcss/forms'),
    require('@tailwindcss/typography'),
  ],
}
```

## 4. 数据库初始化脚本

### 4.1 数据库初始化脚本

**scripts/init_db.py**
```python
#!/usr/bin/env python3
"""
数据库初始化脚本
"""

import asyncio
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from app.core.config import settings
from app.core.database import Base, engine
from app.models import *  # 导入所有模型
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_database_if_not_exists():
    """
    创建数据库（如果不存在）
    """
    try:
        # 解析数据库URL获取数据库名
        db_url_parts = settings.DATABASE_URL.split('/')
        db_name = db_url_parts[-1]
        base_url = '/'.join(db_url_parts[:-1])
        
        # 连接到MySQL服务器（不指定数据库）
        temp_engine = create_engine(base_url + '/mysql')
        
        with temp_engine.connect() as conn:
            # 检查数据库是否存在
            result = conn.execute(
                text(f"SELECT SCHEMA_NAME FROM INFORMATION_SCHEMA.SCHEMATA WHERE SCHEMA_NAME = '{db_name}'")
            )
            
            if not result.fetchone():
                # 创建数据库
                conn.execute(text(f"CREATE DATABASE {db_name} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
                conn.commit()
                logger.info(f"数据库 {db_name} 创建成功")
            else:
                logger.info(f"数据库 {db_name} 已存在")
        
        temp_engine.dispose()
        
    except SQLAlchemyError as e:
        logger.error(f"创建数据库失败: {e}")
        raise


def create_tables():
    """
    创建所有表
    """
    try:
        logger.info("开始创建数据库表...")
        Base.metadata.create_all(bind=engine)
        logger.info("数据库表创建成功")
    except SQLAlchemyError as e:
        logger.error(f"创建表失败: {e}")
        raise


def create_indexes():
    """
    创建额外的索引
    """
    try:
        with engine.connect() as conn:
            # 创建全文索引
            indexes = [
                "CREATE FULLTEXT INDEX idx_knowledge_content ON knowledge_base(content)",
                "CREATE INDEX idx_chat_messages_session_time ON chat_messages(session_id, timestamp)",
                "CREATE INDEX idx_tickets_tenant_status_priority ON tickets(tenant_id, status, priority)",
                "CREATE INDEX idx_agents_tenant_status ON agents(tenant_id, status)",
            ]
            
            for index_sql in indexes:
                try:
                    conn.execute(text(index_sql))
                    logger.info(f"索引创建成功: {index_sql.split()[4]}")
                except SQLAlchemyError as e:
                    if "Duplicate key name" not in str(e):
                        logger.warning(f"索引创建失败: {e}")
            
            conn.commit()
            
    except SQLAlchemyError as e:
        logger.error(f"创建索引失败: {e}")


def main():
    """
    主函数
    """
    try:
        logger.info("开始初始化数据库...")
        
        # 1. 创建数据库
        create_database_if_not_exists()
        
        # 2. 创建表
        create_tables()
        
        # 3. 创建索引
        create_indexes()
        
        logger.info("数据库初始化完成！")
        
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
```

### 4.2 种子数据脚本

**scripts/seed_data.py**
```python
#!/usr/bin/env python3
"""
种子数据脚本
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime, timedelta

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.tenant import Tenant
from app.models.user import User
from app.models.agent import Agent
from app.models.knowledge import KnowledgeBase
from app.core.security import get_password_hash
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_default_tenant(db: Session) -> Tenant:
    """
    创建默认租户
    """
    tenant = db.query(Tenant).filter(Tenant.code == "default").first()
    if not tenant:
        tenant = Tenant(
            name="默认租户",
            code="default",
            description="系统默认租户",
            settings={
                "max_agents": 10,
                "max_knowledge_items": 1000,
                "ai_model": "gpt-4",
                "features": ["chat", "transfer", "analytics"]
            },
            is_active=True
        )
        db.add(tenant)
        db.commit()
        db.refresh(tenant)
        logger.info(f"创建默认租户: {tenant.name}")
    else:
        logger.info("默认租户已存在")
    
    return tenant


def create_admin_user(db: Session, tenant: Tenant) -> User:
    """
    创建管理员用户
    """
    admin_user = db.query(User).filter(
        User.email == "admin@example.com"
    ).first()
    
    if not admin_user:
        admin_user = User(
            tenant_id=tenant.id,
            email="admin@example.com",
            username="admin",
            full_name="系统管理员",
            hashed_password=get_password_hash("admin123"),
            role="admin",
            is_active=True,
            is_verified=True
        )
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        logger.info(f"创建管理员用户: {admin_user.email}")
    else:
        logger.info("管理员用户已存在")
    
    return admin_user


def create_demo_agent(db: Session, tenant: Tenant, admin_user: User) -> Agent:
    """
    创建演示客服
    """
    demo_agent = db.query(Agent).filter(
        Agent.employee_id == "AGENT001"
    ).first()
    
    if not demo_agent:
        demo_agent = Agent(
            tenant_id=tenant.id,
            user_id=admin_user.id,
            employee_id="AGENT001",
            name="演示客服",
            email="agent@example.com",
            department="客服部",
            position="高级客服",
            level="senior",
            specialties=["技术支持", "产品咨询"],
            languages=["中文", "英文"],
            status="offline",
            max_concurrent=5,
            work_schedule={
                "monday": {"start": "09:00", "end": "18:00"},
                "tuesday": {"start": "09:00", "end": "18:00"},
                "wednesday": {"start": "09:00", "end": "18:00"},
                "thursday": {"start": "09:00", "end": "18:00"},
                "friday": {"start": "09:00", "end": "18:00"}
            },
            timezone="Asia/Shanghai",
            permissions=["view_tickets", "handle_tickets", "transfer_tickets"],
            can_receive_tickets=True,
            is_active=True
        )
        db.add(demo_agent)
        db.commit()
        db.refresh(demo_agent)
        logger.info(f"创建演示客服: {demo_agent.name}")
    else:
        logger.info("演示客服已存在")
    
    return demo_agent


def create_sample_knowledge(db: Session, tenant: Tenant) -> None:
    """
    创建示例知识库
    """
    knowledge_items = [
        {
            "title": "如何重置密码",
            "content": "用户可以通过以下步骤重置密码：\n1. 点击登录页面的'忘记密码'链接\n2. 输入注册邮箱\n3. 查收邮件并点击重置链接\n4. 设置新密码",
            "category": "账户管理",
            "tags": ["密码", "重置", "账户"]
        },
        {
            "title": "如何联系客服",
            "content": "您可以通过以下方式联系我们的客服团队：\n1. 在线聊天：点击页面右下角的聊天图标\n2. 邮件：发送邮件至 support@example.com\n3. 电话：拨打客服热线 400-123-4567\n4. 工作时间：周一至周五 9:00-18:00",
            "category": "客服支持",
            "tags": ["联系方式", "客服", "支持"]
        },
        {
            "title": "产品功能介绍",
            "content": "我们的产品主要功能包括：\n1. AI智能客服：24小时自动回复\n2. 人工转接：复杂问题转人工处理\n3. 知识库管理：丰富的帮助文档\n4. 数据分析：详细的服务统计报告\n5. 多租户支持：企业级部署方案",
            "category": "产品介绍",
            "tags": ["功能", "介绍", "产品"]
        },
        {
            "title": "常见技术问题",
            "content": "常见技术问题及解决方案：\n1. 页面加载慢：清除浏览器缓存\n2. 无法登录：检查网络连接和账户状态\n3. 功能异常：尝试刷新页面或重启浏览器\n4. 数据同步问题：等待几分钟后重试\n如问题持续存在，请联系技术支持。",
            "category": "技术支持",
            "tags": ["技术", "问题", "解决方案"]
        }
    ]
    
    for item_data in knowledge_items:
        existing_item = db.query(KnowledgeBase).filter(
            KnowledgeBase.title == item_data["title"]
        ).first()
        
        if not existing_item:
            knowledge_item = KnowledgeBase(
                tenant_id=tenant.id,
                title=item_data["title"],
                content=item_data["content"],
                category=item_data["category"],
                tags=item_data["tags"],
                status="published",
                is_active=True
            )
            db.add(knowledge_item)
            logger.info(f"创建知识库条目: {item_data['title']}")
    
    db.commit()


def main():
    """
    主函数
    """
    try:
        logger.info("开始创建种子数据...")
        
        db = SessionLocal()
        
        # 1. 创建默认租户
        tenant = create_default_tenant(db)
        
        # 2. 创建管理员用户
        admin_user = create_admin_user(db, tenant)
        
        # 3. 创建演示客服
        demo_agent = create_demo_agent(db, tenant, admin_user)
        
        # 4. 创建示例知识库
        create_sample_knowledge(db, tenant)
        
        db.close()
        
        logger.info("种子数据创建完成！")
        logger.info("默认管理员账户: admin@example.com / admin123")
        
    except Exception as e:
        logger.error(f"创建种子数据失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
```

## 5. 项目启动脚本

### 5.1 环境安装脚本

**scripts/setup.sh**
```bash
#!/bin/bash

# 客服系统AI Agent环境安装脚本

set -e

echo "🚀 开始安装客服系统AI Agent环境..."

# 检查系统要求
check_requirements() {
    echo "📋 检查系统要求..."
    
    # 检查Python版本
    if ! command -v python3 &> /dev/null; then
        echo "❌ Python 3 未安装，请先安装 Python 3.11+"
        exit 1
    fi
    
    python_version=$(python3 --version | cut -d" " -f2 | cut -d"." -f1,2)
    if [[ "$python_version" < "3.11" ]]; then
        echo "❌ Python 版本过低，需要 3.11+，当前版本: $python_version"
        exit 1
    fi
    
    # 检查Node.js版本
    if ! command -v node &> /dev/null; then
        echo "❌ Node.js 未安装，请先安装 Node.js 18+"
        exit 1
    fi
    
    node_version=$(node --version | cut -d"v" -f2 | cut -d"." -f1)
    if [[ "$node_version" < "18" ]]; then
        echo "❌ Node.js 版本过低，需要 18+，当前版本: v$node_version"
        exit 1
    fi
    
    # 检查MySQL
    if ! command -v mysql &> /dev/null; then
        echo "⚠️  MySQL 未安装，请确保 MySQL 5.7+ 已安装并运行"
    fi
    
    # 检查Redis
    if ! command -v redis-cli &> /dev/null; then
        echo "⚠️  Redis 未安装，请确保 Redis 6.0+ 已安装并运行"
    fi
    
    echo "✅ 系统要求检查完成"
}

# 安装uv包管理器
install_uv() {
    echo "📦 安装 uv 包管理器..."
    
    if ! command -v uv &> /dev/null; then
        curl -LsSf https://astral.sh/uv/install.sh | sh
        export PATH="$HOME/.cargo/bin:$PATH"
        echo "✅ uv 安装完成"
    else
        echo "✅ uv 已安装"
    fi
}

# 设置后端环境
setup_backend() {
    echo "🐍 设置后端环境..."
    
    cd backend
    
    # 创建虚拟环境并安装依赖
    uv venv
    source .venv/bin/activate
    uv pip install -e .
    uv pip install -e ".[dev]"
    
    # 复制环境变量文件
    if [ ! -f .env ]; then
        cp .env.example .env
        echo "📝 请编辑 backend/.env 文件配置数据库和其他服务"
    fi
    
    # 创建必要目录
    mkdir -p logs uploads data/chroma
    
    echo "✅ 后端环境设置完成"
    cd ..
}

# 设置前端环境
setup_frontend() {
    echo "🎨 设置前端环境..."
    
    cd frontend
    
    # 安装依赖
    npm install
    
    echo "✅ 前端环境设置完成"
    cd ..
}

# 初始化数据库
init_database() {
    echo "🗄️  初始化数据库..."
    
    cd backend
    source .venv/bin/activate
    
    # 运行数据库初始化脚本
    python scripts/init_db.py
    
    # 创建种子数据
    python scripts/seed_data.py
    
    echo "✅ 数据库初始化完成"
    cd ..
}

# 主函数
main() {
    check_requirements
    install_uv
    setup_backend
    setup_frontend
    
    echo ""
    echo "🎉 环境安装完成！"
    echo ""
    echo "📝 下一步操作："
    echo "1. 编辑 backend/.env 文件配置数据库连接"
    echo "2. 确保 MySQL 和 Redis 服务正在运行"
    echo "3. 运行 ./scripts/start-dev.sh 启动开发环境"
    echo ""
    echo "🔗 默认访问地址："
    echo "   前端: http://localhost:3000"
    echo "   后端API: http://localhost:8000"
    echo "   API文档: http://localhost:8000/docs"
    echo ""
    echo "👤 默认管理员账户："
    echo "   邮箱: admin@example.com"
    echo "   密码: admin123"
}

# 运行主函数
main
```

### 5.2 开发环境启动脚本

**scripts/start-dev.sh**
```bash
#!/bin/bash

# 开发环境启动脚本

set -e

echo "🚀 启动客服系统AI Agent开发环境..."

# 检查服务状态
check_services() {
    echo "🔍 检查服务状态..."
    
    # 检查MySQL
    if ! pgrep -x "mysqld" > /dev/null; then
        echo "❌ MySQL 服务未运行，请启动 MySQL"
        exit 1
    fi
    
    # 检查Redis
    if ! pgrep -x "redis-server" > /dev/null; then
        echo "❌ Redis 服务未运行，请启动 Redis"
        exit 1
    fi
    
    echo "✅ 服务状态检查完成"
}

# 启动后端服务
start_backend() {
    echo "🐍 启动后端服务..."
    
    cd backend
    
    # 激活虚拟环境
    source .venv/bin/activate
    
    # 启动FastAPI服务
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
    BACKEND_PID=$!
    
    echo "✅ 后端服务已启动 (PID: $BACKEND_PID)"
    cd ..
}

# 启动前端服务
start_frontend() {
    echo "🎨 启动前端服务..."
    
    cd frontend
    
    # 启动Vite开发服务器
    npm run dev &
    FRONTEND_PID=$!
    
    echo "✅ 前端服务已启动 (PID: $FRONTEND_PID)"
    cd ..
}

# 启动Celery worker (可选)
start_celery() {
    echo "⚡ 启动Celery worker..."
    
    cd backend
    source .venv/bin/activate
    
    # 启动Celery worker
    celery -A app.core.celery worker --loglevel=info &
    CELERY_PID=$!
    
    echo "✅ Celery worker已启动 (PID: $CELERY_PID)"
    cd ..
}

# 清理函数
cleanup() {
    echo ""
    echo "🛑 正在停止服务..."
    
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
        echo "✅ 后端服务已停止"
    fi
    
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
        echo "✅ 前端服务已停止"
    fi
    
    if [ ! -z "$CELERY_PID" ]; then
        kill $CELERY_PID 2>/dev/null || true
        echo "✅ Celery worker已停止"
    fi
    
    echo "👋 开发环境已停止"
    exit 0
}

# 设置信号处理
trap cleanup SIGINT SIGTERM

# 主函数
main() {
    check_services
    start_backend
    sleep 3  # 等待后端启动
    start_frontend
    
    # 可选：启动Celery
    # start_celery
    
    echo ""
    echo "🎉 开发环境启动完成！"
    echo ""
    echo "🔗 访问地址："
    echo "   前端应用: http://localhost:3000"
    echo "   后端API: http://localhost:8000"
    echo "   API文档: http://localhost:8000/docs"
    echo "   交互式API: http://localhost:8000/redoc"
    echo ""
    echo "📝 日志查看："
    echo "   后端日志: tail -f backend/logs/app.log"
    echo "   前端日志: 查看终端输出"
    echo ""
    echo "⏹️  按 Ctrl+C 停止所有服务"
    
    # 等待用户中断
    wait
}

# 运行主函数
main
```

## 6. 开发工具配置

### 6.1 Git配置

**.gitignore**
```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
PIPFILE.lock

# Virtual Environment
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
.DS_Store?
._*
.Spotlight-V100
.Trashes
ehthumbs.db
Thumbs.db

# Logs
logs/
*.log
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# Runtime data
pids
*.pid
*.seed
*.pid.lock

# Coverage directory used by tools like istanbul
coverage/

# nyc test coverage
.nyc_output

# Dependency directories
node_modules/
jspm_packages/

# Optional npm cache directory
.npm

# Optional REPL history
.node_repl_history

# Output of 'npm pack'
*.tgz

# Yarn Integrity file
.yarn-integrity

# dotenv environment variables file
.env.local
.env.development.local
.env.test.local
.env.production.local

# parcel-bundler cache (https://parceljs.org/)
.cache
.parcel-cache

# next.js build output
.next

# nuxt.js build output
.nuxt

# vuepress build output
.vuepress/dist

# Serverless directories
.serverless

# FuseBox cache
.fusebox/

# DynamoDB Local files
.dynamodb/

# TernJS port file
.tern-port

# Stores VSCode versions used for testing VSCode extensions
.vscode-test

# Project specific
uploads/
data/
*.sqlite
*.db
.pytest_cache/
.coverage
htmlcov/

# Frontend build
frontend/dist/
frontend/.temp/
frontend/.cache/
```

### 6.2 Pre-commit配置

**.pre-commit-config.yaml**
```yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.5.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files
      - id: check-merge-conflict

  - repo: https://github.com/psf/black
    rev: 23.11.0
    hooks:
      - id: black
        language_version: python3
        files: ^backend/

  - repo: https://github.com/pycqa/isort
    rev: 5.12.0
    hooks:
      - id: isort
        files: ^backend/
        args: ["--profile", "black"]

  - repo: https://github.com/pycqa/flake8
    rev: 6.1.0
    hooks:
      - id: flake8
        files: ^backend/
        args: ["--max-line-length=88", "--extend-ignore=E203,W503"]

  - repo: https://github.com/pre-commit/mirrors-prettier
    rev: v3.0.3
    hooks:
      - id: prettier
        files: ^frontend/
        types_or: [javascript, jsx, ts, tsx, vue, css, scss, json, yaml, markdown]
```

## 7. 总结

本文档提供了完整的项目初始化和环境配置指南，包括：

### 7.1 环境配置
1. **Python后端**: uv包管理、FastAPI配置、依赖管理
2. **Vue3前端**: Vite构建、TypeScript配置、Tailwind CSS
3. **数据库**: MySQL初始化、表结构创建、索引优化
4. **缓存**: Redis配置和连接

### 7.2 开发工具
1. **代码质量**: Black、isort、flake8、prettier
2. **版本控制**: Git配置、pre-commit钩子
3. **类型检查**: mypy、TypeScript
4. **测试框架**: pytest、jest

### 7.3 自动化脚本
1. **环境安装**: 一键安装所有依赖
2. **数据库初始化**: 自动创建表和种子数据
3. **开发启动**: 同时启动前后端服务
4. **部署脚本**: 生产环境部署自动化

### 7.4 最佳实践
1. **配置管理**: 环境变量分离、配置验证
2. **依赖管理**: 版本锁定、安全更新
3. **代码规范**: 统一格式化、静态检查
4. **文档维护**: 详细的安装和使用说明

通过这套完整的配置，开发者可以快速搭建开发环境，确保项目的一致性和可维护性。