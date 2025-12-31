-- 知识库系统数据库初始化脚本
-- 版本: 1.0
-- 创建日期: 2025-12-30

-- 设置SQL模式
SET sql_mode = 'STRICT_TRANS_TABLES,NO_ZERO_DATE,NO_ZERO_IN_DATE,ERROR_FOR_DIVISION_BY_ZERO';

-- 检查MySQL版本
SET @mysql_version = VERSION();
SELECT CONCAT('MySQL版本: ', @mysql_version) as mysql_version;

-- 执行表创建脚本
SOURCE 001_create_tables.sql;

-- 显示创建的表
SHOW TABLES;

-- 显示表结构
DESCRIBE users;
DESCRIBE tags;
DESCRIBE documents;
DESCRIBE document_content;
DESCRIBE document_tags;
DESCRIBE search_history;
DESCRIBE system_config;

-- 显示视图
SHOW FULL TABLES WHERE Table_type = 'VIEW';

-- 验证默认数据
SELECT '默认管理员用户:' as info;
SELECT id, username, email, role, created_at FROM users WHERE role = 'admin';

SELECT '默认标签:' as info;
SELECT * FROM tags;

SELECT '系统配置:' as info;
SELECT config_key, config_value, description FROM system_config;

-- 创建示例用户和文档（可选）
-- 插入测试用户
INSERT INTO users (username, password_hash, email, full_name, role) VALUES 
('testuser', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewxBobJOiZLWLH/K', 'test@localhost', '测试用户', 'user')
ON DUPLICATE KEY UPDATE username = username;

-- 创建存储目录的说明
SELECT '数据库初始化完成！' as status;
SELECT '请确保以下目录存在并有写权限:' as note;
SELECT '- ./uploads (本地文件存储)' as storage_local;
SELECT '- 配置网络存储路径（如需要）' as storage_network;