# 数据库迁移脚本说明

## 使用方法

### 1. 自动初始化（推荐）
```bash
mysql -u root -p < sql/init_database.sql
```

### 2. 手动分步执行
```bash
# 连接到MySQL
mysql -u root -p

# 在MySQL命令行中执行：
SOURCE sql/init_database.sql;
```

## 数据库表结构

### 核心表说明

1. **users** - 用户表
   - 存储用户基本信息和权限
   - 支持管理员和普通用户两种角色
   - 包含密码哈希和登录状态管理

2. **documents** - 文档元数据表
   - 存储文档基本信息（标题、文件名、大小、类型等）
   - 关联上传用户
   - 支持软删除

3. **document_content** - 文档内容表
   - 存储文档实际内容
   - 支持MySQL FULLTEXT索引进行全文搜索
   - 存储纯文本版本以提高搜索效率

4. **tags** - 标签表
   - 支持自定义标签和颜色
   - 用于文档分类管理

5. **document_tags** - 文档标签关联表
   - 多对多关系表
   - 支持一个文档多个标签

6. **search_history** - 搜索历史表
   - 记录用户搜索行为
   - 支持搜索分析和优化

7. **system_config** - 系统配置表
   - 存储系统可配置参数
   - 支持运行时配置修改

### 视图说明

- **document_details** - 文档详细信息视图
  - 聚合显示文档完整信息
  - 包含上传者信息和标签信息

## 默认数据

### 默认管理员账户
- 用户名：`admin`
- 密码：`admin123`（在应用层进行bcrypt哈希）
- 邮箱：`admin@localhost`

### 默认标签
- 工作（红色 #FF6B6B）
- 学习（青色 #4ECDC4）
- 项目（蓝色 #45B7D1）
- 其他（绿色 #96CEB4）

### 系统配置
- 最大文件大小：50MB
- 支持的文件类型：pdf, doc, docx, txt, ppt, pptx, xls, xlsx
- 默认存储路径：`./uploads`

## 索引优化

- 用户表：username, email, role
- 文档表：title, filename, file_type, uploaded_by, upload_time
- 内容表：FULLTEXT索引支持中文全文搜索
- 搜索历史：user_id, search_time, query_text

## 注意事项

1. **字符集**：使用utf8mb4支持完整的UTF-8字符集
2. **存储引擎**：使用InnoDB支持事务和外键约束
3. **全文搜索**：确保MySQL版本支持FULLTEXT索引
4. **权限设置**：确保应用有数据库访问权限
5. **文件存储**：需要手动创建uploads目录并设置写权限

## 版本信息

- 当前版本：1.0
- 兼容MySQL：5.7+
- 字符集：utf8mb4_unicode_ci