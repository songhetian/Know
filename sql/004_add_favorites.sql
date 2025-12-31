-- 添加收藏功能表
-- 用于收藏常用的文档和答案

-- 创建收藏表
CREATE TABLE IF NOT EXISTS favorites (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL COMMENT '用户ID',
    document_id INT COMMENT '文档ID',
    snippet TEXT COMMENT '收藏的内容片段',
    note TEXT COMMENT '收藏备注',
    category VARCHAR(50) DEFAULT 'default' COMMENT '分类',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_user_doc (user_id, document_id),
    INDEX idx_user_id (user_id),
    INDEX idx_category (category),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='收藏表';

-- 创建文档评分表
CREATE TABLE IF NOT EXISTS document_ratings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL COMMENT '用户ID',
    document_id INT NOT NULL COMMENT '文档ID',
    rating INT NOT NULL COMMENT '评分(1-5)',
    comment TEXT COMMENT '评论',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_user_doc (user_id, document_id),
    INDEX idx_document_id (document_id),
    INDEX idx_rating (rating),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文档评分表';