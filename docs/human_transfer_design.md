# 人工转接功能架构设计文档

## 1. 功能概述

### 1.1 设计目标
人工转接功能是客服系统的核心功能之一，旨在在AI无法满足用户需求时，将对话无缝转接给人工客服，确保用户问题得到及时有效的解决。

### 1.2 核心功能
- **智能转接判断**: AI自动识别需要人工介入的场景
- **手动转接申请**: 用户主动申请人工客服
- **工单管理系统**: 完整的工单生命周期管理
- **客服人员管理**: 客服团队的组织和调度
- **质量监控**: 服务质量评估和改进
- **数据分析**: 转接效率和满意度统计

### 1.3 系统架构图
```
┌─────────────────────────────────────────────────────────────┐
│                    人工转接系统架构                          │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  转接触发   │  │  工单系统   │  │  客服管理   │         │
│  │  (Trigger)  │  │  (Ticket)   │  │ (Agent Mgmt)│         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  队列管理   │  │  会话接管   │  │  质量监控   │         │
│  │  (Queue)    │  │ (Handover)  │  │ (Quality)   │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  通知系统   │  │  数据分析   │  │  API接口    │         │
│  │(Notification)│  │ (Analytics) │  │   (API)     │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
└─────────────────────────────────────────────────────────────┘
                              │
                    ┌─────────────────┐
                    │   AI Agent      │
                    │   聊天系统      │
                    └─────────────────┘
```

## 2. 数据库设计

### 2.1 工单表 (tickets)
```sql
CREATE TABLE tickets (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    tenant_id INT NOT NULL,
    session_id VARCHAR(50) NOT NULL,
    user_id BIGINT,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    priority ENUM('low', 'medium', 'high', 'urgent') DEFAULT 'medium',
    status ENUM('pending', 'assigned', 'in_progress', 'resolved', 'closed', 'cancelled') DEFAULT 'pending',
    category VARCHAR(50),
    tags JSON,
    
    -- 转接信息
    transfer_reason VARCHAR(500),
    transfer_type ENUM('auto', 'manual', 'escalation') NOT NULL,
    transfer_source ENUM('ai', 'user', 'agent') NOT NULL,
    
    -- 分配信息
    assigned_agent_id BIGINT,
    assigned_at TIMESTAMP NULL,
    assigned_by BIGINT,
    
    -- 处理信息
    first_response_at TIMESTAMP NULL,
    resolved_at TIMESTAMP NULL,
    closed_at TIMESTAMP NULL,
    resolution_summary TEXT,
    
    -- 评价信息
    rating TINYINT CHECK (rating >= 1 AND rating <= 5),
    feedback TEXT,
    feedback_at TIMESTAMP NULL,
    
    -- 时间统计
    response_time_seconds INT,
    resolution_time_seconds INT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_tenant_status (tenant_id, status),
    INDEX idx_session (session_id),
    INDEX idx_assigned_agent (assigned_agent_id),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (tenant_id) REFERENCES tenants(id),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (assigned_agent_id) REFERENCES agents(id)
);
```

### 2.2 客服人员表 (agents)
```sql
CREATE TABLE agents (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    tenant_id INT NOT NULL,
    user_id BIGINT NOT NULL,
    employee_id VARCHAR(50),
    
    -- 基本信息
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    avatar_url VARCHAR(500),
    
    -- 工作信息
    department VARCHAR(100),
    position VARCHAR(100),
    level ENUM('junior', 'senior', 'expert', 'supervisor') DEFAULT 'junior',
    specialties JSON, -- 专业领域
    languages JSON,   -- 支持语言
    
    -- 状态信息
    status ENUM('online', 'busy', 'away', 'offline') DEFAULT 'offline',
    current_load INT DEFAULT 0,  -- 当前处理工单数
    max_concurrent INT DEFAULT 5, -- 最大并发处理数
    
    -- 工作时间
    work_schedule JSON, -- 工作时间表
    timezone VARCHAR(50) DEFAULT 'UTC',
    
    -- 统计信息
    total_tickets INT DEFAULT 0,
    resolved_tickets INT DEFAULT 0,
    avg_rating DECIMAL(3,2) DEFAULT 0.00,
    avg_response_time INT DEFAULT 0, -- 平均响应时间(秒)
    avg_resolution_time INT DEFAULT 0, -- 平均解决时间(秒)
    
    -- 权限设置
    permissions JSON,
    can_receive_tickets BOOLEAN DEFAULT TRUE,
    
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    UNIQUE KEY uk_tenant_user (tenant_id, user_id),
    UNIQUE KEY uk_tenant_employee (tenant_id, employee_id),
    INDEX idx_status (status),
    INDEX idx_department (department),
    FOREIGN KEY (tenant_id) REFERENCES tenants(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

### 2.3 工单分配规则表 (ticket_assignment_rules)
```sql
CREATE TABLE ticket_assignment_rules (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    tenant_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    
    -- 规则条件
    conditions JSON, -- 匹配条件
    priority INT DEFAULT 0, -- 规则优先级
    
    -- 分配策略
    assignment_type ENUM('round_robin', 'load_based', 'skill_based', 'manual') NOT NULL,
    target_agents JSON, -- 目标客服列表
    
    -- 时间限制
    work_hours_only BOOLEAN DEFAULT TRUE,
    timezone VARCHAR(50) DEFAULT 'UTC',
    
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_tenant_priority (tenant_id, priority),
    FOREIGN KEY (tenant_id) REFERENCES tenants(id)
);
```

### 2.4 工单操作日志表 (ticket_logs)
```sql
CREATE TABLE ticket_logs (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    ticket_id BIGINT NOT NULL,
    operator_id BIGINT,
    operator_type ENUM('system', 'agent', 'user') NOT NULL,
    
    action ENUM('created', 'assigned', 'status_changed', 'priority_changed', 
                'commented', 'transferred', 'resolved', 'closed') NOT NULL,
    
    old_value JSON,
    new_value JSON,
    comment TEXT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_ticket (ticket_id),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (ticket_id) REFERENCES tickets(id)
);
```

### 2.5 客服工作状态表 (agent_work_sessions)
```sql
CREATE TABLE agent_work_sessions (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    agent_id BIGINT NOT NULL,
    
    status ENUM('online', 'busy', 'away', 'offline') NOT NULL,
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP NULL,
    
    -- 统计信息
    tickets_handled INT DEFAULT 0,
    messages_sent INT DEFAULT 0,
    total_response_time INT DEFAULT 0,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_agent_start (agent_id, start_time),
    FOREIGN KEY (agent_id) REFERENCES agents(id)
);
```

## 3. 转接触发机制

### 3.1 AI自动转接判断
```python
# services/transfer_trigger.py
from typing import Dict, List, Optional
from enum import Enum
import re

class TransferReason(Enum):
    COMPLEX_QUERY = "complex_query"
    EMOTIONAL_DISTRESS = "emotional_distress"
    COMPLAINT = "complaint"
    REFUND_REQUEST = "refund_request"
    TECHNICAL_ISSUE = "technical_issue"
    ESCALATION_REQUEST = "escalation_request"
    AI_CONFIDENCE_LOW = "ai_confidence_low"
    REPEATED_FAILURE = "repeated_failure"

class TransferTriggerService:
    def __init__(self):
        self.emotion_keywords = {
            'angry': ['生气', '愤怒', '气愤', '不满', '投诉'],
            'frustrated': ['沮丧', '失望', '无奈', '烦躁'],
            'urgent': ['紧急', '急需', '马上', '立即']
        }
        
        self.escalation_keywords = [
            '转人工', '人工客服', '真人', '客服', '投诉', '经理', '主管'
        ]
        
        self.complex_patterns = [
            r'\d{10,}',  # 长数字串(订单号等)
            r'[A-Z]{2,}\d{4,}',  # 编号模式
        ]
    
    async def should_transfer(self, 
                            session_id: str, 
                            message: str, 
                            ai_confidence: float,
                            conversation_history: List[Dict]) -> Optional[TransferReason]:
        """
        判断是否需要转接人工
        """
        # 1. 用户明确要求转人工
        if self._detect_explicit_request(message):
            return TransferReason.ESCALATION_REQUEST
        
        # 2. AI置信度过低
        if ai_confidence < 0.3:
            return TransferReason.AI_CONFIDENCE_LOW
        
        # 3. 情绪检测
        emotion = self._detect_emotion(message)
        if emotion in ['angry', 'frustrated']:
            return TransferReason.EMOTIONAL_DISTRESS
        
        # 4. 复杂查询检测
        if self._detect_complex_query(message):
            return TransferReason.COMPLEX_QUERY
        
        # 5. 重复失败检测
        if self._detect_repeated_failure(conversation_history):
            return TransferReason.REPEATED_FAILURE
        
        # 6. 特定业务场景
        business_reason = self._detect_business_scenarios(message)
        if business_reason:
            return business_reason
        
        return None
    
    def _detect_explicit_request(self, message: str) -> bool:
        """检测用户明确的转人工请求"""
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in self.escalation_keywords)
    
    def _detect_emotion(self, message: str) -> Optional[str]:
        """情绪检测"""
        for emotion, keywords in self.emotion_keywords.items():
            if any(keyword in message for keyword in keywords):
                return emotion
        return None
    
    def _detect_complex_query(self, message: str) -> bool:
        """复杂查询检测"""
        # 检测复杂模式
        for pattern in self.complex_patterns:
            if re.search(pattern, message):
                return True
        
        # 检测长文本
        if len(message) > 200:
            return True
        
        return False
    
    def _detect_repeated_failure(self, history: List[Dict]) -> bool:
        """检测重复失败"""
        if len(history) < 6:  # 至少3轮对话
            return False
        
        # 检查最近3轮AI回复的置信度
        recent_ai_responses = [
            msg for msg in history[-6:] 
            if msg.get('sender') == 'ai'
        ]
        
        if len(recent_ai_responses) >= 3:
            low_confidence_count = sum(
                1 for msg in recent_ai_responses 
                if msg.get('confidence', 1.0) < 0.5
            )
            return low_confidence_count >= 2
        
        return False
    
    def _detect_business_scenarios(self, message: str) -> Optional[TransferReason]:
        """检测特定业务场景"""
        message_lower = message.lower()
        
        # 退款相关
        refund_keywords = ['退款', '退钱', '返还', '退费']
        if any(keyword in message_lower for keyword in refund_keywords):
            return TransferReason.REFUND_REQUEST
        
        # 投诉相关
        complaint_keywords = ['投诉', '举报', '不满意', '差评']
        if any(keyword in message_lower for keyword in complaint_keywords):
            return TransferReason.COMPLAINT
        
        # 技术问题
        tech_keywords = ['bug', '错误', '故障', '无法使用', '打不开']
        if any(keyword in message_lower for keyword in tech_keywords):
            return TransferReason.TECHNICAL_ISSUE
        
        return None
```

### 3.2 转接流程控制
```python
# services/transfer_service.py
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models import Ticket, Agent, ChatSession
from .queue_service import QueueService
from .notification_service import NotificationService

class TransferService:
    def __init__(self, db: Session):
        self.db = db
        self.queue_service = QueueService(db)
        self.notification_service = NotificationService()
    
    async def initiate_transfer(self,
                              session_id: str,
                              reason: TransferReason,
                              user_message: str = None,
                              priority: str = 'medium') -> Dict[str, Any]:
        """
        发起转接流程
        """
        try:
            # 1. 创建工单
            ticket = await self._create_ticket(
                session_id=session_id,
                reason=reason,
                user_message=user_message,
                priority=priority
            )
            
            # 2. 查找可用客服
            available_agent = await self._find_available_agent(ticket)
            
            if available_agent:
                # 直接分配
                await self._assign_ticket(ticket, available_agent)
                result = {
                    'status': 'assigned',
                    'ticket_id': ticket.id,
                    'agent': {
                        'id': available_agent.id,
                        'name': available_agent.name
                    },
                    'estimated_wait_time': 0
                }
            else:
                # 加入队列
                queue_position = await self.queue_service.add_to_queue(ticket)
                estimated_wait = await self.queue_service.estimate_wait_time(ticket)
                
                result = {
                    'status': 'queued',
                    'ticket_id': ticket.id,
                    'queue_position': queue_position,
                    'estimated_wait_time': estimated_wait
                }
            
            # 3. 发送通知
            await self._send_transfer_notifications(ticket, result)
            
            # 4. 更新会话状态
            await self._update_session_status(session_id, 'transferred')
            
            return result
            
        except Exception as e:
            # 转接失败处理
            await self._handle_transfer_failure(session_id, str(e))
            raise
    
    async def _create_ticket(self,
                           session_id: str,
                           reason: TransferReason,
                           user_message: str,
                           priority: str) -> Ticket:
        """创建工单"""
        # 获取会话信息
        session = self.db.query(ChatSession).filter(
            ChatSession.id == session_id
        ).first()
        
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        # 生成工单标题
        title = self._generate_ticket_title(reason, user_message)
        
        # 创建工单
        ticket = Ticket(
            tenant_id=session.tenant_id,
            session_id=session_id,
            user_id=session.user_id,
            title=title,
            description=user_message or f"AI转接: {reason.value}",
            priority=priority,
            transfer_reason=reason.value,
            transfer_type='auto' if reason != TransferReason.ESCALATION_REQUEST else 'manual',
            transfer_source='ai' if reason != TransferReason.ESCALATION_REQUEST else 'user'
        )
        
        self.db.add(ticket)
        self.db.commit()
        self.db.refresh(ticket)
        
        return ticket
    
    async def _find_available_agent(self, ticket: Ticket) -> Optional[Agent]:
        """查找可用客服"""
        # 获取分配规则
        rules = await self._get_assignment_rules(ticket.tenant_id)
        
        for rule in rules:
            if await self._match_rule_conditions(ticket, rule):
                agent = await self._apply_assignment_strategy(ticket, rule)
                if agent:
                    return agent
        
        # 默认策略：负载均衡
        return await self._find_agent_by_load_balance(ticket.tenant_id)
    
    async def _assign_ticket(self, ticket: Ticket, agent: Agent) -> None:
        """分配工单给客服"""
        ticket.assigned_agent_id = agent.id
        ticket.assigned_at = datetime.utcnow()
        ticket.status = 'assigned'
        
        # 更新客服负载
        agent.current_load += 1
        
        self.db.commit()
        
        # 记录日志
        await self._log_ticket_action(
            ticket.id, 
            'assigned', 
            operator_type='system',
            new_value={'agent_id': agent.id}
        )
    
    def _generate_ticket_title(self, reason: TransferReason, message: str) -> str:
        """生成工单标题"""
        reason_titles = {
            TransferReason.COMPLEX_QUERY: "复杂查询咨询",
            TransferReason.EMOTIONAL_DISTRESS: "情绪问题处理",
            TransferReason.COMPLAINT: "客户投诉",
            TransferReason.REFUND_REQUEST: "退款申请",
            TransferReason.TECHNICAL_ISSUE: "技术问题",
            TransferReason.ESCALATION_REQUEST: "人工客服请求",
            TransferReason.AI_CONFIDENCE_LOW: "AI无法处理",
            TransferReason.REPEATED_FAILURE: "重复咨询"
        }
        
        base_title = reason_titles.get(reason, "客服咨询")
        
        if message and len(message) > 10:
            # 提取关键词作为标题补充
            preview = message[:20] + "..." if len(message) > 20 else message
            return f"{base_title} - {preview}"
        
        return base_title
```

## 4. 队列管理系统

### 4.1 队列服务
```python
# services/queue_service.py
from typing import List, Optional, Dict
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from models import Ticket, Agent
import redis
import json

class QueueService:
    def __init__(self, db: Session):
        self.db = db
        self.redis_client = redis.Redis(host='localhost', port=6379, db=0)
        self.queue_key_prefix = "ticket_queue"
    
    async def add_to_queue(self, ticket: Ticket) -> int:
        """添加工单到队列"""
        queue_key = f"{self.queue_key_prefix}:{ticket.tenant_id}:{ticket.priority}"
        
        ticket_data = {
            'id': ticket.id,
            'priority': ticket.priority,
            'created_at': ticket.created_at.isoformat(),
            'category': ticket.category,
            'estimated_complexity': self._estimate_complexity(ticket)
        }
        
        # 使用有序集合，按优先级和创建时间排序
        score = self._calculate_queue_score(ticket)
        self.redis_client.zadd(queue_key, {json.dumps(ticket_data): score})
        
        # 获取队列位置
        position = self.redis_client.zrank(queue_key, json.dumps(ticket_data))
        return position + 1 if position is not None else 1
    
    async def get_next_ticket(self, agent: Agent) -> Optional[Ticket]:
        """获取下一个工单"""
        # 按优先级顺序检查队列
        priorities = ['urgent', 'high', 'medium', 'low']
        
        for priority in priorities:
            queue_key = f"{self.queue_key_prefix}:{agent.tenant_id}:{priority}"
            
            # 获取队列中的第一个工单
            ticket_data = self.redis_client.zpopmin(queue_key, 1)
            
            if ticket_data:
                ticket_info = json.loads(ticket_data[0][0])
                ticket = self.db.query(Ticket).filter(
                    Ticket.id == ticket_info['id']
                ).first()
                
                if ticket and ticket.status == 'pending':
                    return ticket
        
        return None
    
    async def estimate_wait_time(self, ticket: Ticket) -> int:
        """估算等待时间(秒)"""
        # 获取当前队列长度
        queue_length = await self._get_queue_length(ticket.tenant_id, ticket.priority)
        
        # 获取可用客服数量
        available_agents = await self._get_available_agents_count(ticket.tenant_id)
        
        if available_agents == 0:
            # 没有可用客服，估算下次上线时间
            return await self._estimate_next_agent_online_time(ticket.tenant_id)
        
        # 获取平均处理时间
        avg_handling_time = await self._get_average_handling_time(
            ticket.tenant_id, 
            ticket.category
        )
        
        # 计算等待时间
        estimated_wait = (queue_length / available_agents) * avg_handling_time
        return int(estimated_wait)
    
    async def update_queue_position(self, ticket_id: int) -> None:
        """更新队列位置(当优先级变化时)"""
        ticket = self.db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket or ticket.status != 'pending':
            return
        
        # 从所有队列中移除
        await self._remove_from_all_queues(ticket)
        
        # 重新添加到正确的队列
        await self.add_to_queue(ticket)
    
    def _calculate_queue_score(self, ticket: Ticket) -> float:
        """计算队列排序分数"""
        # 基础分数：时间戳(越早分数越低，优先级越高)
        base_score = ticket.created_at.timestamp()
        
        # 优先级调整
        priority_weights = {
            'urgent': -3600,  # 提前1小时
            'high': -1800,    # 提前30分钟
            'medium': 0,      # 不调整
            'low': 1800       # 延后30分钟
        }
        
        priority_adjustment = priority_weights.get(ticket.priority, 0)
        
        return base_score + priority_adjustment
    
    def _estimate_complexity(self, ticket: Ticket) -> str:
        """估算工单复杂度"""
        # 基于转接原因估算复杂度
        complexity_map = {
            'escalation_request': 'low',
            'simple_query': 'low',
            'refund_request': 'medium',
            'technical_issue': 'high',
            'complaint': 'high',
            'complex_query': 'high'
        }
        
        return complexity_map.get(ticket.transfer_reason, 'medium')
    
    async def _get_queue_length(self, tenant_id: int, priority: str) -> int:
        """获取队列长度"""
        queue_key = f"{self.queue_key_prefix}:{tenant_id}:{priority}"
        return self.redis_client.zcard(queue_key)
    
    async def _get_available_agents_count(self, tenant_id: int) -> int:
        """获取可用客服数量"""
        return self.db.query(Agent).filter(
            and_(
                Agent.tenant_id == tenant_id,
                Agent.status == 'online',
                Agent.can_receive_tickets == True,
                Agent.current_load < Agent.max_concurrent
            )
        ).count()
    
    async def _get_average_handling_time(self, tenant_id: int, category: str) -> int:
        """获取平均处理时间"""
        # 查询最近30天的平均处理时间
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        
        result = self.db.query(
            func.avg(Ticket.resolution_time_seconds)
        ).filter(
            and_(
                Ticket.tenant_id == tenant_id,
                Ticket.category == category,
                Ticket.resolved_at >= thirty_days_ago,
                Ticket.resolution_time_seconds.isnot(None)
            )
        ).scalar()
        
        # 默认30分钟
        return int(result) if result else 1800
```

## 5. 客服管理系统

### 5.1 客服状态管理
```python
# services/agent_service.py
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from models import Agent, AgentWorkSession, Ticket
from .notification_service import NotificationService

class AgentService:
    def __init__(self, db: Session):
        self.db = db
        self.notification_service = NotificationService()
    
    async def update_agent_status(self, 
                                agent_id: int, 
                                status: str,
                                reason: str = None) -> Dict[str, Any]:
        """更新客服状态"""
        agent = self.db.query(Agent).filter(Agent.id == agent_id).first()
        if not agent:
            raise ValueError(f"Agent {agent_id} not found")
        
        old_status = agent.status
        agent.status = status
        agent.updated_at = datetime.utcnow()
        
        # 处理状态变化
        if old_status != status:
            await self._handle_status_change(agent, old_status, status, reason)
        
        self.db.commit()
        
        return {
            'agent_id': agent_id,
            'old_status': old_status,
            'new_status': status,
            'timestamp': datetime.utcnow().isoformat()
        }
    
    async def _handle_status_change(self, 
                                  agent: Agent, 
                                  old_status: str, 
                                  new_status: str,
                                  reason: str) -> None:
        """处理状态变化"""
        # 结束当前工作会话
        if old_status == 'online' and new_status != 'online':
            await self._end_work_session(agent.id)
        
        # 开始新的工作会话
        if new_status == 'online' and old_status != 'online':
            await self._start_work_session(agent.id)
        
        # 如果客服下线，处理其当前工单
        if new_status == 'offline':
            await self._handle_agent_offline(agent)
        
        # 如果客服上线，尝试分配工单
        if new_status == 'online':
            await self._try_assign_queued_tickets(agent)
    
    async def _start_work_session(self, agent_id: int) -> None:
        """开始工作会话"""
        session = AgentWorkSession(
            agent_id=agent_id,
            status='online',
            start_time=datetime.utcnow()
        )
        self.db.add(session)
        self.db.commit()
    
    async def _end_work_session(self, agent_id: int) -> None:
        """结束工作会话"""
        session = self.db.query(AgentWorkSession).filter(
            and_(
                AgentWorkSession.agent_id == agent_id,
                AgentWorkSession.end_time.is_(None)
            )
        ).first()
        
        if session:
            session.end_time = datetime.utcnow()
            session.status = 'offline'
            
            # 计算统计信息
            await self._calculate_session_stats(session)
            
            self.db.commit()
    
    async def _handle_agent_offline(self, agent: Agent) -> None:
        """处理客服下线"""
        # 获取客服当前处理的工单
        active_tickets = self.db.query(Ticket).filter(
            and_(
                Ticket.assigned_agent_id == agent.id,
                Ticket.status.in_(['assigned', 'in_progress'])
            )
        ).all()
        
        for ticket in active_tickets:
            if ticket.status == 'assigned':
                # 未开始处理的工单重新入队
                ticket.assigned_agent_id = None
                ticket.assigned_at = None
                ticket.status = 'pending'
                
                # 重新加入队列
                from .queue_service import QueueService
                queue_service = QueueService(self.db)
                await queue_service.add_to_queue(ticket)
                
            elif ticket.status == 'in_progress':
                # 正在处理的工单转给其他客服
                await self._transfer_ticket_to_another_agent(ticket)
        
        # 重置客服负载
        agent.current_load = 0
        self.db.commit()
    
    async def get_agent_performance(self, 
                                  agent_id: int, 
                                  start_date: datetime,
                                  end_date: datetime) -> Dict[str, Any]:
        """获取客服绩效数据"""
        agent = self.db.query(Agent).filter(Agent.id == agent_id).first()
        if not agent:
            raise ValueError(f"Agent {agent_id} not found")
        
        # 工单统计
        tickets_query = self.db.query(Ticket).filter(
            and_(
                Ticket.assigned_agent_id == agent_id,
                Ticket.created_at >= start_date,
                Ticket.created_at <= end_date
            )
        )
        
        total_tickets = tickets_query.count()
        resolved_tickets = tickets_query.filter(
            Ticket.status == 'resolved'
        ).count()
        
        # 平均响应时间
        avg_response_time = self.db.query(
            func.avg(Ticket.response_time_seconds)
        ).filter(
            and_(
                Ticket.assigned_agent_id == agent_id,
                Ticket.first_response_at >= start_date,
                Ticket.first_response_at <= end_date,
                Ticket.response_time_seconds.isnot(None)
            )
        ).scalar() or 0
        
        # 平均解决时间
        avg_resolution_time = self.db.query(
            func.avg(Ticket.resolution_time_seconds)
        ).filter(
            and_(
                Ticket.assigned_agent_id == agent_id,
                Ticket.resolved_at >= start_date,
                Ticket.resolved_at <= end_date,
                Ticket.resolution_time_seconds.isnot(None)
            )
        ).scalar() or 0
        
        # 客户满意度
        avg_rating = self.db.query(
            func.avg(Ticket.rating)
        ).filter(
            and_(
                Ticket.assigned_agent_id == agent_id,
                Ticket.feedback_at >= start_date,
                Ticket.feedback_at <= end_date,
                Ticket.rating.isnot(None)
            )
        ).scalar() or 0
        
        # 工作时长
        work_sessions = self.db.query(AgentWorkSession).filter(
            and_(
                AgentWorkSession.agent_id == agent_id,
                AgentWorkSession.start_time >= start_date,
                AgentWorkSession.start_time <= end_date
            )
        ).all()
        
        total_work_time = sum(
            (session.end_time - session.start_time).total_seconds()
            for session in work_sessions
            if session.end_time
        )
        
        return {
            'agent_id': agent_id,
            'agent_name': agent.name,
            'period': {
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat()
            },
            'tickets': {
                'total': total_tickets,
                'resolved': resolved_tickets,
                'resolution_rate': resolved_tickets / total_tickets if total_tickets > 0 else 0
            },
            'response_time': {
                'average_seconds': int(avg_response_time),
                'average_minutes': round(avg_response_time / 60, 1)
            },
            'resolution_time': {
                'average_seconds': int(avg_resolution_time),
                'average_hours': round(avg_resolution_time / 3600, 1)
            },
            'customer_satisfaction': {
                'average_rating': round(avg_rating, 2),
                'rating_count': tickets_query.filter(
                    Ticket.rating.isnot(None)
                ).count()
            },
            'work_time': {
                'total_seconds': int(total_work_time),
                'total_hours': round(total_work_time / 3600, 1)
            }
        }
```

## 6. 质量监控系统

### 6.1 服务质量评估
```python
# services/quality_service.py
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_, func, desc
from models import Ticket, Agent, ChatMessage
import numpy as np

class QualityService:
    def __init__(self, db: Session):
        self.db = db
        self.quality_thresholds = {
            'response_time': 300,  # 5分钟
            'resolution_time': 3600,  # 1小时
            'customer_rating': 4.0,  # 4星以上
            'resolution_rate': 0.85  # 85%解决率
        }
    
    async def evaluate_ticket_quality(self, ticket_id: int) -> Dict[str, Any]:
        """评估单个工单质量"""
        ticket = self.db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            raise ValueError(f"Ticket {ticket_id} not found")
        
        quality_score = 0
        quality_details = {}
        
        # 1. 响应时间评估
        if ticket.response_time_seconds:
            response_score = self._evaluate_response_time(ticket.response_time_seconds)
            quality_score += response_score * 0.3
            quality_details['response_time'] = {
                'seconds': ticket.response_time_seconds,
                'score': response_score,
                'threshold': self.quality_thresholds['response_time']
            }
        
        # 2. 解决时间评估
        if ticket.resolution_time_seconds:
            resolution_score = self._evaluate_resolution_time(ticket.resolution_time_seconds)
            quality_score += resolution_score * 0.3
            quality_details['resolution_time'] = {
                'seconds': ticket.resolution_time_seconds,
                'score': resolution_score,
                'threshold': self.quality_thresholds['resolution_time']
            }
        
        # 3. 客户满意度评估
        if ticket.rating:
            rating_score = self._evaluate_customer_rating(ticket.rating)
            quality_score += rating_score * 0.4
            quality_details['customer_rating'] = {
                'rating': ticket.rating,
                'score': rating_score,
                'threshold': self.quality_thresholds['customer_rating']
            }
        
        # 4. 对话质量评估
        conversation_score = await self._evaluate_conversation_quality(ticket)
        quality_details['conversation_quality'] = conversation_score
        
        return {
            'ticket_id': ticket_id,
            'overall_score': round(quality_score, 2),
            'quality_level': self._get_quality_level(quality_score),
            'details': quality_details,
            'recommendations': self._generate_recommendations(quality_details)
        }
    
    async def generate_quality_report(self, 
                                    tenant_id: int,
                                    start_date: datetime,
                                    end_date: datetime,
                                    agent_id: Optional[int] = None) -> Dict[str, Any]:
        """生成质量报告"""
        # 构建查询条件
        query_conditions = [
            Ticket.tenant_id == tenant_id,
            Ticket.created_at >= start_date,
            Ticket.created_at <= end_date,
            Ticket.status.in_(['resolved', 'closed'])
        ]
        
        if agent_id:
            query_conditions.append(Ticket.assigned_agent_id == agent_id)
        
        tickets = self.db.query(Ticket).filter(and_(*query_conditions)).all()
        
        if not tickets:
            return self._empty_quality_report()
        
        # 计算各项指标
        response_times = [t.response_time_seconds for t in tickets if t.response_time_seconds]
        resolution_times = [t.resolution_time_seconds for t in tickets if t.resolution_time_seconds]
        ratings = [t.rating for t in tickets if t.rating]
        
        # 统计分析
        report = {
            'period': {
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat()
            },
            'summary': {
                'total_tickets': len(tickets),
                'resolved_tickets': len([t for t in tickets if t.status == 'resolved']),
                'resolution_rate': len([t for t in tickets if t.status == 'resolved']) / len(tickets)
            },
            'response_time': {
                'average': np.mean(response_times) if response_times else 0,
                'median': np.median(response_times) if response_times else 0,
                'percentile_95': np.percentile(response_times, 95) if response_times else 0,
                'within_threshold': len([t for t in response_times if t <= self.quality_thresholds['response_time']]) / len(response_times) if response_times else 0
            },
            'resolution_time': {
                'average': np.mean(resolution_times) if resolution_times else 0,
                'median': np.median(resolution_times) if resolution_times else 0,
                'percentile_95': np.percentile(resolution_times, 95) if resolution_times else 0,
                'within_threshold': len([t for t in resolution_times if t <= self.quality_thresholds['resolution_time']]) / len(resolution_times) if resolution_times else 0
            },
            'customer_satisfaction': {
                'average_rating': np.mean(ratings) if ratings else 0,
                'rating_distribution': self._calculate_rating_distribution(ratings),
                'satisfaction_rate': len([r for r in ratings if r >= self.quality_thresholds['customer_rating']]) / len(ratings) if ratings else 0
            }
        }
        
        # 添加趋势分析
        report['trends'] = await self._analyze_quality_trends(tenant_id, start_date, end_date, agent_id)
        
        # 添加改进建议
        report['recommendations'] = self._generate_quality_recommendations(report)
        
        return report
    
    def _evaluate_response_time(self, response_time: int) -> float:
        """评估响应时间(0-1分数)"""
        threshold = self.quality_thresholds['response_time']
        if response_time <= threshold:
            return 1.0
        elif response_time <= threshold * 2:
            return 0.7
        elif response_time <= threshold * 3:
            return 0.4
        else:
            return 0.1
    
    def _evaluate_resolution_time(self, resolution_time: int) -> float:
        """评估解决时间(0-1分数)"""
        threshold = self.quality_thresholds['resolution_time']
        if resolution_time <= threshold:
            return 1.0
        elif resolution_time <= threshold * 2:
            return 0.7
        elif resolution_time <= threshold * 4:
            return 0.4
        else:
            return 0.1
    
    def _evaluate_customer_rating(self, rating: int) -> float:
        """评估客户评分(0-1分数)"""
        return rating / 5.0
    
    async def _evaluate_conversation_quality(self, ticket: Ticket) -> Dict[str, Any]:
        """评估对话质量"""
        # 获取对话消息
        messages = self.db.query(ChatMessage).filter(
            and_(
                ChatMessage.session_id == ticket.session_id,
                ChatMessage.timestamp >= ticket.created_at,
                ChatMessage.timestamp <= (ticket.resolved_at or datetime.utcnow())
            )
        ).order_by(ChatMessage.timestamp).all()
        
        if not messages:
            return {'score': 0, 'details': 'No conversation data'}
        
        agent_messages = [m for m in messages if m.sender_type == 'agent']
        user_messages = [m for m in messages if m.sender_type == 'user']
        
        # 计算对话指标
        conversation_metrics = {
            'total_messages': len(messages),
            'agent_messages': len(agent_messages),
            'user_messages': len(user_messages),
            'avg_response_length': np.mean([len(m.content) for m in agent_messages]) if agent_messages else 0,
            'conversation_turns': len(agent_messages),
            'politeness_score': self._calculate_politeness_score(agent_messages)
        }
        
        # 综合评分
        quality_score = self._calculate_conversation_score(conversation_metrics)
        
        return {
            'score': quality_score,
            'metrics': conversation_metrics
        }
    
    def _calculate_politeness_score(self, agent_messages: List) -> float:
        """计算礼貌用语评分"""
        if not agent_messages:
            return 0
        
        polite_phrases = [
            '您好', '请问', '谢谢', '不好意思', '抱歉', 
            '很高兴', '为您服务', '还有什么', '祝您'
        ]
        
        polite_count = 0
        for message in agent_messages:
            content = message.content.lower()
            if any(phrase in content for phrase in polite_phrases):
                polite_count += 1
        
        return polite_count / len(agent_messages)
    
    def _get_quality_level(self, score: float) -> str:
        """获取质量等级"""
        if score >= 0.9:
            return 'excellent'
        elif score >= 0.8:
            return 'good'
        elif score >= 0.6:
            return 'average'
        else:
            return 'poor'
```

## 7. 总结

本文档详细设计了客服系统的人工转接功能架构，包括：

### 7.1 核心功能
1. **智能转接判断**: 基于AI置信度、情绪检测、复杂度分析的自动转接机制
2. **工单管理系统**: 完整的工单生命周期管理和状态跟踪
3. **队列管理**: 基于优先级和负载均衡的智能排队系统
4. **客服管理**: 客服状态管理、绩效统计和工作调度
5. **质量监控**: 服务质量评估、趋势分析和改进建议

### 7.2 技术特点
1. **高可用性**: Redis队列确保系统稳定性
2. **智能分配**: 多种分配策略满足不同业务需求
3. **实时监控**: 全面的质量监控和数据分析
4. **可扩展性**: 模块化设计支持功能扩展
5. **多租户支持**: 完整的租户隔离和定制化

### 7.3 业务价值
1. **提升效率**: 智能转接减少无效等待
2. **保证质量**: 全面的质量监控体系
3. **优化体验**: 快速响应和专业服务
4. **数据驱动**: 详细的分析报告支持决策
5. **成本控制**: 合理的资源分配和调度

该架构设计确保了人工转接功能的高效运行，为客服系统提供了强大的人工服务支持能力。