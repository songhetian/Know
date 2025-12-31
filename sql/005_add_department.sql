-- 添加部门管理功能
-- 用于组织架构管理和权限控制

-- 创建部门表
CREATE TABLE IF NOT EXISTS departments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL COMMENT '部门名称',
    code VARCHAR(50) NOT NULL UNIQUE COMMENT '部门编码',
    parent_id INT DEFAULT NULL COMMENT '父部门ID',
    description TEXT COMMENT '部门描述',
    manager_id INT COMMENT '部门负责人ID',
    sort_order INT DEFAULT 0 COMMENT '排序',
    is_active TINYINT(1) DEFAULT 1 COMMENT '是否启用',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_parent_id (parent_id),
    INDEX idx_manager_id (manager_id),
    INDEX idx_code (code),
    FOREIGN KEY (parent_id) REFERENCES departments(id) ON DELETE SET NULL,
    FOREIGN KEY (manager_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='部门表';

-- 更新用户表，添加部门关联
ALTER TABLE users ADD COLUMN department_id INT COMMENT '所属部门ID';
ALTER TABLE users ADD COLUMN position VARCHAR(50) COMMENT '职位';
ALTER TABLE users ADD INDEX idx_department_id (department_id);
ALTER TABLE users ADD FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE SET NULL;

-- 更新文档表，添加部门权限
ALTER TABLE documents ADD COLUMN department_id INT COMMENT '所属部门ID';
ALTER TABLE documents ADD COLUMN is_public TINYINT(1) DEFAULT 1 COMMENT '是否公开（1=公开，0=仅本部门）';
ALTER TABLE documents ADD INDEX idx_department_id (department_id);
ALTER TABLE documents ADD FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE SET NULL;

-- 创建部门权限表（用于更细粒度的权限控制）
CREATE TABLE IF NOT EXISTS department_permissions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    department_id INT NOT NULL COMMENT '部门ID',
    permission_type VARCHAR(50) NOT NULL COMMENT '权限类型',
    resource_type VARCHAR(50) NOT NULL COMMENT '资源类型',
    resource_id INT COMMENT '资源ID',
    can_view TINYINT(1) DEFAULT 1 COMMENT '是否可查看',
    can_edit TINYINT(1) DEFAULT 0 COMMENT '是否可编辑',
    can_delete TINYINT(1) DEFAULT 0 COMMENT '是否可删除',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_dept_resource (department_id, permission_type, resource_type, resource_id),
    INDEX idx_department_id (department_id),
    INDEX idx_resource (resource_type, resource_id),
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='部门权限表';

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
ON DUPLICATE KEY UPDATE name=name;