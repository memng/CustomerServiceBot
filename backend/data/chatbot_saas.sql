/*
 Navicat Premium Dump SQL

 Source Server         : localhost_new
 Source Server Type    : MySQL
 Source Server Version : 50726 (5.7.26)
 Source Host           : localhost:3306
 Source Schema         : chatbot_saas

 Target Server Type    : MySQL
 Target Server Version : 50726 (5.7.26)
 File Encoding         : 65001

 Date: 27/09/2025 14:31:00
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for agents
-- ----------------------------
DROP TABLE IF EXISTS `agents`;
CREATE TABLE `agents`  (
  `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT,
  `tenant_id` bigint(20) UNSIGNED NOT NULL,
  `name` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL,
  `user_id` bigint(20) UNSIGNED NOT NULL,
  `agent_code` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '客服工号',
  `department` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT '部门',
  `skills` json NULL COMMENT '技能标签',
  `max_concurrent_chats` int(11) NULL DEFAULT 5 COMMENT '最大并发对话数',
  `current_chat_count` int(11) NULL DEFAULT 0 COMMENT '当前对话数',
  `status` enum('online','busy','away','offline') CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT 'offline' COMMENT '在线状态',
  `auto_accept` tinyint(4) NULL DEFAULT 1 COMMENT '自动接受分配',
  `priority_level` tinyint(4) NULL DEFAULT 1 COMMENT '优先级(1-5)',
  `performance_score` decimal(3, 2) NULL DEFAULT NULL COMMENT '绩效评分',
  `last_active_at` datetime NULL DEFAULT NULL COMMENT '最后活跃时间',
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_tenant_agent_code`(`tenant_id`, `agent_code`) USING BTREE,
  INDEX `idx_tenant_id`(`tenant_id`) USING BTREE,
  INDEX `idx_user_id`(`user_id`) USING BTREE,
  INDEX `idx_status`(`status`) USING BTREE,
  INDEX `idx_priority`(`priority_level`) USING BTREE,
  CONSTRAINT `agents_ibfk_1` FOREIGN KEY (`tenant_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `agents_ibfk_2` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 2 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_general_ci COMMENT = '客服表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of agents
-- ----------------------------
INSERT INTO `agents` VALUES (1, 3, 'test3', 4, 'a3-4', NULL, NULL, 5, 0, 'online', 1, 1, NULL, NULL, '2025-09-25 03:59:38', '2025-09-25 11:59:37');

-- ----------------------------
-- Table structure for audit_logs
-- ----------------------------
DROP TABLE IF EXISTS `audit_logs`;
CREATE TABLE `audit_logs`  (
  `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT,
  `tenant_id` bigint(20) UNSIGNED NULL DEFAULT NULL,
  `user_id` bigint(20) UNSIGNED NULL DEFAULT NULL,
  `action` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '操作动作',
  `resource_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT '资源类型',
  `resource_id` bigint(20) UNSIGNED NULL DEFAULT NULL COMMENT '资源ID',
  `old_values` json NULL COMMENT '修改前的值',
  `new_values` json NULL COMMENT '修改后的值',
  `ip_address` varchar(45) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT 'IP地址',
  `user_agent` text CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL COMMENT '用户代理',
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_tenant_id`(`tenant_id`) USING BTREE,
  INDEX `idx_user_id`(`user_id`) USING BTREE,
  INDEX `idx_action`(`action`) USING BTREE,
  INDEX `idx_resource`(`resource_type`, `resource_id`) USING BTREE,
  INDEX `idx_created_at`(`created_at`) USING BTREE,
  CONSTRAINT `audit_logs_ibfk_1` FOREIGN KEY (`tenant_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `audit_logs_ibfk_2` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_general_ci COMMENT = '审计日志表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of audit_logs
-- ----------------------------

-- ----------------------------
-- Table structure for conversations
-- ----------------------------
DROP TABLE IF EXISTS `conversations`;
CREATE TABLE `conversations`  (
  `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT,
  `tenant_id` bigint(20) UNSIGNED NOT NULL,
  `user_id` bigint(20) UNSIGNED NULL DEFAULT NULL COMMENT '用户ID（访客可为空）',
  `session_id` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '会话ID',
  `title` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT '对话标题',
  `status` enum('active','closed','transferred') CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT 'active' COMMENT '状态',
  `channel` enum('web','mobile','api','wechat') CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT 'web' COMMENT '渠道',
  `source_url` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT '来源页面',
  `user_info` json NULL COMMENT '访客信息',
  `context` json NULL COMMENT '对话上下文',
  `summary` text CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL COMMENT '对话摘要',
  `satisfaction_score` tinyint(4) NULL DEFAULT NULL COMMENT '满意度评分(1-5)',
  `tags` json NULL COMMENT '标签',
  `assigned_agent_id` bigint(20) UNSIGNED NULL DEFAULT NULL COMMENT '分配的客服ID',
  `transferred_at` datetime NULL DEFAULT NULL COMMENT '转人工时间',
  `closed_at` datetime NULL DEFAULT NULL COMMENT '关闭时间',
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_tenant_id`(`tenant_id`) USING BTREE,
  INDEX `idx_user_id`(`user_id`) USING BTREE,
  INDEX `idx_session_id`(`session_id`) USING BTREE,
  INDEX `idx_status`(`status`) USING BTREE,
  INDEX `idx_assigned_agent`(`assigned_agent_id`) USING BTREE,
  INDEX `idx_created_at`(`created_at`) USING BTREE,
  CONSTRAINT `conversations_ibfk_1` FOREIGN KEY (`tenant_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `conversations_ibfk_2` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT,
  CONSTRAINT `conversations_ibfk_3` FOREIGN KEY (`assigned_agent_id`) REFERENCES `users` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 10 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_general_ci COMMENT = '对话表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of conversations
-- ----------------------------
INSERT INTO `conversations` VALUES (1, 1, 1, '4e4a41bc-4487-47d9-95b0-3091dd83c1da', '咨询产品', 'active', 'web', NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, '2025-09-25 03:00:42', '2025-09-27 10:35:55');
INSERT INTO `conversations` VALUES (2, 3, 2, '7dff6c1b-7f6c-4b76-b770-feb8fee58213', '新对话', 'active', 'web', NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, '2025-09-25 03:41:40', '2025-09-25 11:41:39');
INSERT INTO `conversations` VALUES (3, 3, 4, '9be2ddab-3575-4ab0-abf2-967efa71a25d', '新对话', 'active', 'web', NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, '2025-09-25 05:29:09', '2025-09-25 13:29:09');
INSERT INTO `conversations` VALUES (4, 3, 4, 'ce69ffdc-a192-403c-a3d0-03f52e19ad17', '新对话', 'active', 'web', NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, '2025-09-25 05:35:14', '2025-09-25 13:35:14');
INSERT INTO `conversations` VALUES (5, 3, 3, 'f1dee73d-e788-425a-8175-2e21a320ed71', '咨询物流', 'active', 'web', NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, '2025-09-25 05:42:19', '2025-09-27 11:03:12');
INSERT INTO `conversations` VALUES (6, 3, 3, '3d6376f0-179b-430c-85b1-378e86cfff5b', '咨询退货', 'active', 'web', NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, '2025-09-25 06:17:30', '2025-09-27 11:02:23');
INSERT INTO `conversations` VALUES (7, 3, 3, '0e3cc3ad-9c6d-4fb7-a4c3-17f5d0740495', '咨询', 'active', 'web', NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, '2025-09-25 07:23:15', '2025-09-27 11:03:36');
INSERT INTO `conversations` VALUES (8, 3, 3, 'c5d37929-031d-4840-a7fe-c8ff562f369b', '咨询产品', 'active', 'web', NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, '2025-09-26 07:12:48', '2025-09-27 11:01:57');
INSERT INTO `conversations` VALUES (9, 1, 1, 'a52f5469-6644-4659-8775-a6e47ccc1e14', '售后服务咨询', 'active', 'web', NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, '2025-09-27 02:36:02', '2025-09-27 10:36:22');

-- ----------------------------
-- Table structure for document_chunks
-- ----------------------------
DROP TABLE IF EXISTS `document_chunks`;
CREATE TABLE `document_chunks`  (
  `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT,
  `document_id` bigint(20) UNSIGNED NOT NULL,
  `chunk_index` int(11) NOT NULL COMMENT '分块索引',
  `content` text CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '分块内容',
  `content_hash` varchar(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '内容哈希',
  `token_count` int(11) NULL DEFAULT NULL COMMENT 'Token数量',
  `embedding_vector` json NULL COMMENT '向量表示（临时存储）',
  `vector_id` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT '向量数据库ID',
  `metadata` json NULL COMMENT '分块元数据',
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_document_id`(`document_id`) USING BTREE,
  INDEX `idx_chunk_index`(`chunk_index`) USING BTREE,
  INDEX `idx_content_hash`(`content_hash`) USING BTREE,
  INDEX `idx_vector_id`(`vector_id`) USING BTREE,
  CONSTRAINT `document_chunks_ibfk_1` FOREIGN KEY (`document_id`) REFERENCES `documents` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_general_ci COMMENT = '文档分块表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of document_chunks
-- ----------------------------

-- ----------------------------
-- Table structure for documents
-- ----------------------------
DROP TABLE IF EXISTS `documents`;
CREATE TABLE `documents`  (
  `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT,
  `knowledge_base_id` bigint(20) UNSIGNED NOT NULL,
  `title` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '文档标题',
  `content` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '文档内容',
  `content_type` enum('text','markdown','html','pdf','word') CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT 'text',
  `file_url` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT '文件URL',
  `file_size` bigint(20) NULL DEFAULT NULL COMMENT '文件大小（字节）',
  `tags` json NULL COMMENT '标签',
  `metadata` json NULL COMMENT '元数据',
  `status` tinyint(4) NULL DEFAULT 1 COMMENT '状态：0-禁用，1-启用',
  `view_count` int(11) NULL DEFAULT 0 COMMENT '查看次数',
  `use_count` int(11) NULL DEFAULT 0 COMMENT '使用次数',
  `created_by` bigint(20) UNSIGNED NULL DEFAULT NULL,
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_kb_id`(`knowledge_base_id`) USING BTREE,
  INDEX `idx_status`(`status`) USING BTREE,
  INDEX `idx_created_at`(`created_at`) USING BTREE,
  INDEX `fk_docs_creator`(`created_by`) USING BTREE,
  FULLTEXT INDEX `idx_content`(`title`, `content`),
  CONSTRAINT `documents_ibfk_1` FOREIGN KEY (`knowledge_base_id`) REFERENCES `knowledge_bases` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `documents_ibfk_2` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_general_ci COMMENT = '文档表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of documents
-- ----------------------------

-- ----------------------------
-- Table structure for knowledge_bases
-- ----------------------------
DROP TABLE IF EXISTS `knowledge_bases`;
CREATE TABLE `knowledge_bases`  (
  `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT,
  `tenant_id` bigint(20) UNSIGNED NOT NULL,
  `name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '知识库名称',
  `description` text CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL COMMENT '描述',
  `type` enum('faq','document','api','database') CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT 'faq' COMMENT '类型',
  `status` tinyint(4) NULL DEFAULT 1 COMMENT '状态：0-禁用，1-启用',
  `config` json NULL COMMENT '配置信息',
  `embedding_model` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT '向量化模型',
  `vector_dimension` int(11) NULL DEFAULT NULL COMMENT '向量维度',
  `created_by` bigint(20) UNSIGNED NULL DEFAULT NULL,
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_tenant_id`(`tenant_id`) USING BTREE,
  INDEX `idx_status`(`status`) USING BTREE,
  INDEX `idx_type`(`type`) USING BTREE,
  INDEX `fk_kb_creator`(`created_by`) USING BTREE,
  CONSTRAINT `knowledge_bases_ibfk_1` FOREIGN KEY (`tenant_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `knowledge_bases_ibfk_2` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_general_ci COMMENT = '知识库表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of knowledge_bases
-- ----------------------------

-- ----------------------------
-- Table structure for knowledge_docs
-- ----------------------------
DROP TABLE IF EXISTS `knowledge_docs`;
CREATE TABLE `knowledge_docs`  (
  `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT,
  `tenant_id` bigint(20) UNSIGNED NOT NULL,
  `title` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `content` text CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `fk_knowledge_docs_tenant`(`tenant_id`) USING BTREE,
  CONSTRAINT `fk_knowledge_docs_tenant` FOREIGN KEY (`tenant_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 9 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_general_ci COMMENT = '知识库文档表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of knowledge_docs
-- ----------------------------
INSERT INTO `knowledge_docs` VALUES (1, 3, '本公司销售的主要产品', '包括乳胶漆和修复砂浆及建筑水泥', '2025-09-26 05:53:45');
INSERT INTO `knowledge_docs` VALUES (6, 5, '公司销售主要产品', '公司主要销售乳胶漆、修复砂浆及建筑水泥', '2025-09-27 03:18:27');
INSERT INTO `knowledge_docs` VALUES (7, 5, '常见问题', '如何修改密码？如何联系客服？', '2025-09-27 03:18:35');
INSERT INTO `knowledge_docs` VALUES (8, 5, '配送说明', '全国包邮，部分地区需要额外时间。', '2025-09-27 03:18:35');

-- ----------------------------
-- Table structure for knowledge_terms
-- ----------------------------
DROP TABLE IF EXISTS `knowledge_terms`;
CREATE TABLE `knowledge_terms`  (
  `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键',
  `tenant_id` bigint(20) UNSIGNED NOT NULL COMMENT '租户ID',
  `doc_id` bigint(20) UNSIGNED NOT NULL COMMENT '文档ID',
  `term` varchar(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '术语/关键词',
  `weight` float NOT NULL COMMENT '权重',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_tenant_id`(`tenant_id`) USING BTREE,
  INDEX `idx_doc_id`(`doc_id`) USING BTREE,
  CONSTRAINT `fk_knowledge_terms_doc` FOREIGN KEY (`doc_id`) REFERENCES `knowledge_docs` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `fk_knowledge_terms_tenant` FOREIGN KEY (`tenant_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 162 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_general_ci COMMENT = '知识库术语表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of knowledge_terms
-- ----------------------------
INSERT INTO `knowledge_terms` VALUES (1, 3, 1, '本', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (2, 3, 1, '公', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (3, 3, 1, '司', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (4, 3, 1, '销', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (5, 3, 1, '售', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (6, 3, 1, '的', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (7, 3, 1, '主', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (8, 3, 1, '要', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (9, 3, 1, '产', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (10, 3, 1, '品', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (11, 3, 1, '包', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (12, 3, 1, '括', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (13, 3, 1, '乳', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (14, 3, 1, '胶', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (15, 3, 1, '漆', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (16, 3, 1, '和', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (17, 3, 1, '修', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (18, 3, 1, '复', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (19, 3, 1, '砂', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (20, 3, 1, '浆', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (21, 3, 1, '及', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (22, 3, 1, '建', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (23, 3, 1, '筑', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (24, 3, 1, '水', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (25, 3, 1, '泥', 0.04, '2025-09-26 13:53:44');
INSERT INTO `knowledge_terms` VALUES (110, 5, 6, '公', 0.0769231, '2025-09-27 11:18:31');
INSERT INTO `knowledge_terms` VALUES (111, 5, 6, '司', 0.0769231, '2025-09-27 11:18:31');
INSERT INTO `knowledge_terms` VALUES (112, 5, 6, '销', 0.0769231, '2025-09-27 11:18:31');
INSERT INTO `knowledge_terms` VALUES (113, 5, 6, '售', 0.0769231, '2025-09-27 11:18:31');
INSERT INTO `knowledge_terms` VALUES (114, 5, 6, '主', 0.0769231, '2025-09-27 11:18:31');
INSERT INTO `knowledge_terms` VALUES (115, 5, 6, '要', 0.0769231, '2025-09-27 11:18:31');
INSERT INTO `knowledge_terms` VALUES (116, 5, 6, '产', 0.0384615, '2025-09-27 11:18:31');
INSERT INTO `knowledge_terms` VALUES (117, 5, 6, '品', 0.0384615, '2025-09-27 11:18:31');
INSERT INTO `knowledge_terms` VALUES (118, 5, 6, '乳', 0.0384615, '2025-09-27 11:18:31');
INSERT INTO `knowledge_terms` VALUES (119, 5, 6, '胶', 0.0384615, '2025-09-27 11:18:31');
INSERT INTO `knowledge_terms` VALUES (120, 5, 6, '漆', 0.0384615, '2025-09-27 11:18:31');
INSERT INTO `knowledge_terms` VALUES (121, 5, 6, '修', 0.0384615, '2025-09-27 11:18:31');
INSERT INTO `knowledge_terms` VALUES (122, 5, 6, '复', 0.0384615, '2025-09-27 11:18:31');
INSERT INTO `knowledge_terms` VALUES (123, 5, 6, '砂', 0.0384615, '2025-09-27 11:18:31');
INSERT INTO `knowledge_terms` VALUES (124, 5, 6, '浆', 0.0384615, '2025-09-27 11:18:31');
INSERT INTO `knowledge_terms` VALUES (125, 5, 6, '及', 0.0384615, '2025-09-27 11:18:31');
INSERT INTO `knowledge_terms` VALUES (126, 5, 6, '建', 0.0384615, '2025-09-27 11:18:31');
INSERT INTO `knowledge_terms` VALUES (127, 5, 6, '筑', 0.0384615, '2025-09-27 11:18:31');
INSERT INTO `knowledge_terms` VALUES (128, 5, 6, '水', 0.0384615, '2025-09-27 11:18:31');
INSERT INTO `knowledge_terms` VALUES (129, 5, 6, '泥', 0.0384615, '2025-09-27 11:18:31');
INSERT INTO `knowledge_terms` VALUES (130, 5, 7, '常', 0.0625, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (131, 5, 7, '见', 0.0625, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (132, 5, 7, '问', 0.0625, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (133, 5, 7, '题', 0.0625, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (134, 5, 7, '如', 0.125, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (135, 5, 7, '何', 0.125, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (136, 5, 7, '修', 0.03125, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (137, 5, 7, '改', 0.0625, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (138, 5, 7, '密', 0.0625, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (139, 5, 7, '码', 0.0625, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (140, 5, 7, '联', 0.0625, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (141, 5, 7, '系', 0.0625, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (142, 5, 7, '客', 0.0625, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (143, 5, 7, '服', 0.0625, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (144, 5, 8, '配', 0.0555556, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (145, 5, 8, '送', 0.0555556, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (146, 5, 8, '说', 0.0555556, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (147, 5, 8, '明', 0.0555556, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (148, 5, 8, '全', 0.0555556, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (149, 5, 8, '国', 0.0555556, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (150, 5, 8, '包', 0.0555556, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (151, 5, 8, '邮', 0.0555556, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (152, 5, 8, '部', 0.0555556, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (153, 5, 8, '分', 0.0555556, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (154, 5, 8, '地', 0.0555556, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (155, 5, 8, '区', 0.0555556, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (156, 5, 8, '需', 0.0555556, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (157, 5, 8, '要', 0.0277778, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (158, 5, 8, '额', 0.0555556, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (159, 5, 8, '外', 0.0555556, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (160, 5, 8, '时', 0.0555556, '2025-09-27 11:18:35');
INSERT INTO `knowledge_terms` VALUES (161, 5, 8, '间', 0.0555556, '2025-09-27 11:18:35');

-- ----------------------------
-- Table structure for messages
-- ----------------------------
DROP TABLE IF EXISTS `messages`;
CREATE TABLE `messages`  (
  `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT,
  `conversation_id` bigint(20) UNSIGNED NOT NULL,
  `sender_type` enum('user','ai','agent') CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '发送者类型',
  `sender_id` bigint(20) UNSIGNED NULL DEFAULT NULL COMMENT '发送者ID',
  `content` text CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '消息内容',
  `content_type` enum('text','image','file','card','quick_reply') CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT 'text' COMMENT '内容类型',
  `metadata` json NULL COMMENT '消息元数据',
  `intent` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT '意图识别结果',
  `confidence` decimal(3, 2) NULL DEFAULT NULL COMMENT '置信度',
  `is_sensitive` tinyint(4) NULL DEFAULT 0 COMMENT '是否敏感信息',
  `parent_message_id` bigint(20) UNSIGNED NULL DEFAULT NULL COMMENT '父消息ID（回复关系）',
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_conversation_id`(`conversation_id`) USING BTREE,
  INDEX `idx_sender_type`(`sender_type`) USING BTREE,
  INDEX `idx_sender_id`(`sender_id`) USING BTREE,
  INDEX `idx_intent`(`intent`) USING BTREE,
  INDEX `idx_created_at`(`created_at`) USING BTREE,
  INDEX `fk_messages_parent`(`parent_message_id`) USING BTREE,
  CONSTRAINT `messages_ibfk_1` FOREIGN KEY (`conversation_id`) REFERENCES `conversations` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `messages_ibfk_2` FOREIGN KEY (`sender_id`) REFERENCES `users` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT,
  CONSTRAINT `messages_ibfk_3` FOREIGN KEY (`parent_message_id`) REFERENCES `messages` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 51 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_general_ci COMMENT = '消息表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of messages
-- ----------------------------
INSERT INTO `messages` VALUES (1, 5, 'user', NULL, '你好我是普通用户', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 05:42:31');
INSERT INTO `messages` VALUES (2, 5, 'ai', NULL, '目前知识库未命中相关信息。你的原话是：你好我是普通用户。如需人工，请输入‘人工’。', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 05:42:31');
INSERT INTO `messages` VALUES (3, 5, 'user', NULL, '我想问python基本数据类型有哪些', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 05:44:38');
INSERT INTO `messages` VALUES (4, 5, 'ai', NULL, '目前知识库未命中相关信息。你的原话是：我想问python基本数据类型有哪些。如需人工，请输入‘人工’。', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 05:44:38');
INSERT INTO `messages` VALUES (5, 5, 'user', NULL, '你好，你家产品有哪些', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 06:17:02');
INSERT INTO `messages` VALUES (6, 5, 'ai', NULL, '目前知识库未命中相关信息。你的原话是：你好，你家产品有哪些。如需人工，请输入‘人工’。', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 06:17:02');
INSERT INTO `messages` VALUES (7, 5, 'user', NULL, '你好，你是谁', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 06:17:20');
INSERT INTO `messages` VALUES (8, 5, 'ai', NULL, '目前知识库未命中相关信息。你的原话是：你好，你是谁。如需人工，请输入‘人工’。', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 06:17:20');
INSERT INTO `messages` VALUES (9, 6, 'user', NULL, '你好', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 06:17:38');
INSERT INTO `messages` VALUES (10, 6, 'ai', NULL, '目前知识库未命中相关信息。你的原话是：你好。如需人工，请输入‘人工’。', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 06:17:38');
INSERT INTO `messages` VALUES (11, 6, 'user', NULL, '你好，你是谁', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 06:20:15');
INSERT INTO `messages` VALUES (12, 6, 'ai', NULL, '目前知识库未命中相关信息。你的原话是：你好，你是谁。如需人工，请输入‘人工’。', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 06:20:15');
INSERT INTO `messages` VALUES (13, 6, 'user', NULL, '你好呀', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 06:24:51');
INSERT INTO `messages` VALUES (14, 6, 'ai', NULL, '目前知识库未命中相关信息。你的原话是：你好呀。如需人工，请输入‘人工’。', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 06:24:51');
INSERT INTO `messages` VALUES (15, 6, 'user', NULL, '你好啊', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 06:38:40');
INSERT INTO `messages` VALUES (16, 6, 'ai', NULL, '目前知识库未命中相关信息。你的原话是：你好啊。如需人工，请输入‘人工’。', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 06:38:41');
INSERT INTO `messages` VALUES (17, 6, 'user', NULL, '你好，这是测试信息', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 06:53:08');
INSERT INTO `messages` VALUES (18, 6, 'ai', NULL, '目前知识库未命中相关信息。你的原话是：你好，这是测试信息。如需人工，请输入‘人工’。', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 06:53:08');
INSERT INTO `messages` VALUES (19, 6, 'user', NULL, '你好，你知道Python么', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 07:02:27');
INSERT INTO `messages` VALUES (20, 6, 'ai', NULL, '目前知识库未命中相关信息。你的原话是：你好，你知道Python么。如需人工，请输入‘人工’。', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 07:02:27');
INSERT INTO `messages` VALUES (21, 6, 'user', NULL, '你好，你知道Python么', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 07:04:50');
INSERT INTO `messages` VALUES (22, 6, 'ai', NULL, '你好！是的，我对Python有一定的了解。Python是一种广泛使用的高级编程语言，因其简洁易读的语法而受到欢迎。如果你有关于Python的具体问题，欢迎随时问我！\n\n（未命中知识库，基于通用能力回答。如需人工，请输入‘人工’。）', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 07:05:09');
INSERT INTO `messages` VALUES (23, 6, 'user', NULL, '你好，你知道Python么', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 07:06:49');
INSERT INTO `messages` VALUES (24, 6, 'ai', NULL, '你好！是的，我对Python有一定的了解。Python是一种广泛使用的高级编程语言，因其简洁易读的语法而受到欢迎。请问你对Python有什么具体的问题或需要帮助的地方吗？\n\n（未命中知识库，基于通用能力回答。如需人工，请输入‘人工’。）', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 07:07:03');
INSERT INTO `messages` VALUES (25, 7, 'user', NULL, '你好，你们家什么产品有', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 07:24:42');
INSERT INTO `messages` VALUES (26, 7, 'ai', NULL, '您好！很高兴为您服务。请问您想了解哪一类产品呢？我们可以提供更多具体的信息。\n\n（未命中知识库，基于通用能力回答。如需人工，请输入‘人工’。）', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 07:24:55');
INSERT INTO `messages` VALUES (27, 7, 'user', NULL, '什么是懒人沙发', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 07:32:24');
INSERT INTO `messages` VALUES (28, 7, 'ai', NULL, '懒人沙发是一种设计舒适、造型独特的沙发，通常采用柔软的材料制成，能够提供良好的支撑和放松体验。它的特点是轻便、可随意移动，适合在家中或休闲场所使用。懒人沙发通常没有固定的形状，用户可以根据自己的需求调整坐姿，非常适合喜欢放松和休闲的人士。\n\n（未命中知识库，基于通用能力回答。如需人工，请输入‘人工’。）', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 07:32:32');
INSERT INTO `messages` VALUES (29, 7, 'user', NULL, '你们家有懒人沙发么', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 07:34:04');
INSERT INTO `messages` VALUES (30, 7, 'ai', NULL, '抱歉，我无法确认我们是否有懒人沙发。建议您访问我们的官方网站或联系客户服务以获取最新的产品信息。需要我帮您找到联系方式吗？\n\n（未命中知识库，基于通用能力回答。如需人工，请输入‘人工’。）', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-25 07:34:11');
INSERT INTO `messages` VALUES (31, 8, 'user', NULL, '你们公司主要有哪些产品', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-26 07:13:16');
INSERT INTO `messages` VALUES (32, 8, 'ai', NULL, '我们公司主要销售的产品包括乳胶漆、修复砂浆和建筑水泥。如果您对某个产品有具体问题或需要更多信息，请随时告诉我！', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-26 07:13:26');
INSERT INTO `messages` VALUES (33, 8, 'user', NULL, '好的，我知道了', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-26 08:28:33');
INSERT INTO `messages` VALUES (34, 8, 'ai', NULL, '感谢您的理解！如果您有任何其他问题或需要进一步的帮助，请随时告诉我。', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-26 08:28:36');
INSERT INTO `messages` VALUES (35, 8, 'user', NULL, '更新了么', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-26 08:32:20');
INSERT INTO `messages` VALUES (36, 8, 'ai', NULL, '您好！请问您指的是哪个方面的更新呢？比如软件、服务还是其他内容？我会尽力为您提供帮助！\n\n（未命中知识库，基于通用能力回答。如需人工，请输入‘人工’。）', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-26 08:32:32');
INSERT INTO `messages` VALUES (37, 8, 'user', NULL, '重新测试', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-26 08:52:35');
INSERT INTO `messages` VALUES (38, 8, 'ai', NULL, '您好！请问您需要重新测试什么内容呢？我会尽力帮助您！\n\n（未命中知识库，基于通用能力回答。如需人工，请输入‘人工’。）', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-26 08:52:43');
INSERT INTO `messages` VALUES (39, 9, 'user', NULL, '咨询售后', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-27 02:36:12');
INSERT INTO `messages` VALUES (40, 9, 'ai', NULL, '您好！请问您具体想咨询哪方面的售后服务呢？例如退换货、维修、保修等？我会尽力帮助您！\n\n（未命中知识库，基于通用能力回答。如需人工，请输入‘人工’。）', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-27 02:36:23');
INSERT INTO `messages` VALUES (41, 8, 'user', NULL, '人工', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-27 03:23:18');
INSERT INTO `messages` VALUES (42, 8, 'ai', NULL, '您好！请问您想了解关于“人工”的哪方面内容呢？比如人工智能、人工服务等？我很乐意为您提供帮助！\n\n（未命中知识库，基于通用能力回答。如需人工，请输入‘人工’。）', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-27 03:23:20');
INSERT INTO `messages` VALUES (43, 8, 'user', NULL, '人工', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-27 03:26:26');
INSERT INTO `messages` VALUES (44, 8, 'ai', NULL, '您好！请问您想了解关于“人工”的哪方面内容呢？比如人工智能、人工服务等？我很乐意为您提供帮助！\n\n（未命中知识库，基于通用能力回答。如需人工，请输入‘人工’。）', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-27 03:26:34');
INSERT INTO `messages` VALUES (45, 8, 'agent', NULL, '好的，客服蔡蔡为您服务', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-27 05:45:29');
INSERT INTO `messages` VALUES (46, 8, 'agent', NULL, '你好，有什么可以帮您', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-27 05:57:46');
INSERT INTO `messages` VALUES (47, 8, 'agent', NULL, '请问你在么', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-27 05:58:23');
INSERT INTO `messages` VALUES (48, 8, 'agent', NULL, '这是测试', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-27 06:16:21');
INSERT INTO `messages` VALUES (49, 7, 'user', NULL, '测试', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-27 06:16:54');
INSERT INTO `messages` VALUES (50, 7, 'ai', NULL, '您好！请问有什么我可以帮助您的吗？\n\n（未命中知识库，基于通用能力回答。如需人工，请输入‘人工’。）', 'text', NULL, NULL, NULL, 0, NULL, '2025-09-27 06:17:03');

-- ----------------------------
-- Table structure for system_configs
-- ----------------------------
DROP TABLE IF EXISTS `system_configs`;
CREATE TABLE `system_configs`  (
  `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT,
  `tenant_id` bigint(20) UNSIGNED NULL DEFAULT NULL COMMENT '租户ID（NULL表示全局配置）',
  `config_key` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '配置键',
  `config_value` text CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL COMMENT '配置值',
  `config_type` enum('string','number','boolean','json') CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT 'string' COMMENT '配置类型',
  `description` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT '配置描述',
  `is_encrypted` tinyint(4) NULL DEFAULT 0 COMMENT '是否加密',
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_tenant_config_key`(`tenant_id`, `config_key`) USING BTREE,
  INDEX `idx_tenant_id`(`tenant_id`) USING BTREE,
  INDEX `idx_config_key`(`config_key`) USING BTREE,
  CONSTRAINT `system_configs_ibfk_1` FOREIGN KEY (`tenant_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 4 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_general_ci COMMENT = '系统配置表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of system_configs
-- ----------------------------
INSERT INTO `system_configs` VALUES (1, NULL, 'ai_model_name', 'gpt-3.5-turbo', 'string', 'AI模型名称', 0, '2025-09-22 14:23:39', '2025-09-22 14:23:39');
INSERT INTO `system_configs` VALUES (2, NULL, 'max_conversation_length', '50', 'number', '最大对话轮数', 0, '2025-09-22 14:23:39', '2025-09-22 14:23:39');
INSERT INTO `system_configs` VALUES (3, NULL, 'enable_human_transfer', 'true', 'boolean', '是否启用人工转接', 0, '2025-09-22 14:23:39', '2025-09-22 14:23:39');

-- ----------------------------
-- Table structure for tenant_features
-- ----------------------------
DROP TABLE IF EXISTS `tenant_features`;
CREATE TABLE `tenant_features`  (
  `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT,
  `tenant_id` bigint(20) UNSIGNED NOT NULL,
  `feature_code` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '功能代码',
  `is_enabled` tinyint(4) NULL DEFAULT 1 COMMENT '是否启用',
  `config` json NULL COMMENT '功能配置',
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_tenant_feature`(`tenant_id`, `feature_code`) USING BTREE,
  CONSTRAINT `tenant_features_ibfk_1` FOREIGN KEY (`tenant_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_general_ci COMMENT = '租户功能配置表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tenant_features
-- ----------------------------

-- ----------------------------
-- Table structure for tenants
-- ----------------------------
DROP TABLE IF EXISTS `tenants`;
CREATE TABLE `tenants`  (
  `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT,
  `name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '租户名称',
  `code` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '租户代码',
  `domain` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT '自定义域名',
  `logo_url` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT 'Logo URL',
  `contact_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL,
  `contact_email` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT '联系邮箱',
  `description` text CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL,
  `contact_phone` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT '联系电话',
  `plan_type` enum('basic','standard','premium','enterprise') CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT 'basic' COMMENT '套餐类型',
  `max_users` int(11) NULL DEFAULT 10 COMMENT '最大用户数',
  `max_conversations` int(11) NULL DEFAULT 1000 COMMENT '最大对话数/月',
  `status` tinyint(4) NULL DEFAULT 1 COMMENT '状态：0-禁用，1-启用',
  `expired_at` datetime NULL DEFAULT NULL COMMENT '到期时间',
  `settings` json NULL COMMENT '租户配置',
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `code`(`code`) USING BTREE,
  INDEX `idx_code`(`code`) USING BTREE,
  INDEX `idx_status`(`status`) USING BTREE,
  INDEX `idx_expired_at`(`expired_at`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 6 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_general_ci COMMENT = '租户表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tenants
-- ----------------------------
INSERT INTO `tenants` VALUES (1, '系统管理', 'system', NULL, NULL, NULL, NULL, NULL, NULL, 'enterprise', 10, 1000, 1, NULL, NULL, '2025-09-22 14:23:39', '2025-09-22 14:23:39');
INSERT INTO `tenants` VALUES (2, 'Demo Tenant', 'demo', NULL, NULL, NULL, NULL, NULL, NULL, 'basic', 10, 1000, 1, NULL, NULL, '2025-09-25 02:39:21', '2025-09-25 10:39:21');
INSERT INTO `tenants` VALUES (3, 'test1', 'test1', NULL, NULL, NULL, NULL, NULL, NULL, 'basic', 10, 1000, 1, NULL, NULL, '2025-09-25 03:11:19', '2025-09-25 11:11:40');
INSERT INTO `tenants` VALUES (5, 'telent_test4', 'telent_test4', '', NULL, 'telent_test4', '', '', '', 'basic', 10, 1000, 1, NULL, NULL, '2025-09-27 02:24:32', '2025-09-27 10:24:32');

-- ----------------------------
-- Table structure for tickets
-- ----------------------------
DROP TABLE IF EXISTS `tickets`;
CREATE TABLE `tickets`  (
  `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT,
  `tenant_id` bigint(20) UNSIGNED NOT NULL,
  `conversation_id` bigint(20) UNSIGNED NULL DEFAULT NULL,
  `user_id` bigint(20) UNSIGNED NULL DEFAULT NULL,
  `session_id` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL,
  `ticket_no` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT '工单号',
  `title` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '工单标题',
  `description` text CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL COMMENT '问题描述',
  `category` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT '问题分类',
  `priority` enum('low','normal','high','urgent') CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT 'normal' COMMENT '优先级',
  `status` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT 'open' COMMENT '状态',
  `assigned_agent_id` bigint(20) UNSIGNED NULL DEFAULT NULL COMMENT '分配客服ID',
  `created_by` bigint(20) UNSIGNED NULL DEFAULT NULL COMMENT '创建人ID',
  `resolved_by` bigint(20) UNSIGNED NULL DEFAULT NULL COMMENT '解决人ID',
  `resolution` text CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL COMMENT '解决方案',
  `resolved_at` datetime NULL DEFAULT NULL COMMENT '解决时间',
  `closed_at` datetime NULL DEFAULT NULL COMMENT '关闭时间',
  `tags` json NULL COMMENT '标签',
  `attachments` json NULL COMMENT '附件',
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `assigned_at` datetime NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `ticket_no`(`ticket_no`) USING BTREE,
  INDEX `idx_tenant_id`(`tenant_id`) USING BTREE,
  INDEX `idx_conversation_id`(`conversation_id`) USING BTREE,
  INDEX `idx_ticket_no`(`ticket_no`) USING BTREE,
  INDEX `idx_status`(`status`) USING BTREE,
  INDEX `idx_priority`(`priority`) USING BTREE,
  INDEX `idx_assigned_agent`(`assigned_agent_id`) USING BTREE,
  INDEX `idx_created_at`(`created_at`) USING BTREE,
  INDEX `fk_tickets_creator`(`created_by`) USING BTREE,
  INDEX `fk_tickets_resolver`(`resolved_by`) USING BTREE,
  CONSTRAINT `tickets_ibfk_1` FOREIGN KEY (`tenant_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `tickets_ibfk_2` FOREIGN KEY (`conversation_id`) REFERENCES `conversations` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `tickets_ibfk_3` FOREIGN KEY (`assigned_agent_id`) REFERENCES `agents` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT,
  CONSTRAINT `tickets_ibfk_4` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT,
  CONSTRAINT `tickets_ibfk_5` FOREIGN KEY (`resolved_by`) REFERENCES `users` (`id`) ON DELETE SET NULL ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 2 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_general_ci COMMENT = '工单表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tickets
-- ----------------------------
INSERT INTO `tickets` VALUES (1, 3, NULL, 3, 'c5d37929-031d-4840-a7fe-c8ff562f369b', NULL, '用户请求人工', NULL, NULL, 'high', 'assigned', 1, NULL, NULL, NULL, NULL, NULL, NULL, NULL, '2025-09-27 03:36:23', '2025-09-27 13:45:06', '2025-09-27 13:45:06');

-- ----------------------------
-- Table structure for user_sessions
-- ----------------------------
DROP TABLE IF EXISTS `user_sessions`;
CREATE TABLE `user_sessions`  (
  `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT,
  `user_id` bigint(20) UNSIGNED NOT NULL,
  `session_token` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `refresh_token` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT '刷新令牌',
  `device_info` json NULL COMMENT '设备信息',
  `ip_address` varchar(45) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT 'IP地址',
  `user_agent` text CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL COMMENT '用户代理',
  `expires_at` datetime NOT NULL,
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `session_token`(`session_token`) USING BTREE,
  INDEX `idx_user_id`(`user_id`) USING BTREE,
  INDEX `idx_session_token`(`session_token`) USING BTREE,
  INDEX `idx_expires_at`(`expires_at`) USING BTREE,
  CONSTRAINT `user_sessions_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_general_ci COMMENT = '用户会话表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of user_sessions
-- ----------------------------

-- ----------------------------
-- Table structure for users
-- ----------------------------
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users`  (
  `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT,
  `tenant_id` bigint(20) UNSIGNED NOT NULL,
  `username` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '用户名',
  `email` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '邮箱',
  `phone` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT '手机号',
  `password_hash` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL COMMENT '密码哈希',
  `nickname` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT '昵称',
  `avatar_url` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT '头像URL',
  `role` enum('admin','agent','user','superadmin') CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT 'user' COMMENT '角色',
  `status` tinyint(4) NULL DEFAULT 1 COMMENT '状态：0-禁用，1-启用',
  `last_login_at` datetime NULL DEFAULT NULL COMMENT '最后登录时间',
  `last_login_ip` varchar(45) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL COMMENT '最后登录IP',
  `profile` json NULL COMMENT '用户画像',
  `preferences` json NULL COMMENT '用户偏好设置',
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_tenant_username`(`tenant_id`, `username`) USING BTREE,
  UNIQUE INDEX `uk_tenant_email`(`tenant_id`, `email`) USING BTREE,
  INDEX `idx_tenant_id`(`tenant_id`) USING BTREE,
  INDEX `idx_role`(`role`) USING BTREE,
  INDEX `idx_status`(`status`) USING BTREE,
  CONSTRAINT `users_ibfk_1` FOREIGN KEY (`tenant_id`) REFERENCES `tenants` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 6 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_general_ci COMMENT = '用户表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of users
-- ----------------------------
INSERT INTO `users` VALUES (1, 1, 'test', 'mimengc@gmail.com', NULL, 'ecd71870d1963316a97e3ac3408c9835ad8cf0f3c1bc703527c30265534f75ae', NULL, NULL, 'superadmin', 1, NULL, NULL, NULL, NULL, '2025-09-24 07:34:10', '2025-09-25 10:59:34');
INSERT INTO `users` VALUES (2, 3, 'test1', 'mimengc@163.com', NULL, '1b4f0e9851971998e732078544c96b36c3d01cedf7caa332359d6f1d83567014', NULL, NULL, 'admin', 1, NULL, NULL, NULL, NULL, '2025-09-25 03:11:19', '2025-09-25 11:11:40');
INSERT INTO `users` VALUES (3, 3, 'test2', 'caimimeng@126.com', NULL, '60303ae22b998861bce3b28f33eec1be758a213c86c93c076dbe9f558c11c752', NULL, NULL, 'user', 1, NULL, NULL, NULL, NULL, '2025-09-25 03:18:25', '2025-09-25 11:19:16');
INSERT INTO `users` VALUES (4, 3, 'test3', '619795940@qq.com', NULL, 'fd61a03af4f77d870fc21e05e7e80678095c92d808cfb3b5c279ee04c74aca13', NULL, NULL, 'agent', 1, NULL, NULL, NULL, NULL, '2025-09-25 03:31:37', '2025-09-25 11:43:47');
INSERT INTO `users` VALUES (5, 5, 'telent_test4', '', NULL, 'e0cdc2d620144be980c404d0651bde704e8ce8363d83d3a31a010045a8bf09e6', NULL, NULL, 'admin', 1, NULL, NULL, NULL, NULL, '2025-09-27 02:24:32', '2025-09-27 10:24:32');

SET FOREIGN_KEY_CHECKS = 1;
