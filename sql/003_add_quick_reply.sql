-- 添加快捷回复表
-- 用于客服常用回复模板管理

-- 创建快捷回复表
CREATE TABLE IF NOT EXISTS quick_replies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(100) NOT NULL COMMENT '回复标题',
    content TEXT NOT NULL COMMENT '回复内容',
    category VARCHAR(50) DEFAULT 'default' COMMENT '分类',
    user_id INT COMMENT '创建者ID，NULL表示公共模板',
    usage_count INT DEFAULT 0 COMMENT '使用次数',
    is_public TINYINT(1) DEFAULT 0 COMMENT '是否公开',
    sort_order INT DEFAULT 0 COMMENT '排序',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_category (category),
    INDEX idx_user_id (user_id),
    INDEX idx_is_public (is_public),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='快捷回复表';