-- 创建数据库（如果不存在）
CREATE DATABASE IF NOT EXISTS knowledge_base 
CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE knowledge_base;

-- 用户表
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(100) UNIQUE,
    full_name VARCHAR(100),
    role ENUM('admin', 'user') DEFAULT 'user',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL,
    device_limit INT DEFAULT 1 COMMENT '允许登录的设备数量',
    last_login_time DATETIME COMMENT '最后登录时间',
    last_login_ip VARCHAR(45) COMMENT '最后登录IP',
    department_id INT COMMENT '所属部门ID',
    position VARCHAR(50) COMMENT '职位',
    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_role (role),
    INDEX idx_department_id (department_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 部门表
CREATE TABLE IF NOT EXISTS departments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL COMMENT '部门名称',
    code VARCHAR(50) NOT NULL UNIQUE COMMENT '部门编码',
    parent_id INT DEFAULT NULL COMMENT '父部门ID',
    description TEXT COMMENT '部门描述',
    manager_id INT COMMENT '部门负责人ID',
    sort_order INT DEFAULT 0 COMMENT '排序',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_parent_id (parent_id),
    INDEX idx_manager_id (manager_id),
    INDEX idx_code (code),
    FOREIGN KEY (parent_id) REFERENCES departments(id) ON DELETE SET NULL,
    FOREIGN KEY (manager_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='部门表';

-- 部门权限表
CREATE TABLE IF NOT EXISTS department_permissions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    department_id INT NOT NULL COMMENT '部门ID',
    permission_type VARCHAR(50) NOT NULL COMMENT '权限类型',
    resource_type VARCHAR(50) NOT NULL COMMENT '资源类型',
    resource_id INT COMMENT '资源ID',
    can_view BOOLEAN DEFAULT TRUE COMMENT '是否可查看',
    can_edit BOOLEAN DEFAULT FALSE COMMENT '是否可编辑',
    can_delete BOOLEAN DEFAULT FALSE COMMENT '是否可删除',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_dept_resource (department_id, permission_type, resource_type, resource_id),
    INDEX idx_department_id (department_id),
    INDEX idx_resource (resource_type, resource_id),
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='部门权限表';

-- 登录会话表
CREATE TABLE IF NOT EXISTS login_sessions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    session_token VARCHAR(255) NOT NULL UNIQUE,
    device_info VARCHAR(255) COMMENT '设备信息',
    ip_address VARCHAR(45) COMMENT 'IP地址',
    user_agent VARCHAR(500) COMMENT '用户代理',
    login_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_active_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否活跃',
    INDEX idx_user_id (user_id),
    INDEX idx_session_token (session_token),
    INDEX idx_last_active (last_active_time),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='登录会话表';

-- 操作日志表
CREATE TABLE IF NOT EXISTS operation_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    operation_type VARCHAR(50) NOT NULL COMMENT '操作类型',
    operation_detail TEXT COMMENT '操作详情',
    ip_address VARCHAR(45) COMMENT 'IP地址',
    operation_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_id (user_id),
    INDEX idx_operation_time (operation_time),
    INDEX idx_operation_type (operation_type),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='操作日志表';

-- 标签表
CREATE TABLE IF NOT EXISTS tags (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE,
    color VARCHAR(7) DEFAULT '#007ACC',
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 文档表
CREATE TABLE IF NOT EXISTS documents (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_size BIGINT NOT NULL,
    file_type VARCHAR(20) NOT NULL,
    mime_type VARCHAR(100),
    description TEXT,
    uploaded_by INT NOT NULL,
    upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_modified TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_deleted BOOLEAN DEFAULT FALSE,
    thumbnail_path VARCHAR(500),
    download_count INT DEFAULT 0,
    department_id INT COMMENT '所属部门ID',
    is_public BOOLEAN DEFAULT TRUE COMMENT '是否公开（1=公开，0=仅本部门）',
    INDEX idx_title (title),
    INDEX idx_filename (filename),
    INDEX idx_file_type (file_type),
    INDEX idx_uploaded_by (uploaded_by),
    INDEX idx_upload_time (upload_time),
    INDEX idx_is_deleted (is_deleted),
    INDEX idx_department_id (department_id),
    FOREIGN KEY (uploaded_by) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 文档内容表（用于全文搜索）
CREATE TABLE IF NOT EXISTS document_content (
    id INT AUTO_INCREMENT PRIMARY KEY,
    document_id INT NOT NULL UNIQUE,
    content LONGTEXT NOT NULL,
    content_text TEXT,  -- 纯文本版本用于搜索
    extracted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FULLTEXT KEY ft_content (content_text),
    FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 文档标签关联表
CREATE TABLE IF NOT EXISTS document_tags (
    id INT AUTO_INCREMENT PRIMARY KEY,
    document_id INT NOT NULL,
    tag_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_document_tag (document_id, tag_id),
    INDEX idx_document_id (document_id),
    INDEX idx_tag_id (tag_id),
    FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 搜索历史表
CREATE TABLE IF NOT EXISTS search_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    query_text VARCHAR(500) NOT NULL,
    search_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    results_count INT DEFAULT 0,
    execution_time DECIMAL(10,3),  -- 搜索执行时间（毫秒）
    filters_used JSON,  -- 存储使用的筛选条件
    INDEX idx_user_id (user_id),
    INDEX idx_search_time (search_time),
    INDEX idx_query_text (query_text),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 系统配置表
CREATE TABLE IF NOT EXISTS system_config (
    id INT AUTO_INCREMENT PRIMARY KEY,
    config_key VARCHAR(100) NOT NULL UNIQUE,
    config_value TEXT,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_config_key (config_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 快捷回复表
CREATE TABLE IF NOT EXISTS quick_replies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(100) NOT NULL COMMENT '回复标题',
    content TEXT NOT NULL COMMENT '回复内容',
    category VARCHAR(50) DEFAULT 'default' COMMENT '分类',
    user_id INT COMMENT '创建者ID，NULL表示公共模板',
    usage_count INT DEFAULT 0 COMMENT '使用次数',
    is_public BOOLEAN DEFAULT FALSE COMMENT '是否公开',
    sort_order INT DEFAULT 0 COMMENT '排序',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_category (category),
    INDEX idx_user_id (user_id),
    INDEX idx_is_public (is_public),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='快捷回复表';

-- 收藏表
CREATE TABLE IF NOT EXISTS favorites (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL COMMENT '用户ID',
    document_id INT COMMENT '文档ID',
    snippet TEXT COMMENT '收藏的内容片段',
    note TEXT COMMENT '收藏备注',
    category VARCHAR(50) DEFAULT 'default' COMMENT '分类',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_user_doc (user_id, document_id),
    INDEX idx_user_id (user_id),
    INDEX idx_category (category),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='收藏表';

-- 文档评分表
CREATE TABLE IF NOT EXISTS document_ratings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL COMMENT '用户ID',
    document_id INT NOT NULL COMMENT '文档ID',
    rating INT NOT NULL COMMENT '评分(1-5)',
    comment TEXT COMMENT '评论',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_user_doc (user_id, document_id),
    INDEX idx_document_id (document_id),
    INDEX idx_rating (rating),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='文档评分表';

-- 添加外键约束
ALTER TABLE users ADD FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE SET NULL;

-- 插入默认管理员用户（密码：admin123）
INSERT INTO users (username, password_hash, email, full_name, role) VALUES 
('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewxBobJOiZLWLH/K', 'admin@localhost', '系统管理员', 'admin')
ON DUPLICATE KEY UPDATE username = username;

-- 插入默认部门
INSERT INTO departments (name, code, description, sort_order) VALUES
('总经办', 'GM', '公司最高管理层', 1),
('技术部', 'TECH', '技术研发部门', 2),
('产品部', 'PRODUCT', '产品设计部门', 3),
('市场部', 'MARKET', '市场营销部门', 4),
('销售部', 'SALES', '销售部门', 5),
('客服部', 'SERVICE', '客户服务部门', 6),
('人事部', 'HR', '人力资源部门', 7),
('财务部', 'FINANCE', '财务管理部门', 8)
ON DUPLICATE KEY UPDATE name = name;

-- 插入默认标签
INSERT INTO tags (name, color, description) VALUES 
('工作', '#FF6B6B', '工作相关文档'),
('学习', '#4ECDC4', '学习和教育资料'),
('项目', '#45B7D1', '项目文档'),
('其他', '#96CEB4', '其他分类')
ON DUPLICATE KEY UPDATE name = name;

-- 插入默认快捷回复
INSERT INTO quick_replies (title, content, category, is_public, sort_order) VALUES
('问候语', '您好，很高兴为您服务！请问有什么可以帮助您的？', '问候', TRUE, 1),
('结束语', '感谢您的咨询，如有其他问题请随时联系我们，祝您生活愉快！', '结束语', TRUE, 2),
('等待回复', '请您稍等，我正在为您查询相关信息...', '常用', TRUE, 3),
('无法回答', '抱歉，这个问题我暂时无法回答，您可以联系我们的技术支持团队。', '问题', TRUE, 4)
ON DUPLICATE KEY UPDATE title = title;

-- 插入默认系统配置
INSERT INTO system_config (config_key, config_value, description) VALUES 
('max_file_size', '52428800', '最大文件上传大小（字节）'),
('allowed_file_types', '["pdf","doc","docx","txt","ppt","pptx","xls","xlsx"]', '允许的文件类型'),
('storage_path', './uploads', '本地文件存储路径'),
('network_storage_path', '', '网络存储路径'),
('enable_network_storage', 'false', '是否启用网络存储'),
('search_results_per_page', '20', '每页搜索结果数量'),
('enable_search_history', 'true', '是否启用搜索历史记录'),
('session_timeout', '3600', '会话超时时间（秒）'),
('password_min_length', '6', '密码最小长度')
ON DUPLICATE KEY UPDATE config_key = config_key;

-- 创建视图：文档详细信息视图
CREATE OR REPLACE VIEW document_details AS
SELECT 
    d.id,
    d.title,
    d.filename,
    d.file_path,
    d.file_size,
    d.file_type,
    d.description,
    d.upload_time,
    d.last_modified,
    d.download_count,
    d.department_id,
    d.is_public,
    dept.name as department_name,
    u.username as uploader,
    u.full_name as uploader_name,
    GROUP_CONCAT(t.name) as tags,
    GROUP_CONCAT(t.color) as tag_colors
FROM documents d
LEFT JOIN users u ON d.uploaded_by = u.id
LEFT JOIN departments dept ON d.department_id = dept.id
LEFT JOIN document_tags dt ON d.id = dt.document_id
LEFT JOIN tags t ON dt.tag_id = t.id
WHERE d.is_deleted = FALSE
GROUP BY d.id, d.title, d.filename, d.file_path, d.file_size, d.file_type, 
         d.description, d.upload_time, d.last_modified, d.download_count,
         d.department_id, d.is_public, dept.name, u.username, u.full_name;