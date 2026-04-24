# 青心·课堂 (QingXin Classroom)

> 让科学、坦然的性教育，照亮每一间教室。

[![CI](https://github.com/2182977liu-bit/qx-classroom/actions/workflows/ci.yml/badge.svg)](https://github.com/2182977liu-bit/qx-classroom/actions/workflows/ci.yml)
[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL_3.0-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)
[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC_BY--NC--SA_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc-sa/4.0/)

## 📖 项目简介

**青心·课堂**是一个专为中小学教师设计的课堂教学公益平台，帮助教师科学、便利地在课堂上开展性教育。项目以"大屏演示+学生匿名互动"为核心，提供标准化课件、多媒体资源和安全可控的课堂互动工具。

### ✨ 核心功能

- **📚 课件资源库** — 分年级、分主题的即用型课件包，支持教师自定义
- **📺 课堂演示模式** — 投屏自适应布局，板书标注和授课提示
- **💬 匿名互动系统** — 学生扫码进入，匿名提问，教师审核后投屏
- **🗳️ 投票与反馈** — 实时掌握学生理解情况
- **🔒 安全可控** — 教师实名制，学生零信息采集，下课即焚

## 🏗️ 技术架构

```
┌─────────────────────────────────────────────────┐
│                  客户端层                        │
│  ┌──────────────────┐  ┌──────────────────────┐ │
│  │  教师端 (Vue 3)   │  │  学生端 (轻量 H5)     │ │
│  │  Vite + TS +      │  │  原生 HTML/JS         │ │
│  │  Pinia + Router   │  │  WebSocket 实时交互    │ │
│  └────────┬─────────┘  └──────────┬───────────┘ │
├───────────┼───────────────────────┼─────────────┤
│           │    Nginx 反向代理      │              │
│           └──────────┬────────────┘              │
├──────────────────────┼──────────────────────────┤
│                  服务层                          │
│  ┌───────────────────┴───────────────────────┐  │
│  │         FastAPI 后端服务                   │  │
│  │  REST API + WebSocket + 敏感词过滤         │  │
│  └───────────────────┬───────────────────────┘  │
├──────────────────────┼──────────────────────────┤
│                  数据层                          │
│  ┌──────────┐  ┌─────┴──────┐  ┌────────────┐  │
│  │ PostgreSQL│  │   Redis    │  │  OSS/CDN   │  │
│  └──────────┘  └────────────┘  └────────────┘  │
└─────────────────────────────────────────────────┘
```

| 模块           | 技术选型                                          |
| -------------- | ------------------------------------------------- |
| 教师大屏前端   | Vue 3 + TypeScript + Element Plus + Vite           |
| 学生移动端     | 轻量 H5，原生 HTML/CSS/JS                          |
| 服务端         | Python FastAPI + WebSocket                         |
| 数据存储       | PostgreSQL + Redis                                 |
| 内容安全       | DFA 敏感词过滤 + 人工审核                           |
| DevOps         | Docker Compose + GitHub Actions CI/CD              |

## 🚀 快速开始

### 环境要求

- Docker & Docker Compose
- Node.js 20+ (前端开发)
- Python 3.12+ (后端开发)

### 使用 Docker Compose 启动（推荐）

```bash
# 克隆仓库
git clone https://github.com/2182977liu-bit/qx-classroom.git
cd qx-classroom

# 复制环境变量
cp .env.example .env

# 启动所有服务
docker compose up -d

# 查看日志
docker compose logs -f
```

服务启动后：
- 教师端：http://localhost:3000
- 学生端：http://localhost:8080
- 后端 API：http://localhost:8000/docs
- API 文档：http://localhost:8000/redoc

### 本地开发

#### 后端

```bash
cd backend
pip install -r requirements/dev.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

#### 前端

```bash
cd frontend
pnpm install
pnpm dev
```

#### 学生端

```bash
cd student-h5
# 使用任意静态服务器，如：
python -m http.server 8080
```

## 📁 项目结构

```
qx-classroom/
├── backend/                  # FastAPI 后端
│   ├── app/
│   │   ├── api/              # API 路由
│   │   ├── models/           # 数据库模型
│   │   ├── schemas/          # Pydantic Schema
│   │   ├── services/         # 业务逻辑
│   │   ├── websocket/        # WebSocket 实时通信
│   │   ├── filters/          # 敏感词过滤
│   │   └── utils/            # 工具函数
│   ├── tests/                # 测试
│   └── alembic/              # 数据库迁移
├── frontend/                 # Vue 3 教师端
│   └── src/
│       ├── api/              # API 接口封装
│       ├── views/            # 页面视图
│       ├── stores/           # Pinia 状态管理
│       ├── composables/      # 组合式函数
│       └── components/       # 组件
├── student-h5/               # 学生端 H5
├── docker/                   # Docker 配置
├── .github/workflows/        # CI/CD
└── docker-compose.yml        # 开发环境编排
```

## 🗺️ 实施路线图

### 阶段一：MVP 核心闭环
- [x] 课件库基础框架
- [x] 教师端投屏演示
- [x] 学生端匿名提问与教师审核投屏
- [x] 基础权限与课堂房间码逻辑

### 阶段二：内容与体验增强
- [ ] 完善标准课件包（至少覆盖 3 个年级）
- [ ] 互动投票、课堂反馈功能
- [ ] 教师自定义课件编辑器
- [ ] 敏感词过滤与安全审核链

### 阶段三：社区与扩展
- [ ] 教师反馈系统与教学日志
- [ ] 课件贡献与审核流程
- [ ] 校本资源库功能与多端适配

## 🤝 参与贡献

我们欢迎各种形式的贡献！请阅读 [贡献指南](CONTRIBUTING.md) 了解详情。

### 贡献流程

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: 添加某功能'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 发起 Pull Request

**注意**：参与贡献前请先签署 [CLA](CLA.md)。

## 📜 开源许可

- **代码**：[AGPL-3.0](LICENSE)
- **课件、插图、文档**：[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)

## 📞 联系我们

- **项目仓库**：[https://github.com/2182977liu-bit/qx-classroom](https://github.com/2182977liu-bit/qx-classroom)
- **反馈与交流**：teacher-feedback@example.org
- **安全漏洞报告**：security@example.org（非公开）

---

> 让科学、坦然的性教育，照亮每一间教室。 💚
