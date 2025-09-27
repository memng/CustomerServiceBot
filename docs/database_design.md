# 数据库架构设计文档

## 1. 数据库设计原则

### 1.1 设计原则
- **多租户隔离**: 通过tenant_id实现数据隔离
- **可扩展性**: 支持水平分库分表
- **一致性**: 保证数据的ACID特性
- **性能优化**: 合理的索引设计和查询优化
- **安全性**: 敏感数据加密存储

### 1.2 命名规范
- 表名：小写字母+下划线，复数形式
- 字段名：小写字母+下划线
- 索引名：idx_表名_字段名
- 外键名：fk_表名_字段名

### 1.3 数据类型规范
- 主键：BIGINT UNSIGNED AUTO_INCREMENT
- 时间：DATETIME，使用UTC时间
- 文本：VARCHAR(长度明确) 或 TEXT
- 状态：TINYINT 或 ENUM
- 金额：DECIMAL(10,2)

## 2. 核心表结构设计

### 2.1 租户管理表

#### tenants (租户表)
```sql
CREATE TABLE tenants (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL COMMENT '租户名称',
    code VARCHAR(50) NOT NULL UNIQUE COMMENT '租户代码',
    domain VARCHAR(100) COMMENT '自定义域名',
    logo_url VARCHAR(500) COMMENT 'Logo URL',
    contact_email VARCHAR(100) COMMENT '联系邮箱',
    contact_phone VARCHAR(20) COMMENT '联系电话',
    plan_type ENUM('basic', 'standard', 'premium', 'enterprise') DEFAULT 'basic' COMMENT '套餐类型',
    max_users INT DEFAULT 10 COMMENT '最大用户数',
    max_conversations INT DEFAULT 1000 COMMENT '最大对话数/月',
    status TINYINT DEFAULT 1 COMMENT '状态：0-禁用，1-启用',
    expired_at DATETIME COMMENT '到期时间',
    settings JSON COMMENT '租户配置',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_code (code),
    INDEX idx_status (status),
    INDEX idx_expired_at (expired_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='租户表';
```

#### tenant_features (租户功能表)
```sql
CREATE TABLE tenant_features (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    tenant_id BIGINT UNSIGNED NOT NULL,
    feature_code VARCHAR(50) NOT NULL COMMENT '功能代码',
    is_enabled TINYINT DEFAULT 1 COMMENT '是否启用',
    config JSON COMMENT '功能配置',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uk_tenant_feature (tenant_id, feature_code),
    FOREIGN KEY fk_tenant_features_tenant (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='租户功能配置表';
```

### 2.2 用户管理表

#### users (用户表)
```sql
CREATE TABLE users (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    tenant_id BIGINT UNSIGNED NOT NULL,
    username VARCHAR(50) NOT NULL COMMENT '用户名',
    email VARCHAR(100) NOT NULL COMMENT '邮箱',
    phone VARCHAR(20) COMMENT '手机号',
    password_hash VARCHAR(255) NOT NULL COMMENT '密码哈希',
    nickname VARCHAR(50) COMMENT '昵称',
    avatar_url VARCHAR(500) COMMENT '头像URL',
    role ENUM('admin', 'agent', 'user') DEFAULT 'user' COMMENT '角色',
    status TINYINT DEFAULT 1 COMMENT '状态：0-禁用，1-启用',
    last_login_at DATETIME COMMENT '最后登录时间',
    last_login_ip VARCHAR(45) COMMENT '最后登录IP',
    profile JSON COMMENT '用户画像',
    preferences JSON COMMENT '用户偏好设置',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uk_tenant_username (tenant_id, username),
    UNIQUE KEY uk_tenant_email (tenant_id, email),
    INDEX idx_tenant_id (tenant_id),
    INDEX idx_role (role),
    INDEX idx_status (status),
    FOREIGN KEY fk_users_tenant (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';
```

#### user_sessions (用户会话表)
```sql
CREATE TABLE user_sessions (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT UNSIGNED NOT NULL,
    session_token VARCHAR(255) NOT NULL UNIQUE,
    refresh_token VARCHAR(255) COMMENT '刷新令牌',
    device_info JSON COMMENT '设备信息',
    ip_address VARCHAR(45) COMMENT 'IP地址',
    user_agent TEXT COMMENT '用户代理',
    expires_at DATETIME NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_id (user_id),
    INDEX idx_session_token (session_token),
    INDEX idx_expires_at (expires_at),
    FOREIGN KEY fk_sessions_user (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户会话表';
```

### 2.3 对话管理表

#### conversations (对话表)
```sql
CREATE TABLE conversations (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    tenant_id BIGINT UNSIGNED NOT NULL,
    user_id BIGINT UNSIGNED COMMENT '用户ID（访客可为空）',
    session_id VARCHAR(100) NOT NULL COMMENT '会话ID',
    title VARCHAR(200) COMMENT '对话标题',
    status ENUM('active', 'closed', 'transferred') DEFAULT 'active' COMMENT '状态',
    channel ENUM('web', 'mobile', 'api', 'wechat') DEFAULT 'web' COMMENT '渠道',
    source_url VARCHAR(500) COMMENT '来源页面',
    user_info JSON COMMENT '访客信息',
    context JSON COMMENT '对话上下文',
    summary TEXT COMMENT '对话摘要',
    satisfaction_score TINYINT COMMENT '满意度评分(1-5)',
    tags JSON COMMENT '标签',
    assigned_agent_id BIGINT UNSIGNED COMMENT '分配的客服ID',
    transferred_at DATETIME COMMENT '转人工时间',
    closed_at DATETIME COMMENT '关闭时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_tenant_id (tenant_id),
    INDEX idx_user_id (user_id),
    INDEX idx_session_id (session_id),
    INDEX idx_status (status),
    INDEX idx_assigned_agent (assigned_agent_id),
    INDEX idx_created_at (created_at),
    FOREIGN KEY fk_conversations_tenant (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE,
    FOREIGN KEY fk_conversations_user (user_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY fk_conversations_agent (assigned_agent_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='对话表';
```

#### messages (消息表)
```sql
CREATE TABLE messages (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    conversation_id BIGINT UNSIGNED NOT NULL,
    sender_type ENUM('user', 'ai', 'agent') NOT NULL COMMENT '发送者类型',
    sender_id BIGINT UNSIGNED COMMENT '发送者ID',
    content TEXT NOT NULL COMMENT '消息内容',
    content_type ENUM('text', 'image', 'file', 'card', 'quick_reply') DEFAULT 'text' COMMENT '内容类型',
    metadata JSON COMMENT '消息元数据',
    intent VARCHAR(100) COMMENT '意图识别结果',
    confidence DECIMAL(3,2) COMMENT '置信度',
    is_sensitive TINYINT DEFAULT 0 COMMENT '是否敏感信息',
    parent_message_id BIGINT UNSIGNED COMMENT '父消息ID（回复关系）',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_conversation_id (conversation_id),
    INDEX idx_sender_type (sender_type),
    INDEX idx_sender_id (sender_id),
    INDEX idx_intent (intent),
    INDEX idx_created_at (created_at),
    FOREIGN KEY fk_messages_conversation (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE,
    FOREIGN KEY fk_messages_sender (sender_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY fk_messages_parent (parent_message_id) REFERENCES messages(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='消息表';
```

### 2.4 知识库管理表

#### knowledge_bases (知识库表)
```sql
CREATE TABLE knowledge_bases (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    tenant_id BIGINT UNSIGNED NOT NULL,
    name VARCHAR(100) NOT NULL COMMENT '知识库名称',
    description TEXT COMMENT '描述',
    type ENUM('faq', 'document', 'api', 'database') DEFAULT 'faq' COMMENT '类型',
    status TINYINT DEFAULT 1 COMMENT '状态：0-禁用，1-启用',
    config JSON COMMENT '配置信息',
    embedding_model VARCHAR(100) COMMENT '向量化模型',
    vector_dimension INT COMMENT '向量维度',
    created_by BIGINT UNSIGNED,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_tenant_id (tenant_id),
    INDEX idx_status (status),
    INDEX idx_type (type),
    FOREIGN KEY fk_kb_tenant (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE,
    FOREIGN KEY fk_kb_creator (created_by) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='知识库表';
```

#### documents (文档表)
```sql
CREATE TABLE documents (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    knowledge_base_id BIGINT UNSIGNED NOT NULL,
    title VARCHAR(200) NOT NULL COMMENT '文档标题',
    content LONGTEXT NOT NULL COMMENT '文档内容',
    content_type ENUM('text', 'markdown', 'html', 'pdf', 'word') DEFAULT 'text',
    file_url VARCHAR(500) COMMENT '文件URL',
    file_size BIGINT COMMENT '文件大小（字节）',
    tags JSON COMMENT '标签',
    metadata JSON COMMENT '元数据',
    status TINYINT DEFAULT 1 COMMENT '状态：0-禁用，1-启用',
    view_count INT DEFAULT 0 COMMENT '查看次数',
    use_count INT DEFAULT 0 COMMENT '使用次数',
    created_by BIGINT UNSIGNED,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_kb_id (knowledge_base_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at),
    FULLTEXT idx_content (title, content),
    FOREIGN KEY fk_docs_kb (knowledge_base_id) REFERENCES knowledge_bases(id) ON DELETE CASCADE,
    FOREIGN KEY fk_docs_creator (created_by) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文档表';
```

#### document_chunks (文档分块表)
```sql
CREATE TABLE document_chunks (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    document_id BIGINT UNSIGNED NOT NULL,
    chunk_index INT NOT NULL COMMENT '分块索引',
    content TEXT NOT NULL COMMENT '分块内容',
    content_hash VARCHAR(64) NOT NULL COMMENT '内容哈希',
    token_count INT COMMENT 'Token数量',
    embedding_vector JSON COMMENT '向量表示（临时存储）',
    vector_id VARCHAR(100) COMMENT '向量数据库ID',
    metadata JSON COMMENT '分块元数据',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_document_id (document_id),
    INDEX idx_chunk_index (chunk_index),
    INDEX idx_content_hash (content_hash),
    INDEX idx_vector_id (vector_id),
    FOREIGN KEY fk_chunks_document (document_id) REFERENCES documents(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文档分块表';
```

### 2.5 人工客服管理表

#### agents (客服表)
```sql
CREATE TABLE agents (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    tenant_id BIGINT UNSIGNED NOT NULL,
    user_id BIGINT UNSIGNED NOT NULL,
    agent_code VARCHAR(50) NOT NULL COMMENT '客服工号',
    department VARCHAR(100) COMMENT '部门',
    skills JSON COMMENT '技能标签',
    max_concurrent_chats INT DEFAULT 5 COMMENT '最大并发对话数',
    current_chat_count INT DEFAULT 0 COMMENT '当前对话数',
    status ENUM('online', 'busy', 'away', 'offline') DEFAULT 'offline' COMMENT '在线状态',
    auto_accept TINYINT DEFAULT 1 COMMENT '自动接受分配',
    priority_level TINYINT DEFAULT 1 COMMENT '优先级(1-5)',
    performance_score DECIMAL(3,2) COMMENT '绩效评分',
    last_active_at DATETIME COMMENT '最后活跃时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uk_tenant_agent_code (tenant_id, agent_code),
    INDEX idx_tenant_id (tenant_id),
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    INDEX idx_priority (priority_level),
    FOREIGN KEY fk_agents_tenant (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE,
    FOREIGN KEY fk_agents_user (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='客服表';
```

#### tickets (工单表)
```sql
CREATE TABLE tickets (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    tenant_id BIGINT UNSIGNED NOT NULL,
    conversation_id BIGINT UNSIGNED NOT NULL,
    ticket_no VARCHAR(50) NOT NULL UNIQUE COMMENT '工单号',
    title VARCHAR(200) NOT NULL COMMENT '工单标题',
    description TEXT COMMENT '问题描述',
    category VARCHAR(100) COMMENT '问题分类',
    priority ENUM('low', 'normal', 'high', 'urgent') DEFAULT 'normal' COMMENT '优先级',
    status ENUM('open', 'in_progress', 'resolved', 'closed') DEFAULT 'open' COMMENT '状态',
    assigned_agent_id BIGINT UNSIGNED COMMENT '分配客服ID',
    created_by BIGINT UNSIGNED COMMENT '创建人ID',
    resolved_by BIGINT UNSIGNED COMMENT '解决人ID',
    resolution TEXT COMMENT '解决方案',
    resolved_at DATETIME COMMENT '解决时间',
    closed_at DATETIME COMMENT '关闭时间',
    tags JSON COMMENT '标签',
    attachments JSON COMMENT '附件',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_tenant_id (tenant_id),
    INDEX idx_conversation_id (conversation_id),
    INDEX idx_ticket_no (ticket_no),
    INDEX idx_status (status),
    INDEX idx_priority (priority),
    INDEX idx_assigned_agent (assigned_agent_id),
    INDEX idx_created_at (created_at),
    FOREIGN KEY fk_tickets_tenant (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE,
    FOREIGN KEY fk_tickets_conversation (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE,
    FOREIGN KEY fk_tickets_agent (assigned_agent_id) REFERENCES agents(id) ON DELETE SET NULL,
    FOREIGN KEY fk_tickets_creator (created_by) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY fk_tickets_resolver (resolved_by) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='工单表';
```

### 2.6 系统配置表

#### system_configs (系统配置表)
```sql
CREATE TABLE system_configs (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    tenant_id BIGINT UNSIGNED COMMENT '租户ID（NULL表示全局配置）',
    config_key VARCHAR(100) NOT NULL COMMENT '配置键',
    config_value TEXT COMMENT '配置值',
    config_type ENUM('string', 'number', 'boolean', 'json') DEFAULT 'string' COMMENT '配置类型',
    description VARCHAR(500) COMMENT '配置描述',
    is_encrypted TINYINT DEFAULT 0 COMMENT '是否加密',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uk_tenant_config_key (tenant_id, config_key),
    INDEX idx_tenant_id (tenant_id),
    INDEX idx_config_key (config_key),
    FOREIGN KEY fk_configs_tenant (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统配置表';
```

#### audit_logs (审计日志表)
```sql
CREATE TABLE audit_logs (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    tenant_id BIGINT UNSIGNED,
    user_id BIGINT UNSIGNED,
    action VARCHAR(100) NOT NULL COMMENT '操作动作',
    resource_type VARCHAR(50) COMMENT '资源类型',
    resource_id BIGINT UNSIGNED COMMENT '资源ID',
    old_values JSON COMMENT '修改前的值',
    new_values JSON COMMENT '修改后的值',
    ip_address VARCHAR(45) COMMENT 'IP地址',
    user_agent TEXT COMMENT '用户代理',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_tenant_id (tenant_id),
    INDEX idx_user_id (user_id),
    INDEX idx_action (action),
    INDEX idx_resource (resource_type, resource_id),
    INDEX idx_created_at (created_at),
    FOREIGN KEY fk_audit_tenant (tenant_id) REFERENCES tenants(id) ON DELETE CASCADE,
    FOREIGN KEY fk_audit_user (user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='审计日志表';
```

## 3. 索引优化策略

### 3.1 主要索引
- **主键索引**: 所有表的id字段
- **唯一索引**: 租户代码、用户名+租户ID、邮箱+租户ID等
- **复合索引**: tenant_id + 其他常用查询字段
- **时间索引**: created_at, updated_at等时间字段
- **状态索引**: status等枚举字段

### 3.2 查询优化
- 避免SELECT *，只查询需要的字段
- 合理使用LIMIT分页
- 使用EXPLAIN分析查询计划
- 定期分析表统计信息

## 4. 分库分表策略

### 4.1 垂直分库
- **用户库**: 用户、租户相关表
- **对话库**: 对话、消息相关表
- **知识库**: 知识库、文档相关表
- **系统库**: 配置、日志相关表

### 4.2 水平分表
- **按租户分表**: 大租户独立表
- **按时间分表**: 历史数据按月分表
- **按哈希分表**: 消息表按conversation_id哈希

## 5. 数据备份策略

### 5.1 备份方案
- **全量备份**: 每日凌晨全量备份
- **增量备份**: 每小时增量备份
- **binlog备份**: 实时binlog备份
- **跨地域备份**: 异地容灾备份

### 5.2 恢复策略
- **点对点恢复**: 基于binlog的精确时间点恢复
- **表级恢复**: 单表数据恢复
- **库级恢复**: 整库恢复

## 6. 监控告警

### 6.1 性能监控
- 慢查询监控
- 连接数监控
- 磁盘空间监控
- 主从延迟监控

### 6.2 业务监控
- 数据增长趋势
- 热点数据分析
- 异常数据检测

## 7. 安全策略

### 7.1 访问控制
- 数据库用户权限最小化
- 应用层数据访问控制
- 敏感数据加密存储

### 7.2 数据脱敏
- 开发环境数据脱敏
- 日志敏感信息过滤
- 备份数据加密

## 8. 初始化脚本

### 8.1 数据库初始化
```sql
-- 创建数据库
CREATE DATABASE chatbot_saas DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 创建应用用户
CREATE USER 'chatbot_app'@'%' IDENTIFIED BY 'your_password';
GRANT SELECT, INSERT, UPDATE, DELETE ON chatbot_saas.* TO 'chatbot_app'@'%';
FLUSH PRIVILEGES;
```

### 8.2 基础数据初始化
```sql
-- 插入系统管理员租户
INSERT INTO tenants (name, code, plan_type, status) VALUES 
('系统管理', 'system', 'enterprise', 1);

-- 插入默认系统配置
INSERT INTO system_configs (config_key, config_value, config_type, description) VALUES 
('ai_model_name', 'gpt-3.5-turbo', 'string', 'AI模型名称'),
('max_conversation_length', '50', 'number', '最大对话轮数'),
('enable_human_transfer', 'true', 'boolean', '是否启用人工转接');
```