# 部署和运维文档

## 目录

1. [开发环境部署](#开发环境部署)
2. [单实例部署](#单实例部署)
3. [扩容方案](#扩容方案)
4. [Docker容器化部署](#docker容器化部署)
5. [云平台部署](#云平台部署)
6. [监控和日志](#监控和日志)
7. [备份和恢复](#备份和恢复)
8. [性能优化](#性能优化)
9. [安全配置](#安全配置)
10. [故障排除](#故障排除)
11. [运维脚本](#运维脚本)
12. [升级和维护](#升级和维护)

## 开发环境部署

### 环境要求
- **Python**: 3.11+
- **Node.js**: 18+
- **MySQL**: 5.7+
- **Redis**: 6+
- **uv**: Python包管理器
- **npm**: Node.js包管理器

### 软件安装

#### 安装uv（Python包管理器）
```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

#### 安装Node.js和npm
```bash
# 使用nvm安装（推荐）
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
nvm install 18
nvm use 18
```

#### 安装数据库
```bash
# MySQL (macOS)
brew install mysql
brew services start mysql

# Redis (macOS)
brew install redis
brew services start redis

# Ubuntu/Debian
sudo apt update
sudo apt install mysql-server redis-server
sudo systemctl start mysql redis-server
```

### 项目启动

#### 后端启动
```bash
# 克隆项目
git clone <repository-url>
cd chatbot

# 进入后端目录
cd backend

# 创建虚拟环境并安装依赖
uv venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
uv pip install -e .

# 配置环境变量
cp .env.example .env
# 编辑.env文件，配置数据库连接等

# 数据库初始化
python scripts/init_db.py

# 启动后端服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 --reload-dir ./
```

#### 前端启动
```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

### 开发环境配置

#### 环境变量配置（.env）
```env
# 数据库配置
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/chatbot_dev
REDIS_URL=redis://localhost:6379/0

# 低配置优化
WORKERS=2
MAX_CONNECTIONS=50
REDIS_MAX_CONNECTIONS=10

# AI配置
OPENAI_API_KEY=your_openai_api_key
OPENAI_BASE_URL=https://api.openai.com/v1

# JWT配置
SECRET_KEY=your_secret_key
ACCESS_TOKEN_EXPIRE_MINUTES=30

# 开发模式
DEBUG=true
ENVIRONMENT=development
```

#### 前端环境配置（.env.local）
```env
VITE_API_BASE_URL=http://localhost:8000/api
VITE_WS_URL=ws://localhost:8000/ws
```

## 单实例部署

### 服务器要求
- **CPU**: 2核心（最低配置）
- **内存**: 2GB（最低配置，建议4GB+）
- **存储**: 20GB+
- **操作系统**: Ubuntu 20.04+ / CentOS 8+

### 部署架构
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Nginx         │    │  应用服务       │    │   数据库        │
│                 │    │                 │    │                 │
│ - 反向代理      │◄──►│ - FastAPI       │◄──►│ - MySQL         │
│ - 静态文件      │    │ - Vue3 SPA      │    │ - Redis         │
│ - SSL终止       │    │ - Gunicorn      │    │ - 本地存储      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### 部署步骤

#### 安装系统依赖
```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装基础软件
sudo apt install -y nginx mysql-server-5.7 redis-server \
    python3.11 python3.11-venv git curl

# 安装uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# 安装Node.js
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs
```

#### 部署应用
```bash
# 创建应用目录
sudo mkdir -p /opt/chatbot
sudo chown $USER:$USER /opt/chatbot
cd /opt/chatbot

# 克隆代码
git clone <repository-url> .

# 后端部署
cd backend
uv venv
source .venv/bin/activate
uv pip install -e .
uv pip install gunicorn

# 前端构建
cd ../frontend
npm install
npm run build
cd ..

# 配置生产环境变量
cp backend/.env.example backend/.env.prod
# 编辑生产配置

# 数据库初始化
     cd backend
     python scripts/init_db.py --env=prod
     ```

     #### 配置服务

     **Systemd服务配置**
     ```bash
     # 创建后端服务
     sudo tee /etc/systemd/system/chatbot-api.service > /dev/null <<EOF
     [Unit]
     Description=ChatBot API
     After=network.target

     [Service]
     Type=exec
     User=www-data
     Group=www-data
     WorkingDirectory=/opt/chatbot/backend
     Environment=PATH=/opt/chatbot/backend/.venv/bin
     ExecStart=/opt/chatbot/backend/.venv/bin/gunicorn app.main:app -w 2 -k uvicorn.workers.UvicornWorker -b 127.0.0.1:8000 --max-requests 1000 --max-requests-jitter 100
     Restart=always

     [Install]
     WantedBy=multi-user.target
     EOF

     # 启动服务
     sudo systemctl daemon-reload
     sudo systemctl enable chatbot-api
     sudo systemctl start chatbot-api
     ```

     **Nginx配置**
     ```bash
     # 创建Nginx配置
     sudo tee /etc/nginx/sites-available/chatbot > /dev/null <<EOF
     server {
         listen 80;
         server_name your-domain.com;
         
         # 前端静态文件
         location / {
             root /opt/chatbot/frontend/dist;
             try_files \$uri \$uri/ /index.html;
         }
         
         # API代理
         location /api/ {
             proxy_pass http://127.0.0.1:8000;
             proxy_set_header Host \$host;
             proxy_set_header X-Real-IP \$remote_addr;
             proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
             proxy_set_header X-Forwarded-Proto \$scheme;
         }
         
         # WebSocket代理
         location /ws/ {
             proxy_pass http://127.0.0.1:8000;
             proxy_http_version 1.1;
             proxy_set_header Upgrade \$http_upgrade;
             proxy_set_header Connection "upgrade";
             proxy_set_header Host \$host;
             proxy_set_header X-Real-IP \$remote_addr;
         }
     }
     EOF

     # 启用站点
     sudo ln -s /etc/nginx/sites-available/chatbot /etc/nginx/sites-enabled/
     sudo nginx -t
     sudo systemctl restart nginx
     ```

     ### SSL配置（可选）
     ```bash
     # 安装Certbot
     sudo apt install certbot python3-certbot-nginx

     # 获取SSL证书
     sudo certbot --nginx -d your-domain.com
     ```

     ### 低配置优化（2核2GB）
     
     对于2核2GB的最低配置服务器，需要进行以下优化：
     
     #### MySQL优化
     ```bash
     # 编辑MySQL配置
     sudo nano /etc/mysql/mysql.conf.d/mysqld.cnf
     
     # 添加以下配置
     [mysqld]
     innodb_buffer_pool_size = 512M
     innodb_log_file_size = 64M
     max_connections = 50
     query_cache_size = 32M
     query_cache_limit = 2M
     thread_cache_size = 8
     table_open_cache = 256
     
     # 重启MySQL
     sudo systemctl restart mysql
     ```
     
     #### Redis优化
     ```bash
     # 编辑Redis配置
     sudo nano /etc/redis/redis.conf
     
     # 修改以下配置
     maxmemory 256mb
     maxmemory-policy allkeys-lru
     save 900 1
     save 300 10
     save 60 10000
     
     # 重启Redis
     sudo systemctl restart redis
     ```
     
     #### 系统优化
     ```bash
     # 创建swap文件（如果内存不足）
     sudo fallocate -l 1G /swapfile
     sudo chmod 600 /swapfile
     sudo mkswap /swapfile
     sudo swapon /swapfile
     echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
     
     # 调整系统参数
     echo 'vm.swappiness=10' | sudo tee -a /etc/sysctl.conf
     echo 'vm.vfs_cache_pressure=50' | sudo tee -a /etc/sysctl.conf
     sudo sysctl -p
     ```
     
     #### 应用配置优化
     ```bash
     # 后端环境变量优化（.env.prod）
     WORKERS=2
     MAX_CONNECTIONS=50
     REDIS_MAX_CONNECTIONS=10
     DB_POOL_SIZE=5
     DB_MAX_OVERFLOW=10
     
     # 限制AI模型并发
     AI_MAX_CONCURRENT_REQUESTS=2
     AI_REQUEST_TIMEOUT=30
     
     # 文件上传限制
     MAX_FILE_SIZE=10MB
     MAX_FILES_PER_REQUEST=3
     ```

## 扩容方案

### 水平扩容架构
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   负载均衡      │    │  应用集群       │    │   数据库集群    │
│                 │    │                 │    │                 │
│ - Nginx/HAProxy │◄──►│ - 多个API实例   │◄──►│ - MySQL         │
│ - CDN           │    │ - 容器化部署    │    │   主从复制      │
│ - 静态资源      │    │ - 自动扩缩容    │    │ - Redis集群     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### 扩容策略

#### 应用层扩容
- **容器化**: 使用Docker + Kubernetes部署
- **负载均衡**: Nginx/HAProxy分发请求
- **自动扩缩容**: 基于CPU/内存使用率自动调整实例数量
- **微服务拆分**: 将AI处理、文件服务等拆分为独立服务

#### 数据库扩容
- **读写分离**: MySQL主从架构，读请求分发到从库
- **分库分表**: 按租户ID进行数据分片
- **缓存层**: Redis集群缓存热点数据
- **向量数据库**: 使用专业向量数据库（如Pinecone、Weaviate）

#### 存储扩容
- **对象存储**: 文件上传到云存储（AWS S3、阿里云OSS）
- **CDN加速**: 静态资源通过CDN分发
- **数据备份**: 定期备份到云存储

#### 监控告警
- **应用监控**: Prometheus + Grafana
- **日志收集**: ELK Stack（Elasticsearch + Logstash + Kibana）
- **错误追踪**: Sentry
- **性能监控**: APM工具（如New Relic、DataDog）

### 云原生部署

#### Kubernetes部署
- **容器编排**: 使用Kubernetes管理容器
- **服务网格**: Istio提供服务间通信
- **配置管理**: ConfigMap和Secret管理配置
- **持久化存储**: 使用云存储卷

#### 云服务集成
- **托管数据库**: 使用云厂商的托管MySQL、Redis
- **AI服务**: 集成云AI服务（如AWS Bedrock、Azure OpenAI）
- **消息队列**: 使用云消息队列服务
- **自动扩缩容**: 基于云平台的自动扩缩容能力

### 部署架构图

```
┌─────────────────────────────────────────────────────────────┐
│                        生产环境架构                          │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │   Nginx     │  │   CDN       │  │   SSL证书   │         │
│  │   反向代理   │  │   内容分发   │  │   HTTPS     │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  FastAPI    │  │  FastAPI    │  │  FastAPI    │         │
│  │   实例1      │  │   实例2      │  │   实例3      │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │   MySQL     │  │    Redis    │  │   Chroma    │         │
│  │   主从复制   │  │   集群模式   │  │   向量数据库  │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
└─────────────────────────────────────────────────────────────┘
```

## 环境要求

### 硬件要求

#### 最小配置（开发/测试）
- **CPU**: 2核心
- **内存**: 4GB RAM
- **存储**: 50GB SSD
- **网络**: 10Mbps

#### 推荐配置（生产环境）
- **CPU**: 8核心
- **内存**: 16GB RAM
- **存储**: 200GB SSD
- **网络**: 100Mbps

#### 高性能配置（大规模部署）
- **CPU**: 16核心+
- **内存**: 32GB+ RAM
- **存储**: 500GB+ NVMe SSD
- **网络**: 1Gbps+

### 软件要求

#### 操作系统
- **Linux**: Ubuntu 20.04+ / CentOS 8+ / RHEL 8+
- **macOS**: 12.0+ (开发环境)
- **Windows**: Windows 10+ (开发环境)

#### 运行时环境
- **Python**: 3.11+
- **Node.js**: 18.0+
- **MySQL**: 5.7+ / 8.0+
- **Redis**: 6.0+
- **Nginx**: 1.18+

#### 可选组件
- **Docker**: 20.10+
- **Docker Compose**: 2.0+
- **Kubernetes**: 1.24+
- **Elasticsearch**: 7.0+ (日志分析)
- **Prometheus**: 2.30+ (监控)
- **Grafana**: 8.0+ (可视化)

## 生产环境部署

### 1. 服务器准备

#### 系统初始化

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装基础工具
sudo apt install -y curl wget git vim htop tree

# 配置时区
sudo timedatectl set-timezone Asia/Shanghai

# 配置防火墙
sudo ufw enable
sudo ufw allow 22    # SSH
sudo ufw allow 80    # HTTP
sudo ufw allow 443   # HTTPS
sudo ufw allow 8000  # API
```

#### 创建部署用户

```bash
# 创建部署用户
sudo useradd -m -s /bin/bash deploy
sudo usermod -aG sudo deploy

# 配置SSH密钥
sudo mkdir -p /home/deploy/.ssh
sudo cp ~/.ssh/authorized_keys /home/deploy/.ssh/
sudo chown -R deploy:deploy /home/deploy/.ssh
sudo chmod 700 /home/deploy/.ssh
sudo chmod 600 /home/deploy/.ssh/authorized_keys
```

### 2. 数据库部署

#### MySQL 安装配置

```bash
# 安装MySQL
sudo apt install -y mysql-server

# 安全配置
sudo mysql_secure_installation

# 创建数据库和用户
sudo mysql -u root -p << EOF
CREATE DATABASE chatbot_prod CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'chatbot'@'localhost' IDENTIFIED BY 'your_secure_password';
GRANT ALL PRIVILEGES ON chatbot_prod.* TO 'chatbot'@'localhost';
FLUSH PRIVILEGES;
EOF
```

#### MySQL 优化配置

```ini
# /etc/mysql/mysql.conf.d/mysqld.cnf
[mysqld]
# 基础配置
port = 3306
bind-address = 127.0.0.1

# 性能优化
innodb_buffer_pool_size = 8G
innodb_log_file_size = 512M
innodb_flush_log_at_trx_commit = 2
innodb_flush_method = O_DIRECT

# 连接配置
max_connections = 1000
max_connect_errors = 100000

# 查询缓存
query_cache_type = 1
query_cache_size = 256M

# 慢查询日志
slow_query_log = 1
slow_query_log_file = /var/log/mysql/slow.log
long_query_time = 2

# 字符集
character-set-server = utf8mb4
collation-server = utf8mb4_unicode_ci
```

#### Redis 安装配置

```bash
# 安装Redis
sudo apt install -y redis-server

# 配置Redis
sudo vim /etc/redis/redis.conf
```

```ini
# Redis配置优化
bind 127.0.0.1
port 6379
requireauth your_redis_password

# 内存配置
maxmemory 4gb
maxmemory-policy allkeys-lru

# 持久化配置
save 900 1
save 300 10
save 60 10000

# 日志配置
loglevel notice
logfile /var/log/redis/redis-server.log
```

### 3. 后端部署

#### 代码部署

```bash
# 切换到部署用户
su - deploy

# 克隆代码
git clone <repository-url> /opt/chatbot
cd /opt/chatbot

# 安装Python环境
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.bashrc

# 创建虚拟环境
cd backend
uv venv --python 3.11
source .venv/bin/activate

# 安装依赖
uv pip install -e .
uv pip install -e ".[prod]"
```

#### 环境配置

```bash
# 创建生产环境配置
cp .env.example .env.prod
vim .env.prod
```

```env
# .env.prod
# 应用配置
ENVIRONMENT=production
DEBUG=False
SECRET_KEY=your_very_secure_secret_key_here
ALLOWED_HOSTS=your-domain.com,api.your-domain.com

# 数据库配置
DATABASE_URL=mysql+pymysql://chatbot:your_secure_password@localhost:3306/chatbot_prod
REDIS_URL=redis://:your_redis_password@localhost:6379/0

# AI配置
OPENAI_API_KEY=your_openai_api_key
OPENAI_BASE_URL=https://api.openai.com/v1

# 文件存储
UPLOAD_PATH=/opt/chatbot/uploads
STATIC_PATH=/opt/chatbot/static

# 日志配置
LOG_LEVEL=INFO
LOG_FILE=/var/log/chatbot/app.log

# 安全配置
CORS_ORIGINS=https://your-domain.com
CSRF_TRUSTED_ORIGINS=https://your-domain.com
```

#### 数据库初始化

```bash
# 运行数据库迁移
python scripts/init_db.py --env=prod
python scripts/seed_data.py --env=prod
```

#### Systemd 服务配置

```ini
# /etc/systemd/system/chatbot-api.service
[Unit]
Description=ChatBot API Service
After=network.target mysql.service redis.service
Requires=mysql.service redis.service

[Service]
Type=exec
User=deploy
Group=deploy
WorkingDirectory=/opt/chatbot/backend
Environment=PATH=/opt/chatbot/backend/.venv/bin
EnvironmentFile=/opt/chatbot/backend/.env.prod
ExecStart=/opt/chatbot/backend/.venv/bin/gunicorn app.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 127.0.0.1:8000 \
    --access-logfile /var/log/chatbot/access.log \
    --error-logfile /var/log/chatbot/error.log \
    --log-level info
ExecReload=/bin/kill -s HUP $MAINPID
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

```bash
# 启动服务
sudo systemctl daemon-reload
sudo systemctl enable chatbot-api
sudo systemctl start chatbot-api
sudo systemctl status chatbot-api
```

### 4. 前端部署

#### 构建前端

```bash
# 进入前端目录
cd /opt/chatbot/frontend

# 安装依赖
npm ci --production

# 构建生产版本
npm run build

# 复制构建文件
sudo mkdir -p /var/www/chatbot
sudo cp -r dist/* /var/www/chatbot/
sudo chown -R www-data:www-data /var/www/chatbot
```

#### Nginx 配置

```nginx
# /etc/nginx/sites-available/chatbot
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com www.your-domain.com;

    # SSL配置
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;

    # 安全头
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

    # 前端静态文件
    location / {
        root /var/www/chatbot;
        index index.html;
        try_files $uri $uri/ /index.html;
        
        # 缓存配置
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
    }

    # API代理
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket支持
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        
        # 超时配置
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # WebSocket专用路径
    location /ws/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # 文件上传大小限制
    client_max_body_size 100M;

    # 日志配置
    access_log /var/log/nginx/chatbot_access.log;
    error_log /var/log/nginx/chatbot_error.log;
}
```

```bash
# 启用站点
sudo ln -s /etc/nginx/sites-available/chatbot /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 5. SSL证书配置

#### Let's Encrypt 免费证书

```bash
# 安装Certbot
sudo apt install -y certbot python3-certbot-nginx

# 获取证书
sudo certbot --nginx -d your-domain.com -d www.your-domain.com

# 自动续期
sudo crontab -e
# 添加以下行
0 12 * * * /usr/bin/certbot renew --quiet
```

## Docker容器化部署

### 1. Dockerfile配置

#### 后端Dockerfile

```dockerfile
# backend/Dockerfile
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    default-libmysqlclient-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# 安装uv
RUN pip install uv

# 复制依赖文件
COPY pyproject.toml uv.lock ./

# 安装Python依赖
RUN uv venv && \
    . .venv/bin/activate && \
    uv pip install -e .

# 复制应用代码
COPY . .

# 创建非root用户
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# 暴露端口
EXPOSE 8000

# 启动命令
CMD [".venv/bin/gunicorn", "app.main:app", "--workers", "4", "--worker-class", "uvicorn.workers.UvicornWorker", "--host", "0.0.0.0", "--port", "8000"]
```

#### 前端Dockerfile

```dockerfile
# frontend/Dockerfile
FROM node:18-alpine AS builder

# 设置工作目录
WORKDIR /app

# 复制依赖文件
COPY package*.json ./

# 安装依赖
RUN npm ci --only=production

# 复制源代码
COPY . .

# 构建应用
RUN npm run build

# 生产阶段
FROM nginx:alpine

# 复制构建文件
COPY --from=builder /app/dist /usr/share/nginx/html

# 复制Nginx配置
COPY nginx.conf /etc/nginx/nginx.conf

# 暴露端口
EXPOSE 80

# 启动Nginx
CMD ["nginx", "-g", "daemon off;"]
```

### 2. Docker Compose配置

```yaml
# docker-compose.yml
version: '3.8'

services:
  # MySQL数据库
  mysql:
    image: mysql:8.0
    container_name: chatbot-mysql
    environment:
      MYSQL_ROOT_PASSWORD: ${MYSQL_ROOT_PASSWORD}
      MYSQL_DATABASE: ${MYSQL_DATABASE}
      MYSQL_USER: ${MYSQL_USER}
      MYSQL_PASSWORD: ${MYSQL_PASSWORD}
    volumes:
      - mysql_data:/var/lib/mysql
      - ./scripts/init.sql:/docker-entrypoint-initdb.d/init.sql
    ports:
      - "3306:3306"
    restart: unless-stopped
    networks:
      - chatbot-network

  # Redis缓存
  redis:
    image: redis:7-alpine
    container_name: chatbot-redis
    command: redis-server --requirepass ${REDIS_PASSWORD}
    volumes:
      - redis_data:/data
    ports:
      - "6379:6379"
    restart: unless-stopped
    networks:
      - chatbot-network

  # 后端API
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: chatbot-backend
    environment:
      - DATABASE_URL=mysql+pymysql://${MYSQL_USER}:${MYSQL_PASSWORD}@mysql:3306/${MYSQL_DATABASE}
      - REDIS_URL=redis://:${REDIS_PASSWORD}@redis:6379/0
      - SECRET_KEY=${SECRET_KEY}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    volumes:
      - ./uploads:/app/uploads
      - ./logs:/app/logs
    ports:
      - "8000:8000"
    depends_on:
      - mysql
      - redis
    restart: unless-stopped
    networks:
      - chatbot-network

  # 前端应用
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    container_name: chatbot-frontend
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - backend
    restart: unless-stopped
    networks:
      - chatbot-network

  # Nginx负载均衡器
  nginx:
    image: nginx:alpine
    container_name: chatbot-nginx
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      - backend
      - frontend
    restart: unless-stopped
    networks:
      - chatbot-network

volumes:
  mysql_data:
  redis_data:

networks:
  chatbot-network:
    driver: bridge
```

### 3. 环境变量配置

```env
# .env
# 数据库配置
MYSQL_ROOT_PASSWORD=your_root_password
MYSQL_DATABASE=chatbot_prod
MYSQL_USER=chatbot
MYSQL_PASSWORD=your_mysql_password

# Redis配置
REDIS_PASSWORD=your_redis_password

# 应用配置
SECRET_KEY=your_very_secure_secret_key
OPENAI_API_KEY=your_openai_api_key

# 域名配置
DOMAIN=your-domain.com
```

### 4. 部署命令

```bash
# 构建和启动服务
docker-compose up -d --build

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f backend

# 停止服务
docker-compose down

# 更新服务
docker-compose pull
docker-compose up -d
```

## 云平台部署

### AWS部署

#### 1. EC2实例配置

```bash
# 创建EC2实例
aws ec2 run-instances \
    --image-id ami-0c55b159cbfafe1d0 \
    --count 1 \
    --instance-type t3.large \
    --key-name your-key-pair \
    --security-group-ids sg-xxxxxxxxx \
    --subnet-id subnet-xxxxxxxxx
```

#### 2. RDS数据库配置

```bash
# 创建RDS实例
aws rds create-db-instance \
    --db-instance-identifier chatbot-prod \
    --db-instance-class db.t3.micro \
    --engine mysql \
    --master-username admin \
    --master-user-password your_password \
    --allocated-storage 20 \
    --vpc-security-group-ids sg-xxxxxxxxx
```

#### 3. ElastiCache Redis配置

```bash
# 创建Redis集群
aws elasticache create-cache-cluster \
    --cache-cluster-id chatbot-redis \
    --cache-node-type cache.t3.micro \
    --engine redis \
    --num-cache-nodes 1
```

### 阿里云部署

#### 1. ECS实例配置

```bash
# 使用阿里云CLI创建ECS实例
aliyun ecs CreateInstance \
    --RegionId cn-hangzhou \
    --ImageId ubuntu_20_04_x64_20G_alibase_20210420.vhd \
    --InstanceType ecs.c6.large \
    --SecurityGroupId sg-xxxxxxxxx \
    --VSwitchId vsw-xxxxxxxxx
```

#### 2. RDS数据库配置

```bash
# 创建RDS实例
aliyun rds CreateDBInstance \
    --RegionId cn-hangzhou \
    --Engine MySQL \
    --EngineVersion 8.0 \
    --DBInstanceClass mysql.n2.medium.1 \
    --DBInstanceStorage 20
```

## 监控和日志

### 1. 应用监控

#### Prometheus配置

```yaml
# prometheus.yml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

rule_files:
  - "rules/*.yml"

scrape_configs:
  - job_name: 'chatbot-api'
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: '/metrics'
    scrape_interval: 5s

  - job_name: 'mysql'
    static_configs:
      - targets: ['localhost:9104']

  - job_name: 'redis'
    static_configs:
      - targets: ['localhost:9121']

  - job_name: 'nginx'
    static_configs:
      - targets: ['localhost:9113']

alerting:
  alertmanagers:
    - static_configs:
        - targets:
          - alertmanager:9093
```

#### Grafana仪表盘

```json
{
  "dashboard": {
    "title": "ChatBot System Monitoring",
    "panels": [
      {
        "title": "API Response Time",
        "type": "graph",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))",
            "legendFormat": "95th percentile"
          }
        ]
      },
      {
        "title": "Request Rate",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(http_requests_total[5m])",
            "legendFormat": "Requests/sec"
          }
        ]
      },
      {
        "title": "Error Rate",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(http_requests_total{status=~\"5..\"}[5m])",
            "legendFormat": "5xx errors/sec"
          }
        ]
      }
    ]
  }
}
```

### 2. 日志管理

#### ELK Stack配置

```yaml
# docker-compose.elk.yml
version: '3.8'

services:
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:7.15.0
    container_name: elasticsearch
    environment:
      - discovery.type=single-node
      - "ES_JAVA_OPTS=-Xms512m -Xmx512m"
    volumes:
      - elasticsearch_data:/usr/share/elasticsearch/data
    ports:
      - "9200:9200"

  logstash:
    image: docker.elastic.co/logstash/logstash:7.15.0
    container_name: logstash
    volumes:
      - ./logstash/config:/usr/share/logstash/pipeline
    ports:
      - "5044:5044"
    depends_on:
      - elasticsearch

  kibana:
    image: docker.elastic.co/kibana/kibana:7.15.0
    container_name: kibana
    environment:
      - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
    ports:
      - "5601:5601"
    depends_on:
      - elasticsearch

volumes:
  elasticsearch_data:
```

#### Logstash配置

```ruby
# logstash/config/logstash.conf
input {
  beats {
    port => 5044
  }
}

filter {
  if [fields][service] == "chatbot-api" {
    grok {
      match => { "message" => "%{TIMESTAMP_ISO8601:timestamp} %{LOGLEVEL:level} %{GREEDYDATA:message}" }
    }
    
    date {
      match => [ "timestamp", "ISO8601" ]
    }
  }
}

output {
  elasticsearch {
    hosts => ["elasticsearch:9200"]
    index => "chatbot-logs-%{+YYYY.MM.dd}"
  }
}
```

### 3. 告警配置

#### AlertManager配置

```yaml
# alertmanager.yml
global:
  smtp_smarthost: 'smtp.gmail.com:587'
  smtp_from: 'alerts@your-domain.com'
  smtp_auth_username: 'alerts@your-domain.com'
  smtp_auth_password: 'your_email_password'

route:
  group_by: ['alertname']
  group_wait: 10s
  group_interval: 10s
  repeat_interval: 1h
  receiver: 'web.hook'

receivers:
  - name: 'web.hook'
    email_configs:
      - to: 'admin@your-domain.com'
        subject: 'ChatBot Alert: {{ .GroupLabels.alertname }}'
        body: |
          {{ range .Alerts }}
          Alert: {{ .Annotations.summary }}
          Description: {{ .Annotations.description }}
          {{ end }}
    webhook_configs:
      - url: 'http://your-webhook-url'
```

#### 告警规则

```yaml
# rules/alerts.yml
groups:
  - name: chatbot.rules
    rules:
      - alert: HighErrorRate
        expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.1
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "High error rate detected"
          description: "Error rate is {{ $value }} errors per second"

      - alert: HighResponseTime
        expr: histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m])) > 1
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High response time detected"
          description: "95th percentile response time is {{ $value }} seconds"

      - alert: DatabaseConnectionFailure
        expr: mysql_up == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Database connection failure"
          description: "MySQL database is not responding"

      - alert: RedisConnectionFailure
        expr: redis_up == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Redis connection failure"
          description: "Redis cache is not responding"
```

## 备份和恢复

### 1. 数据库备份

#### 自动备份脚本

```bash
#!/bin/bash
# scripts/backup_mysql.sh

# 配置变量
DB_HOST="localhost"
DB_USER="chatbot"
DB_PASS="your_password"
DB_NAME="chatbot_prod"
BACKUP_DIR="/opt/backups/mysql"
DATE=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="${BACKUP_DIR}/chatbot_${DATE}.sql"
RETENTION_DAYS=7

# 创建备份目录
mkdir -p $BACKUP_DIR

# 执行备份
mysqldump -h $DB_HOST -u $DB_USER -p$DB_PASS \
    --single-transaction \
    --routines \
    --triggers \
    $DB_NAME > $BACKUP_FILE

# 压缩备份文件
gzip $BACKUP_FILE

# 删除过期备份
find $BACKUP_DIR -name "chatbot_*.sql.gz" -mtime +$RETENTION_DAYS -delete

# 上传到云存储（可选）
# aws s3 cp ${BACKUP_FILE}.gz s3://your-backup-bucket/mysql/

echo "Backup completed: ${BACKUP_FILE}.gz"
```

#### 定时备份

```bash
# 添加到crontab
crontab -e

# 每天凌晨2点执行备份
0 2 * * * /opt/chatbot/scripts/backup_mysql.sh

# 每周日凌晨3点执行完整备份
0 3 * * 0 /opt/chatbot/scripts/backup_full.sh
```

### 2. 数据恢复

#### 恢复脚本

```bash
#!/bin/bash
# scripts/restore_mysql.sh

if [ $# -ne 1 ]; then
    echo "Usage: $0 <backup_file>"
    exit 1
fi

BACKUP_FILE=$1
DB_HOST="localhost"
DB_USER="chatbot"
DB_PASS="your_password"
DB_NAME="chatbot_prod"

# 检查备份文件是否存在
if [ ! -f "$BACKUP_FILE" ]; then
    echo "Backup file not found: $BACKUP_FILE"
    exit 1
fi

# 停止应用服务
sudo systemctl stop chatbot-api

# 创建恢复前备份
echo "Creating pre-restore backup..."
mysqldump -h $DB_HOST -u $DB_USER -p$DB_PASS $DB_NAME > "/tmp/pre_restore_$(date +%Y%m%d_%H%M%S).sql"

# 恢复数据库
echo "Restoring database from $BACKUP_FILE..."
if [[ $BACKUP_FILE == *.gz ]]; then
    gunzip -c $BACKUP_FILE | mysql -h $DB_HOST -u $DB_USER -p$DB_PASS $DB_NAME
else
    mysql -h $DB_HOST -u $DB_USER -p$DB_PASS $DB_NAME < $BACKUP_FILE
fi

# 启动应用服务
sudo systemctl start chatbot-api

echo "Database restore completed"
```

### 3. 文件备份

#### 应用文件备份

```bash
#!/bin/bash
# scripts/backup_files.sh

APP_DIR="/opt/chatbot"
UPLOAD_DIR="/opt/chatbot/uploads"
BACKUP_DIR="/opt/backups/files"
DATE=$(date +"%Y%m%d_%H%M%S")

# 创建备份目录
mkdir -p $BACKUP_DIR

# 备份上传文件
tar -czf "${BACKUP_DIR}/uploads_${DATE}.tar.gz" -C $UPLOAD_DIR .

# 备份配置文件
tar -czf "${BACKUP_DIR}/config_${DATE}.tar.gz" \
    $APP_DIR/.env.prod \
    /etc/nginx/sites-available/chatbot \
    /etc/systemd/system/chatbot-api.service

# 清理过期备份
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete

echo "File backup completed"
```

## 性能优化

### 1. 数据库优化

#### MySQL性能调优

```sql
-- 查看慢查询
SELECT * FROM mysql.slow_log ORDER BY start_time DESC LIMIT 10;

-- 分析查询性能
EXPLAIN SELECT * FROM conversations WHERE tenant_id = 1 ORDER BY created_at DESC LIMIT 20;

-- 创建复合索引
CREATE INDEX idx_conversations_tenant_created ON conversations(tenant_id, created_at);
CREATE INDEX idx_messages_conversation_created ON messages(conversation_id, created_at);

-- 优化表结构
ALTER TABLE messages ADD INDEX idx_content_fulltext (content);
```

#### 连接池配置

```python
# backend/app/core/database.py
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=30,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=False
)
```

### 2. 缓存优化

#### Redis缓存策略

```python
# backend/app/services/cache.py
import redis
import json
from typing import Any, Optional

class CacheService:
    def __init__(self, redis_url: str):
        self.redis = redis.from_url(redis_url)
    
    async def get(self, key: str) -> Optional[Any]:
        """获取缓存"""
        value = await self.redis.get(key)
        if value:
            return json.loads(value)
        return None
    
    async def set(self, key: str, value: Any, expire: int = 3600) -> bool:
        """设置缓存"""
        return await self.redis.setex(
            key, 
            expire, 
            json.dumps(value, default=str)
        )
    
    async def delete(self, key: str) -> bool:
        """删除缓存"""
        return await self.redis.delete(key)
    
    async def get_or_set(self, key: str, func, expire: int = 3600) -> Any:
        """获取缓存或设置"""
        value = await self.get(key)
        if value is None:
            value = await func()
            await self.set(key, value, expire)
        return value
```

### 3. 应用优化

#### 异步处理

```python
# backend/app/services/async_tasks.py
from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "chatbot",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

@celery_app.task
def process_knowledge_base(file_path: str, tenant_id: int):
    """异步处理知识库文件"""
    # 处理文件上传和向量化
    pass

@celery_app.task
def send_notification(user_id: int, message: str):
    """异步发送通知"""
    # 发送邮件或短信通知
    pass

@celery_app.task
def generate_report(tenant_id: int, start_date: str, end_date: str):
    """异步生成报表"""
    # 生成数据报表
    pass
```

#### API限流

```python
# backend/app/middleware/rate_limit.py
from fastapi import Request, HTTPException
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)

@limiter.limit("100/minute")
async def api_endpoint(request: Request):
    """API端点限流"""
    pass

# 自定义限流处理
def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    response = JSONResponse(
        status_code=429,
        content={"detail": f"Rate limit exceeded: {exc.detail}"}
    )
    response = request.app.state.limiter._inject_headers(
        response, request.state.view_rate_limit
    )
    return response
```

## 安全配置

### 1. 网络安全

#### 防火墙配置

```bash
# UFW防火墙配置
sudo ufw --force reset
sudo ufw default deny incoming
sudo ufw default allow outgoing

# 允许SSH
sudo ufw allow 22/tcp

# 允许HTTP/HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# 允许内网访问数据库
sudo ufw allow from 10.0.0.0/8 to any port 3306
sudo ufw allow from 172.16.0.0/12 to any port 3306
sudo ufw allow from 192.168.0.0/16 to any port 3306

# 启用防火墙
sudo ufw --force enable
```

#### Fail2Ban配置

```ini
# /etc/fail2ban/jail.local
[DEFAULT]
bantime = 3600
findtime = 600
maxretry = 5

[sshd]
enabled = true
port = ssh
logpath = /var/log/auth.log
maxretry = 3

[nginx-http-auth]
enabled = true
filter = nginx-http-auth
logpath = /var/log/nginx/error.log
maxretry = 3

[nginx-limit-req]
enabled = true
filter = nginx-limit-req
logpath = /var/log/nginx/error.log
maxretry = 10
```

### 2. 应用安全

#### 安全中间件

```python
# backend/app/middleware/security.py
from fastapi import Request, Response
from fastapi.middleware.base import BaseHTTPMiddleware
import secrets
import hashlib

class SecurityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # 生成CSP nonce
        nonce = secrets.token_urlsafe(16)
        request.state.csp_nonce = nonce
        
        response = await call_next(request)
        
        # 设置安全头
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Content-Security-Policy"] = f"default-src 'self'; script-src 'self' 'nonce-{nonce}'; style-src 'self' 'unsafe-inline'"
        
        return response
```

#### 输入验证

```python
# backend/app/utils/validation.py
import re
from typing import Optional
from fastapi import HTTPException

def validate_email(email: str) -> bool:
    """验证邮箱格式"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def sanitize_input(text: str) -> str:
    """清理用户输入"""
    # 移除潜在的XSS攻击代码
    text = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r'javascript:', '', text, flags=re.IGNORECASE)
    text = re.sub(r'on\w+\s*=', '', text, flags=re.IGNORECASE)
    return text.strip()

def validate_file_upload(filename: str, content_type: str) -> bool:
    """验证文件上传"""
    allowed_extensions = {'.txt', '.pdf', '.doc', '.docx', '.md'}
    allowed_types = {'text/plain', 'application/pdf', 'application/msword'}
    
    ext = os.path.splitext(filename)[1].lower()
    return ext in allowed_extensions and content_type in allowed_types
```

### 3. 数据加密

#### 敏感数据加密

```python
# backend/app/utils/encryption.py
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import os

class EncryptionService:
    def __init__(self, password: str):
        self.password = password.encode()
        self.salt = os.urandom(16)
        
    def _get_key(self) -> bytes:
        """生成加密密钥"""
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=self.salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(self.password))
        return key
    
    def encrypt(self, data: str) -> str:
        """加密数据"""
        f = Fernet(self._get_key())
        encrypted_data = f.encrypt(data.encode())
        return base64.urlsafe_b64encode(self.salt + encrypted_data).decode()
    
    def decrypt(self, encrypted_data: str) -> str:
        """解密数据"""
        data = base64.urlsafe_b64decode(encrypted_data.encode())
        self.salt = data[:16]
        encrypted_data = data[16:]
        
        f = Fernet(self._get_key())
        decrypted_data = f.decrypt(encrypted_data)
        return decrypted_data.decode()
```

## 故障排除

### 1. 常见问题

#### 数据库连接问题

```bash
# 检查MySQL服务状态
sudo systemctl status mysql

# 检查MySQL连接
mysql -u chatbot -p -h localhost -e "SELECT 1;"

# 查看MySQL错误日志
sudo tail -f /var/log/mysql/error.log

# 检查连接数
mysql -u root -p -e "SHOW PROCESSLIST;"
```

#### Redis连接问题

```bash
# 检查Redis服务状态
sudo systemctl status redis

# 测试Redis连接
redis-cli ping

# 查看Redis日志
sudo tail -f /var/log/redis/redis-server.log

# 检查Redis内存使用
redis-cli info memory
```

#### 应用服务问题

```bash
# 检查应用服务状态
sudo systemctl status chatbot-api

# 查看应用日志
sudo journalctl -u chatbot-api -f

# 检查端口占用
sudo netstat -tlnp | grep :8000

# 检查进程
ps aux | grep gunicorn
```

### 2. 性能问题诊断

#### 系统资源监控

```bash
# 检查CPU使用率
top -p $(pgrep -d',' gunicorn)

# 检查内存使用
free -h
ps aux --sort=-%mem | head

# 检查磁盘使用
df -h
du -sh /opt/chatbot/*

# 检查网络连接
ss -tuln
netstat -i
```

#### 应用性能分析

```python
# backend/app/utils/profiler.py
import cProfile
import pstats
from functools import wraps
import time

def profile_function(func):
    """函数性能分析装饰器"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        pr = cProfile.Profile()
        pr.enable()
        
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        
        pr.disable()
        
        # 输出性能统计
        stats = pstats.Stats(pr)
        stats.sort_stats('cumulative')
        stats.print_stats(10)
        
        print(f"Function {func.__name__} took {end_time - start_time:.4f} seconds")
        
        return result
    return wrapper
```

### 3. 日志分析

#### 日志分析脚本

```bash
#!/bin/bash
# scripts/analyze_logs.sh

LOG_FILE="/var/log/chatbot/app.log"
ERROR_LOG="/var/log/nginx/chatbot_error.log"
ACCESS_LOG="/var/log/nginx/chatbot_access.log"

echo "=== Application Errors (Last 24 hours) ==="
grep "ERROR" $LOG_FILE | grep "$(date -d '1 day ago' '+%Y-%m-%d')\|$(date '+%Y-%m-%d')" | tail -20

echo "\n=== Top 10 Error URLs ==="
grep "" $ERROR_LOG | awk '{print $7}' | sort | uniq -c | sort -nr | head -10

echo "\n=== Top 10 IP Addresses ==="
awk '{print $1}' $ACCESS_LOG | sort | uniq -c | sort -nr | head -10

echo "\n=== Response Time Analysis ==="
awk '{print $NF}' $ACCESS_LOG | grep -E '^[0-9]+\.[0-9]+$' | sort -n | tail -20

echo "\n=== Status Code Distribution ==="
awk '{print $9}' $ACCESS_LOG | sort | uniq -c | sort -nr
```

## 运维脚本

### 1. 部署脚本

```bash
#!/bin/bash
# scripts/deploy.sh

set -e

# 配置变量
APP_DIR="/opt/chatbot"
BACKUP_DIR="/opt/backups"
GIT_REPO="https://github.com/your-username/chatbot.git"
BRANCH="main"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')] $1${NC}"
}

warn() {
    echo -e "${YELLOW}[$(date +'%Y-%m-%d %H:%M:%S')] WARNING: $1${NC}"
}

error() {
    echo -e "${RED}[$(date +'%Y-%m-%d %H:%M:%S')] ERROR: $1${NC}"
    exit 1
}

# 检查权限
if [ "$EUID" -eq 0 ]; then
    error "Please do not run this script as root"
fi

# 创建备份
log "Creating backup..."
mkdir -p $BACKUP_DIR
cp -r $APP_DIR "${BACKUP_DIR}/chatbot_$(date +%Y%m%d_%H%M%S)"

# 停止服务
log "Stopping services..."
sudo systemctl stop chatbot-api
sudo systemctl stop nginx

# 更新代码
log "Updating code..."
cd $APP_DIR
git fetch origin
git checkout $BRANCH
git pull origin $BRANCH

# 更新后端依赖
log "Updating backend dependencies..."
cd backend
source .venv/bin/activate
uv pip install -e .

# 运行数据库迁移
log "Running database migrations..."
python scripts/migrate_db.py

# 构建前端
log "Building frontend..."
cd ../frontend
npm ci --production
npm run build

# 更新静态文件
log "Updating static files..."
sudo rm -rf /var/www/chatbot/*
sudo cp -r dist/* /var/www/chatbot/
sudo chown -R www-data:www-data /var/www/chatbot

# 重启服务
log "Starting services..."
sudo systemctl start chatbot-api
sudo systemctl start nginx

# 健康检查
log "Performing health check..."
sleep 10

if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    log "Deployment successful!"
else
    error "Health check failed! Rolling back..."
    # 这里可以添加回滚逻辑
fi

log "Deployment completed successfully!"
```

### 2. 监控脚本

```bash
#!/bin/bash
# scripts/health_check.sh

# 配置
API_URL="http://localhost:8000"
DB_HOST="localhost"
DB_USER="chatbot"
DB_PASS="your_password"
DB_NAME="chatbot_prod"
REDIS_HOST="localhost"
REDIS_PORT="6379"
ALERT_EMAIL="admin@your-domain.com"

# 检查API健康状态
check_api() {
    if curl -f "$API_URL/health" > /dev/null 2>&1; then
        echo "API: OK"
        return 0
    else
        echo "API: FAILED"
        return 1
    fi
}

# 检查数据库连接
check_database() {
    if mysql -h $DB_HOST -u $DB_USER -p$DB_PASS -e "SELECT 1" $DB_NAME > /dev/null 2>&1; then
        echo "Database: OK"
        return 0
    else
        echo "Database: FAILED"
        return 1
    fi
}

# 检查Redis连接
check_redis() {
    if redis-cli -h $REDIS_HOST -p $REDIS_PORT ping > /dev/null 2>&1; then
        echo "Redis: OK"
        return 0
    else
        echo "Redis: FAILED"
        return 1
    fi
}

# 检查磁盘空间
check_disk_space() {
    USAGE=$(df / | awk 'NR==2 {print $5}' | sed 's/%//')
    if [ $USAGE -lt 80 ]; then
        echo "Disk Space: OK ($USAGE%)"
        return 0
    else
        echo "Disk Space: WARNING ($USAGE%)"
        return 1
    fi
}

# 发送告警邮件
send_alert() {
    local message="$1"
    echo "$message" | mail -s "ChatBot System Alert" $ALERT_EMAIL
}

# 主检查逻辑
main() {
    local failed_checks=()
    
    echo "=== Health Check Report $(date) ==="
    
    check_api || failed_checks+=("API")
    check_database || failed_checks+=("Database")
    check_redis || failed_checks+=("Redis")
    check_disk_space || failed_checks+=("Disk Space")
    
    if [ ${#failed_checks[@]} -eq 0 ]; then
        echo "All checks passed!"
        exit 0
    else
        local alert_message="Health check failed for: ${failed_checks[*]}"
        echo "$alert_message"
        send_alert "$alert_message"
        exit 1
    fi
}

# 运行检查
main
```

### 3. 清理脚本

```bash
#!/bin/bash
# scripts/cleanup.sh

# 清理日志文件
cleanup_logs() {
    echo "Cleaning up log files..."
    
    # 压缩30天前的日志
    find /var/log/chatbot -name "*.log" -mtime +30 -exec gzip {} \;
    
    # 删除90天前的压缩日志
    find /var/log/chatbot -name "*.log.gz" -mtime +90 -delete
    
    # 清理Nginx日志
    find /var/log/nginx -name "chatbot_*.log" -mtime +30 -exec gzip {} \;
    find /var/log/nginx -name "chatbot_*.log.gz" -mtime +90 -delete
}

# 清理临时文件
cleanup_temp() {
    echo "Cleaning up temporary files..."
    
    # 清理上传临时文件
    find /tmp -name "upload_*" -mtime +1 -delete
    
    # 清理缓存文件
    find /opt/chatbot/cache -name "*.cache" -mtime +7 -delete
}

# 清理数据库
cleanup_database() {
    echo "Cleaning up database..."
    
    # 清理过期会话
    mysql -u chatbot -p$DB_PASS chatbot_prod << EOF
DELETE FROM sessions WHERE expires_at < NOW() - INTERVAL 30 DAY;
DELETE FROM temp_uploads WHERE created_at < NOW() - INTERVAL 7 DAY;
OPTIMIZE TABLE conversations, messages, sessions;
EOF
}

# 主函数
main() {
    cleanup_logs
    cleanup_temp
    cleanup_database
    echo "Cleanup completed!"
}

main
```

### 4. 备份脚本

```bash
#!/bin/bash
# scripts/backup_full.sh

set -e

# 配置
BACKUP_DIR="/opt/backups"
S3_BUCKET="your-backup-bucket"
RETENTION_DAYS=30
DATE=$(date +"%Y%m%d_%H%M%S")

# 创建备份目录
mkdir -p "$BACKUP_DIR/$DATE"

# 备份数据库
echo "Backing up database..."
mysqldump -u chatbot -p$DB_PASS \
    --single-transaction \
    --routines \
    --triggers \
    chatbot_prod > "$BACKUP_DIR/$DATE/database.sql"

# 备份Redis
echo "Backing up Redis..."
redis-cli --rdb "$BACKUP_DIR/$DATE/redis.rdb"

# 备份应用文件
echo "Backing up application files..."
tar -czf "$BACKUP_DIR/$DATE/application.tar.gz" \
    --exclude='.venv' \
    --exclude='node_modules' \
    --exclude='*.log' \
    /opt/chatbot

# 备份配置文件
echo "Backing up configuration files..."
tar -czf "$BACKUP_DIR/$DATE/config.tar.gz" \
    /etc/nginx/sites-available/chatbot \
    /etc/systemd/system/chatbot-api.service \
    /opt/chatbot/backend/.env.prod

# 压缩整个备份
echo "Compressing backup..."
tar -czf "$BACKUP_DIR/full_backup_$DATE.tar.gz" -C "$BACKUP_DIR" "$DATE"
rm -rf "$BACKUP_DIR/$DATE"

# 上传到云存储
if command -v aws &> /dev/null; then
    echo "Uploading to S3..."
    aws s3 cp "$BACKUP_DIR/full_backup_$DATE.tar.gz" "s3://$S3_BUCKET/backups/"
fi

# 清理本地备份
find "$BACKUP_DIR" -name "full_backup_*.tar.gz" -mtime +$RETENTION_DAYS -delete

echo "Full backup completed: full_backup_$DATE.tar.gz"
```

## 升级和维护

### 1. 版本升级流程

#### 升级前检查

```bash
#!/bin/bash
# scripts/pre_upgrade_check.sh

echo "=== Pre-upgrade Check ==="

# 检查当前版本
echo "Current version:"
git describe --tags --always

# 检查系统资源
echo "\nSystem resources:"
free -h
df -h

# 检查服务状态
echo "\nService status:"
systemctl is-active chatbot-api
systemctl is-active mysql
systemctl is-active redis
systemctl is-active nginx

# 检查数据库连接
echo "\nDatabase check:"
mysql -u chatbot -p$DB_PASS -e "SELECT COUNT(*) as total_conversations FROM conversations;" chatbot_prod

# 检查备份
echo "\nRecent backups:"
ls -la /opt/backups/ | head -5

echo "\nPre-upgrade check completed!"
```

#### 升级脚本

```bash
#!/bin/bash
# scripts/upgrade.sh

set -e

VERSION="$1"
if [ -z "$VERSION" ]; then
    echo "Usage: $0 <version>"
    echo "Example: $0 v1.2.0"
    exit 1
fi

echo "=== Upgrading to version $VERSION ==="

# 运行升级前检查
./scripts/pre_upgrade_check.sh

# 创建升级备份
echo "Creating upgrade backup..."
./scripts/backup_full.sh

# 停止服务
echo "Stopping services..."
sudo systemctl stop chatbot-api

# 更新代码
echo "Updating code to $VERSION..."
git fetch --tags
git checkout "$VERSION"

# 更新依赖
echo "Updating dependencies..."
cd backend
source .venv/bin/activate
uv pip install -e .

cd ../frontend
npm ci --production

# 运行数据库迁移
echo "Running database migrations..."
cd ../backend
python scripts/migrate_db.py --version="$VERSION"

# 构建前端
echo "Building frontend..."
cd ../frontend
npm run build

# 更新静态文件
echo "Updating static files..."
sudo rm -rf /var/www/chatbot/*
sudo cp -r dist/* /var/www/chatbot/
sudo chown -R www-data:www-data /var/www/chatbot

# 重启服务
echo "Starting services..."
sudo systemctl start chatbot-api

# 验证升级
echo "Verifying upgrade..."
sleep 10
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "Upgrade to $VERSION completed successfully!"
else
    echo "Upgrade verification failed!"
    exit 1
fi
```

### 2. 数据库迁移

#### 迁移脚本模板

```python
# backend/scripts/migrations/migration_template.py
from sqlalchemy import text
from app.core.database import engine
import logging

logger = logging.getLogger(__name__)

def upgrade():
    """升级数据库结构"""
    with engine.connect() as conn:
        # 添加新列
        conn.execute(text("""
            ALTER TABLE conversations 
            ADD COLUMN ai_model VARCHAR(50) DEFAULT 'gpt-3.5-turbo'
        """))
        
        # 创建新表
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS ai_models (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                provider VARCHAR(50) NOT NULL,
                config JSON,
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
        """))
        
        # 创建索引
        conn.execute(text("""
            CREATE INDEX idx_conversations_ai_model 
            ON conversations(ai_model)
        """))
        
        conn.commit()
        logger.info("Migration completed successfully")

def downgrade():
    """回滚数据库结构"""
    with engine.connect() as conn:
        # 删除索引
        conn.execute(text("""
            DROP INDEX idx_conversations_ai_model ON conversations
        """))
        
        # 删除表
        conn.execute(text("DROP TABLE IF EXISTS ai_models"))
        
        # 删除列
        conn.execute(text("""
            ALTER TABLE conversations DROP COLUMN ai_model
        """))
        
        conn.commit()
        logger.info("Migration rollback completed")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "downgrade":
        downgrade()
    else:
        upgrade()
```

### 3. 性能调优

#### 系统调优脚本

```bash
#!/bin/bash
# scripts/optimize_system.sh

echo "=== System Optimization ==="

# 优化内核参数
echo "Optimizing kernel parameters..."
cat >> /etc/sysctl.conf << EOF
# 网络优化
net.core.rmem_max = 16777216
net.core.wmem_max = 16777216
net.ipv4.tcp_rmem = 4096 87380 16777216
net.ipv4.tcp_wmem = 4096 65536 16777216
net.ipv4.tcp_congestion_control = bbr

# 文件描述符限制
fs.file-max = 1000000

# 虚拟内存优化
vm.swappiness = 10
vm.dirty_ratio = 15
vm.dirty_background_ratio = 5
EOF

sysctl -p

# 优化文件描述符限制
echo "Optimizing file descriptor limits..."
cat >> /etc/security/limits.conf << EOF
* soft nofile 65536
* hard nofile 65536
* soft nproc 32768
* hard nproc 32768
EOF

# 优化MySQL
echo "Optimizing MySQL configuration..."
cp /etc/mysql/mysql.conf.d/mysqld.cnf /etc/mysql/mysql.conf.d/mysqld.cnf.backup

# 重启服务应用优化
echo "Restarting services..."
systemctl restart mysql
systemctl restart redis
systemctl restart chatbot-api
systemctl restart nginx

echo "System optimization completed!"
```

### 4. 监控告警

#### 自动化监控脚本

```bash
#!/bin/bash
# scripts/monitor.sh

# 配置
CHECK_INTERVAL=60  # 检查间隔（秒）
ALERT_THRESHOLD_CPU=80  # CPU使用率告警阈值
ALERT_THRESHOLD_MEM=80  # 内存使用率告警阈值
ALERT_THRESHOLD_DISK=85  # 磁盘使用率告警阈值

# 监控函数
monitor_system() {
    # CPU使用率
    CPU_USAGE=$(top -bn1 | grep "Cpu(s)" | awk '{print $2}' | sed 's/%us,//')
    
    # 内存使用率
    MEM_USAGE=$(free | grep Mem | awk '{printf "%.0f", $3/$2 * 100.0}')
    
    # 磁盘使用率
    DISK_USAGE=$(df / | awk 'NR==2 {print $5}' | sed 's/%//')
    
    # 检查阈值
    if (( $(echo "$CPU_USAGE > $ALERT_THRESHOLD_CPU" | bc -l) )); then
        send_alert "High CPU usage: ${CPU_USAGE}%"
    fi
    
    if [ $MEM_USAGE -gt $ALERT_THRESHOLD_MEM ]; then
        send_alert "High memory usage: ${MEM_USAGE}%"
    fi
    
    if [ $DISK_USAGE -gt $ALERT_THRESHOLD_DISK ]; then
        send_alert "High disk usage: ${DISK_USAGE}%"
    fi
    
    # 记录监控数据
    echo "$(date): CPU=${CPU_USAGE}% MEM=${MEM_USAGE}% DISK=${DISK_USAGE}%" >> /var/log/chatbot/monitor.log
}

# 发送告警
send_alert() {
    local message="$1"
    echo "ALERT: $message" | mail -s "ChatBot System Alert" admin@your-domain.com
    
    # 发送到Slack（可选）
    # curl -X POST -H 'Content-type: application/json' \
    #     --data "{\"text\":\"$message\"}" \
    #     YOUR_SLACK_WEBHOOK_URL
}

# 主循环
while true; do
    monitor_system
    sleep $CHECK_INTERVAL
done
```

## 总结

本文档提供了客服系统AI Agent的完整部署和运维指南，涵盖了：

1. **多种部署方式**: 从单机部署到云平台部署的完整方案
2. **安全配置**: 网络安全、应用安全和数据加密的最佳实践
3. **监控告警**: 全面的系统监控和自动化告警机制
4. **备份恢复**: 可靠的数据备份和快速恢复策略
5. **性能优化**: 系统和应用层面的性能调优方案
6. **故障排除**: 常见问题的诊断和解决方法
7. **运维自动化**: 完整的运维脚本和工具集
8. **升级维护**: 安全的版本升级和系统维护流程

通过遵循本文档的指导，可以确保客服系统AI Agent在生产环境中稳定、安全、高效地运行，为用户提供优质的服务体验。

### 运维最佳实践

1. **定期备份**: 每日自动备份，每周完整备份
2. **监控告警**: 24/7系统监控，及时响应告警
3. **安全更新**: 定期更新系统和依赖包
4. **性能调优**: 持续监控和优化系统性能
5. **文档维护**: 保持运维文档的及时更新
6. **团队培训**: 确保运维团队熟悉系统架构和操作流程
7. **应急预案**: 制定详细的故障应急处理预案
8. **容量规划**: 根据业务增长进行合理的容量规划

遵循这些最佳实践，可以最大化系统的可用性和可靠性，确保业务的持续稳定运行。