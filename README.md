# 知识库搜索系统

一个功能完整的本地知识库搜索系统桌面应用程序，基于PySide6开发，支持多种文档格式的上传和全文搜索。

## 功能特性

### 核心功能
- **用户认证**：用户登录/登出，支持管理员和普通用户两种角色
- **文档上传**：支持PDF、Word、Excel、PowerPoint、TXT等多种格式
- **全文搜索**：基于MySQL FULLTEXT索引的高效全文搜索
- **标签管理**：自定义标签，支持文档分类
- **文档管理**：查看、编辑、下载、删除文档
- **搜索历史**：记录用户搜索行为

### 技术特性
- 基于PySide6的现代化GUI界面
- SQLAlchemy ORM进行数据库操作
- 支持MySQL数据库
- 模块化架构设计
- 完善的日志系统

## 系统要求

- Python 3.8+
- MySQL 5.7+
- Windows / macOS / Linux

## 安装部署

### 1. 克隆项目

```bash
git clone <repository-url>
cd Know
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置数据库

编辑 `config/config.json` 文件，修改数据库连接信息：

```json
{
    "database": {
        "host": "localhost",
        "port": 3306,
        "database": "knowledge_base",
        "username": "root",
        "password": "your_password"
    }
}
```

### 4. 初始化数据库

```bash
mysql -u root -p < sql/init_database.sql
```

或者手动执行：

```sql
SOURCE sql/001_create_tables.sql;
```

### 5. 创建必要目录

```bash
mkdir -p uploads logs temp
```

## 使用说明

### 启动应用

```bash
python main.py
```

### 默认管理员账号

- 用户名：`admin`
- 密码：`admin123`

### 主要功能使用

#### 1. 上传文档
- 点击侧边栏的"上传文档"
- 拖放文件到上传区域或点击"选择文件"
- 填写文档标题、描述和标签
- 点击"开始上传"

#### 2. 搜索文档
- 点击侧边栏的"搜索文档"
- 输入搜索关键词
- 可使用高级筛选（文件类型、标签等）
- 查看搜索结果和摘要

#### 3. 管理文档
- 点击侧边栏的"文档列表"
- 查看所有文档
- 查看详情、编辑、下载或删除文档

#### 4. 标签管理
- 点击侧边栏的"标签管理"
- 创建新标签，设置颜色和描述
- 编辑或删除现有标签

## 项目结构

```
Know/
├── config/              # 配置文件
│   └── config.json
├── logs/                # 日志文件
├── sql/                 # 数据库脚本
│   ├── 001_create_tables.sql
│   ├── init_database.sql
│   └── README.md
├── src/                 # 源代码
│   ├── config.py        # 配置模块
│   ├── database/        # 数据库连接
│   │   └── connection.py
│   ├── models/          # 数据模型
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── user.py
│   │   ├── document.py
│   │   ├── tag.py
│   │   ├── search_history.py
│   │   └── system_config.py
│   ├── parsers/         # 文档解析器
│   │   ├── __init__.py
│   │   ├── base_parser.py
│   │   ├── parser_factory.py
│   │   ├── pdf_parser.py
│   │   ├── docx_parser.py
│   │   ├── txt_parser.py
│   │   ├── pptx_parser.py
│   │   └── xlsx_parser.py
│   ├── services/        # 业务逻辑层
│   │   ├── __init__.py
│   │   ├── base_service.py
│   │   ├── user_service.py
│   │   ├── document_service.py
│   │   ├── search_service.py
│   │   └── tag_service.py
│   ├── ui/              # UI界面
│   │   ├── __init__.py
│   │   ├── login_window.py
│   │   ├── main_window.py
│   │   ├── sidebar.py
│   │   └── content_area.py
│   ├── utils/           # 工具类
│   │   ├── __init__.py
│   │   ├── config_manager.py
│   │   ├── logger.py
│   │   ├── file_utils.py
│   │   └── security_utils.py
│   └── widgets/         # 自定义组件
│       ├── __init__.py
│       ├── base_page.py
│       ├── search_page.py
│       ├── upload_page.py
│       ├── documents_page.py
│       ├── tags_page.py
│       ├── history_page.py
│       └── settings_page.py
├── temp/                # 临时文件
├── uploads/             # 上传文件存储
├── main.py              # 主入口
├── requirements.txt     # 依赖列表
└── 功能.txt             # 功能需求文档
```

## 配置说明

### 数据库配置

在 `config/config.json` 中配置数据库连接：

```json
{
    "database": {
        "host": "localhost",
        "port": 3306,
        "database": "knowledge_base",
        "username": "root",
        "password": "",
        "charset": "utf8mb4",
        "pool_size": 10,
        "max_overflow": 20
    }
}
```

### 存储配置

```json
{
    "storage": {
        "local_path": "./uploads",
        "network_path": "",
        "enable_network_storage": false,
        "max_file_size": 52428800,
        "allowed_extensions": ["pdf", "doc", "docx", "txt", "ppt", "pptx", "xls", "xlsx"]
    }
}
```

### UI配置

```json
{
    "ui": {
        "theme": "light",
        "window_size": [1200, 800],
        "font_family": "Microsoft YaHei",
        "font_size": 10,
        "primary_color": "#007ACC"
    }
}
```

## 开发说明

### 代码规范

- 遵循PEP 8代码规范
- 使用类型注解
- 添加文档字符串
- 模块化设计

### 添加新功能

1. 在 `src/models/` 中添加数据模型
2. 在 `src/services/` 中添加业务逻辑
3. 在 `src/widgets/` 中添加UI组件
4. 在 `src/ui/content_area.py` 中注册新页面

## 常见问题

### 数据库连接失败

检查 `config/config.json` 中的数据库配置是否正确，确保MySQL服务正在运行。

### 文档解析失败

确保安装了所有依赖库：

```bash
pip install pdfplumber python-docx python-pptx openpyxl
```

### 上传文件失败

检查 `uploads` 目录是否存在且有写权限。

## 技术支持

如有问题，请提交Issue或联系开发团队。

## 许可证

MIT License