# 🎬 剧浪 Julang v2.0.0

> 一个现代化短剧平台全栈项目 — 后端 FastAPI，前端 Vue 3，Docker Compose 一键部署。

[![Docker](https://img.shields.io/badge/Docker-ready-blue.svg)]()
[![Python](https://img.shields.io/badge/Python-3.11%2B-green.svg)]()
[![Vue](https://img.shields.io/badge/Vue-3.x-brightgreen.svg)]()
[![FastAPI](https://img.shields.io/badge/FastAPI-latest-teal.svg)]()

---

## ✨ 功能特性

### 👥 用户端
- 手机号注册 / 登录
- 首页热度 TOP 5 + 最新上架
- 剧集详情 & 选集播放
- 收藏短剧
- 评论互动（含敏感词自动审核）

### 🛡️ 敏感词 L1 自动封禁
- 24 小时内累计 3 次 L1 违禁词命中 → **自动封禁 24 小时**
- 封禁期间：允许登录（查看状态），写操作（评论/收藏）全部拦截
- 到期自动恢复（下次登录时触发）
- Admin 可手动解封 / 批量操作

### 🎛️ 后台管理（30+ 端点）
- **仪表盘**：数据概览 + 审核统计 + 风控面板
- **剧集管理**：CRUD + 批量上下架
- **用户管理**：查看 warn_count / banned_until + 批量封解封
- **评论管理**：三色 tab（待审/通过/拒绝）+ 批量
- **敏感词管理**：L1/L2 分级 + 批量
- **操作日志**：管理员所有操作可追溯

### 🎨 前端亮点
- 深紫黑主题 + 粉紫青蓝三色渐变
- Hero 两栏布局 + AI 自动生成封面
- 横向滚动热度榜 + 圆形排名徽章
- Element Plus 组件库 + Pinia 状态管理

---

## 🏗️ 技术栈

```
┌─────────────────────────────────────────────────┐
│  前端                │  后端                      │
├──────────────────────┼───────────────────────────┤
│  Vue 3 + TS         │  FastAPI + Pydantic       │
│  Vite               │  SQLAlchemy + Alembic      │
│  Element Plus       │  PostgreSQL 16             │
│  Pinia + Vue Router │  Redis 7                  │
│  Axios              │  psycopg2-binary           │
├──────────────────────┴───────────────────────────┤
│  Docker Compose · Nginx (SPA 反代)               │
└─────────────────────────────────────────────────┘
```

---

## 🚀 快速开始

### 环境要求
- Docker Desktop
- Windows / macOS / Linux

### 一键启动

```bash
# 1. 克隆项目
git clone https://github.com/1yangxiaonan/julang.git
cd julang

# 2. 启动 4 个容器（Postgres + Redis + Backend + Frontend）
docker compose up -d

# 3. 初始化数据库 + 种子数据
docker compose exec -T backend alembic upgrade head
docker compose exec -T backend python seed.py

# 完成！访问：
#   🌐 前端:    http://localhost:8080
#   🔧 后端API: http://localhost:18000
#   📖 Swagger: http://localhost:18000/docs
```

### 默认账号

| 角色 | 手机号 | 密码 |
|------|--------|------|
| 🎭 Admin | `13800000000` | `admin123456` |
| 👤 普通用户 | `13900000001` | `123456` |

---

## 📦 项目结构

```
julang/
├── backend/                    # FastAPI 后端
│   ├── app/
│   │   ├── api/v1/             # API 路由层
│   │   │   ├── admin.py        # 后台管理 30+ 端点
│   │   │   ├── auth.py         # 注册/登录/me
│   │   │   ├── comments.py     # 评论（含敏感词三档分流）
│   │   │   ├── dramas.py       # 剧集列表/详情/播放
│   │   │   ├── favorites.py   # 收藏
│   │   │   └── home.py         # 首页聚合
│   │   ├── core/               # 核心配置
│   │   │   ├── config.py       # WARN_THRESHOLD=3, BAN_HOURS=24
│   │   │   ├── database.py     # SQLAlchemy Session
│   │   │   └── deps.py         # 认证 + 封禁检查 + 自动恢复
│   │   ├── models/__init__.py  # 8 张 ORM 表
│   │   ├── services/
│   │   │   ├── content_moderation.py  # L1/L2 敏感词扫描 + 自动封禁
│   │   │   └── admin_logger.py        # @log_admin_action 装饰器
│   │   └── main.py
│   ├── alembic/                # 数据库迁移
│   ├── seed.py                 # 种子数据（10 剧 / 316 集 / 敏感词）
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/                   # Vue 3 前端
│   ├── src/
│   │   ├── api/                # HTTP 请求层
│   │   ├── router/             # Vue Router
│   │   ├── stores/             # Pinia store
│   │   ├── styles/global.css   # 主题 CSS 变量
│   │   ├── views/
│   │   │   ├── Home.vue        # 首页（Hero + 分类 + TOP 5 + 最新）
│   │   │   ├── DramaDetail.vue # 剧集详情
│   │   │   ├── Player.vue      # 播放器
│   │   │   └── admin/          # 后台管理 7 个页面
│   │   └── App.vue
│   ├── Dockerfile (nginx)
│   └── vite.config.ts
│
├── deploy/nginx/frontend.conf  # Nginx SPA 配置
├── docker-compose.yml
└── .gitignore
```

---

## 🗄️ 数据库表（8 张）

| 表名 | 说明 |
|------|------|
| `users` | 用户（含 warn_count / warn_first_at / banned_until / ban_reason） |
| `dramas` | 剧集 |
| `episodes` | 集数 |
| `comments` | 评论 |
| `favorites` | 收藏 |
| `sensitive_words` | 敏感词库（level=1 高危 / level=2 疑似） |
| `warn_records` | 用户 L1 命中历史（封禁判断依据） |
| `admin_action_logs` | 管理员操作日志 |

---

## 🚫 L1 自动封禁流程

```
用户发评论含 L1 违禁词
  │
  ├─ scan_text() 扫描 → level=1
  │
  ├─ record_l1_warn() 写 warn_records
  │  count = SELECT COUNT(*) FROM warn_records
  │           WHERE user_id=X AND created_at >= NOW() - 24h
  │
  ├─ count < 3 → 400 L1_BLOCKED
  │  提示 "累计 N/3 次警告，请遵守社区规范"
  │
  └─ count >= 3 → User.status = "banned"
                  User.banned_until = NOW() + 24h
                  → 403 BANNED_BY_WARN
                  前端跳登录并显示封禁状态

登录时自动检查：
  IF status=banned AND banned_until < NOW():
    status = "active", banned_until = NULL  ← 自动恢复
```

---

## 🛠️ 常用命令

```bash
# 启停
docker compose up -d
docker compose down

# 查看日志
docker compose logs -f backend
docker compose logs -f frontend

# 重建
docker compose up -d --build

# 数据库
docker compose exec -T postgres psql -U julang -d julang
docker compose exec -T backend alembic upgrade head

# 种子数据
docker compose exec -T backend python seed.py

# 前端构建（开发时）
cd frontend && npm run dev
```

---

## 📝 License

MIT License

---

<p align="center">
  Made with ❤️ by 剧浪 Julang Team
</p>
