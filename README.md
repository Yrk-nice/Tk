# 政企智能舆情分析报告生成智能体应用系统

本项目是一个基于 Python Flask 框架开发的政企智能舆情分析系统，前端采用 Layui 框架实现响应式设计。系统支持用户管理、权限控制、舆情数据实时搜索、动态采集与深度分析入库等功能。

## 📌 目录

- [功能特性](#功能特性)
- [技术栈](#技术栈)
- [环境要求](#环境要求)
- [快速开始](#快速开始)
- [项目结构](#项目结构)
- [使用说明](#使用说明)
- [数据库设计](#数据库设计)

## ✨ 功能特性

*   **用户认证与权限管理**
    *   用户登录（加密存储）
    *   基于角色的权限控制（管理员/普通用户）
    *   用户管理（增删查改）
*   **系统设置**
    *   动态配置系统名称与 Logo
*   **舆情搜索**
    *   集成百度新闻搜索接口
    *   实时展示搜索结果（标题、摘要、来源、时间、封面）
*   **数据采集管理**
    *   **动态采集**：支持自定义关键字进行全网新闻采集
    *   **实时进度**：前端动态进度条展示采集状态
    *   **橱窗展示**：采集结果以卡片形式直观展示
    *   **深度采集**：一键提取新闻详情页正文内容
    *   **批量入库**：支持多选数据批量保存至本地数据库

## 🛠 技术栈

*   **后端**：Python 3, Flask, SQLAlchemy, Flask-Login
*   **前端**：HTML5, CSS3, Layui (v2.13.2), jQuery
*   **数据库**：SQLite (开发环境/轻量级部署)
*   **爬虫工具**：Requests, BeautifulSoup4, Brotli

## ⚙️ 环境要求

*   Windows / Linux / macOS
*   Python 3.8+
*   Pip 包管理工具

## 🚀 快速开始

1.  **克隆项目**
    ```bash
    git clone <repository_url>
    cd Tk
    ```

2.  **创建并激活虚拟环境**
    ```bash
    # Windows
    python -m venv venv
    .\venv\Scripts\activate

    # Linux/macOS
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **安装依赖**
    ```bash
    pip install -r requirements.txt
    ```

4.  **初始化数据库**
    ```bash
    python init_db.py
    ```
    *此命令将创建 `instance/app.db` 数据库文件，并生成默认管理员账号：`admin` / `admin123`*

5.  **运行应用**
    ```bash
    python run.py
    ```

6.  **访问系统**
    打开浏览器访问 `http://127.0.0.1:5000`

## 📂 项目结构

```
Tk/
├── app/
│   ├── admin/          # 后台管理蓝图 (用户、设置、采集)
│   ├── auth/           # 认证蓝图 (登录、退出)
│   ├── main/           # 主业务蓝图 (仪表盘)
│   ├── models.py       # 数据库模型定义
│   └── __init__.py     # 应用工厂函数
├── static/
│   └── layui/          # Layui 前端资源
├── templates/
│   ├── admin/          # 后台管理页面模板
│   ├── base.html       # 基础布局模板
│   ├── index.html      # 仪表盘模板
│   └── login.html      # 登录页模板
├── tools/
│   └── baidu_scraper.py # 百度新闻采集工具模块
├── instance/           # 数据库存储目录
├── requirements.txt    # 项目依赖列表
├── config.py           # 配置文件
├── init_db.py          # 数据库初始化脚本
├── run.py              # 项目启动脚本
└── README.md           # 项目说明文档
```

## 📖 使用说明

### 1. 登录系统
*   **默认管理员**：用户名 `admin`，密码 `admin123`
*   **普通用户**：需由管理员在后台添加

### 2. 数据采集流程
1.  进入 **“数据采集管理”** 菜单。
2.  在顶部输入框输入关键字（如“企业舆情”）。
3.  点击 **“开始采集”**，等待进度条完成。
4.  在下方结果列表中查看新闻卡片。
5.  点击卡片上的 **“深度采集”** 按钮获取正文内容。
6.  勾选需要保存的数据，点击右上角 **“批量保存入库”**。

## 🗄 数据库设计

### User (用户表)
| 字段名 | 类型 | 说明 |
| :--- | :--- | :--- |
| id | Integer | 主键 |
| username | String | 用户名 (唯一) |
| password_hash | String | 密码哈希值 |
| role_id | Integer | 关联角色ID |

### Role (角色表)
| 字段名 | 类型 | 说明 |
| :--- | :--- | :--- |
| id | Integer | 主键 |
| name | String | 角色名称 (admin/user) |

### CapturedNews (舆情数据表)
| 字段名 | 类型 | 说明 |
| :--- | :--- | :--- |
| id | Integer | 主键 |
| title | String | 新闻标题 |
| summary | Text | 新闻摘要 |
| source | String | 来源/时间 |
| original_url | String | 原始链接 (唯一) |
| cover_url | String | 封面图片链接 |
| content | Text | 正文内容 (深度采集) |
| is_deep_collected | Boolean | 是否已深度采集 |
| created_at | DateTime | 入库时间 |
