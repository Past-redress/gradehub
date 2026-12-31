# GradeHub 大学成绩管理系统

GradeHub 是一个面向高校教务场景的成绩管理平台，覆盖 **教务管理员、授课教师、在校学生** 三类角色，贯穿专业与班级建设、课程与教学班编排、学生名单同步、教师成绩填报、教务审核发布、成绩单查询和教学质量分析等核心业务。

- 后端：Spring Boot 4.2.1 + Java 21 + Spring Data JPA + Spring Security + MySQL 8 / H2
- 前端：Vue 3.5 + Vue Router 5 + Vite 8 + ECharts 6 + Axios
- 部署：Docker Compose（MySQL 8.4 + 后端 + Nginx 前端）
- 测试数据：4 个专业、12 个行政班、16 名教师、120 名学生、24 门课程、108 个教学班、1080 条选课记录
- 源码仓库：[Past-redress/gradehub](https://github.com/Past-redress/gradehub)
- 容器验证：[`.github/workflows/docker-verify.yml`](.github/workflows/docker-verify.yml) 在 GitHub Actions 中构建并启动完整 Compose 栈，工作流已成功运行

---

## 1. 主要功能

| 角色 | 功能 |
| --- | --- |
| 教务管理员 | 数据总览、专业管理、班级管理、教师管理、学生管理、课程管理、教学班管理、成绩审核与发布、教学质量分析 |
| 授课教师 | 教学工作台、查看本人教学班、录入平时/期末成绩、保存草稿、提交成绩、查看教学班统计与完成进度 |
| 在校学生 | 学业首页、按学期查询成绩单、打印成绩单、GPA 趋势、成绩分布、课程类别统计、优势课程与待提升课程 |

核心业务规则：

1. 教务管理员新建教学班后，系统按行政班名单自动同步选课学生，后续可手动重新同步；已提交成绩的教学班不可再修改或同步名单。
2. 成绩流程为 `DRAFT（录入中）→ SUBMITTED（待审核）→ PUBLISHED（已发布）`；管理员可将已提交成绩发布，或将非草稿成绩退回至草稿。
3. 总评成绩固定按 `平时成绩 × 30% + 期末成绩 × 70%` 计算，保留 1 位小数；绩点按 `1 + (总评成绩 - 60) / 10` 线性换算并四舍五入到 2 位小数（60 分为 1.00、61 分为 1.10、61.5 分为 1.15、70 分为 2.00、100 分为 5.00，低于 60 分为 0），总绩点按课程学分加权平均。
4. 学生只能看到 `PUBLISHED` 状态教学班的成绩；教师只能操作本人授课的教学班。
5. 登录令牌为 256 位安全随机令牌，服务端只保存 SHA-256 哈希，默认有效期 12 小时；密码使用 BCrypt 存储。

## 2. 项目结构

```text
gradehub/
├─ backend/                     Spring Boot 后端工程
│  ├─ src/main/java/...         controller / service / repository / domain / dto / security
│  ├─ src/main/resources/       application.yml、application-dev.yml、application-mysql.yml
│  ├─ Dockerfile
│  └─ pom.xml
├─ frontend/                    Vue 3 前端工程
│  ├─ src/api/                  Axios 接口封装
│  ├─ src/views/                管理员端、教师端、学生端页面
│  ├─ src/components/           布局、弹窗、分页、图表、状态标签等通用组件
│  ├─ src/styles/               全局样式与响应式样式
│  ├─ src/utils/                格式化、图表配置、业务常量
│  ├─ src/router/               路由与角色守卫
│  ├─ src/stores/               认证状态
│  ├─ nginx.conf
│  └─ Dockerfile
├─ database/
│  ├─ 00_create_database.sql    创建 gradehub 数据库
│  ├─ 01_schema.sql             建表语句
│  ├─ 02_data.sql               测试数据
│  └─ generate_seed.py          测试数据生成脚本（便于复现/扩展）
├─ docker/
│  └─ db-init.sql               MySQL 容器初始化入口（统一 utf8mb4 后导入三份脚本）
├─ scripts/                    浏览器冒烟、测试数据与报告排版脚本
├─ docs/screenshots/            系统运行截图
├─ .github/workflows/           Docker Compose CI 验证
├─ docker-compose.yml
├─ .env.example
└─ README.md
```

> 说明：`docs/` 保存开发过程中的运行截图和报告排版素材；按课程提交要求生成的源码压缩包不包含该目录，避免超过 2 MB 限制，运行截图已嵌入设计报告。

## 3. 本地运行

### 3.1 环境要求

- JDK 21
- Node.js 20.19+ / 22.12+（推荐 Node.js 24）
- pnpm 11（`corepack enable` 后可自动启用）
- 可选：MySQL 8.x（不配置时默认使用 H2 内存数据库，便于快速运行）
- 可选：Docker Desktop（用于容器化部署）

### 3.2 一键启动开发环境（H2）

后端默认使用 `dev` profile，连接 H2 内存数据库并在启动时自动导入 `database/01_schema.sql` 和 `database/02_data.sql`。

```powershell
# 终端 1：启动后端（Windows）
cd backend
.\mvnw.cmd spring-boot:run

# 终端 2：启动前端
cd frontend
pnpm install
pnpm dev
```

访问 `http://localhost:5173`。前端开发服务器将 `/api` 代理到 `http://localhost:8080`。

Linux/macOS 后端启动命令为 `./mvnw spring-boot:run`。

### 3.3 使用 MySQL 运行

```bash
# 1. 创建数据库并导入结构与测试数据
mysql -uroot -p < database/00_create_database.sql
mysql -uroot -p gradehub < database/01_schema.sql
mysql -uroot -p gradehub < database/02_data.sql

# 2. 启动后端
cd backend
DB_URL='jdbc:mysql://localhost:3306/gradehub?useUnicode=true&characterEncoding=utf8&serverTimezone=Asia/Shanghai&allowPublicKeyRetrieval=true&useSSL=false' \
DB_USERNAME=gradehub \
DB_PASSWORD=gradehub123 \
SPRING_PROFILES_ACTIVE=mysql \
./mvnw spring-boot:run
```

PowerShell 中可先将数据库脚本导入：

```powershell
mysql -uroot -p --default-character-set=utf8mb4 --execute="SOURCE database/00_create_database.sql"
mysql -uroot -p --default-character-set=utf8mb4 --execute="SOURCE database/01_schema.sql"
mysql -uroot -p --default-character-set=utf8mb4 --execute="SOURCE database/02_data.sql"
```

Windows PowerShell 设置环境变量后启动：

```powershell
cd backend
$env:SPRING_PROFILES_ACTIVE = "mysql"
$env:DB_URL = "jdbc:mysql://localhost:3306/gradehub?useUnicode=true&characterEncoding=utf8&serverTimezone=Asia/Shanghai&allowPublicKeyRetrieval=true&useSSL=false"
$env:DB_USERNAME = "gradehub"
$env:DB_PASSWORD = "gradehub123"
.\mvnw.cmd spring-boot:run
```

> 请确保 MySQL 中存在 `gradehub` 用户并具备 `gradehub` 数据库权限。可按需修改 `DB_URL`、`DB_USERNAME`、`DB_PASSWORD`。

### 3.4 Docker Compose 部署

```bash
cp .env.example .env        # 可按需修改数据库密码
docker compose up -d --build --wait
```

访问：

- 系统前端：`http://localhost:8088`
- 后端接口：`http://localhost:8080`
- MySQL：仅在 Compose 内部网络开放，不占用宿主机 3306 端口

常用命令：

```bash
docker compose ps
docker compose logs -f backend
docker compose down          # 停止容器，保留数据卷
docker compose down -v       # 停止并删除数据库数据卷
```

说明：数据库初始化脚本只在首次创建 `mysql_data` 数据卷时执行；若修改了 SQL 脚本，需要执行 `docker compose down -v` 后重新启动。MySQL 容器初始化由 `docker/db-init.sql` 统一设置 `utf8mb4` 会话字符集，再按顺序 `SOURCE` 三份 SQL，避免官方镜像命令行客户端默认字符集导致中文双重编码；H2 开发模式仍直接使用同一份 01/02 脚本。生产环境请务必修改 `.env` 中的默认密码。

本机已使用 Docker Desktop 4.103.0、Docker Engine 29.10.2、Docker Compose v5.8.1 与 WSL 3.0.5 实测：`docker compose up -d --build --wait` 返回成功，`db`、`backend`、`frontend` 三个服务均为 healthy；前端 `http://localhost:8088`、后端 `http://localhost:8080` 可用。

## 4. 演示账号

| 角色 | 账号 | 密码 |
| --- | --- | --- |
| 教务管理员 | `admin` | `Admin@123` |
| 授课教师 | `T2023001` | `Teacher@123` |
| 在校学生 | `2024010101` | `Student@123` |

> 首次体验时可在登录页“演示账号”区域通过下拉框选择角色并自动填入账号与密码。教师账号还可使用其他教师工号登录，学生账号可使用其他学号登录；所有种子用户初始密码规则一致（管理员 `Admin@123`、教师 `Teacher@123`、学生 `Student@123`）。

## 5. 测试数据

种子数据位于 `database/02_data.sql`，由 `database/generate_seed.py` 生成，包含：

- 4 个专业：计算机科学与技术、软件工程、人工智能、数据科学与大数据技术
- 12 个行政班（4 个专业 × 3 个年级）
- 120 名在读学生、16 名教师、1 名教务管理员
- 24 门课程（必修、选修、实践）
- 108 个教学班（含 84 个已发布、12 个待审核、12 个草稿）
- 1080 条选课记录，其中 1032 条已登记总评成绩；当前 840 条已发布最终成绩，含 44 条不及格记录
- 已发布成绩平均分约 72.5，整体及格率约 94.8%

如需重新生成：

```bash
python database/generate_seed.py
```

## 6. 接口概览

后端统一返回 JSON，登录成功后请求携带：

```http
Authorization: Bearer <token>
```

主要接口：

| 模块 | 接口示例 |
| --- | --- |
| 认证 | `POST /api/auth/login`、`GET /api/auth/me`、`POST /api/auth/logout`、`PUT /api/auth/password` |
| 管理员基础数据 | `/api/admin/majors`、`/api/admin/classes`、`/api/admin/teachers`、`/api/admin/students`、`/api/admin/courses` |
| 管理员教学班 | `GET/POST/PUT/DELETE /api/admin/offerings`、`POST /api/admin/offerings/{id}/sync-students` |
| 成绩审核 | `GET /api/admin/offerings/{id}/grades`、`POST /api/admin/offerings/{id}/publish`、`POST /api/admin/offerings/{id}/reopen` |
| 教务分析 | `GET /api/admin/dashboard`、`GET /api/admin/analytics` |
| 教师端 | `GET /api/teacher/dashboard`、`GET /api/teacher/offerings`、`GET/PUT /api/teacher/offerings/{id}/grades`、`POST /api/teacher/offerings/{id}/submit` |
| 学生端 | `GET /api/student/dashboard`、`GET /api/student/transcript?semester=`、`GET /api/student/analytics` |
| 元数据 | `GET /api/meta/options` |

## 7. 测试与验证

```bash
# 后端编译
cd backend
./mvnw -q -DskipTests package          # Windows: .\mvnw.cmd -q -DskipTests package
cd ..

# 前端构建
cd frontend
pnpm install
pnpm build
cd ..

# 浏览器冒烟测试（需本机安装 Chrome/Edge，并先启动前后端；从项目根目录执行）
node scripts/ui_capture.mjs

# 针对 Docker 部署执行同一套浏览器冒烟测试（输出位置可自行调整）
UI_BASE_URL=http://127.0.0.1:8088 UI_API_URL=http://127.0.0.1:8088 \
  node scripts/ui_capture.mjs
```

测试结果摘要：

- 后端在 H2、本机 MySQL 8.0.45 与容器 MySQL 8.4.13 三种环境下均完成启动与接口验证；
- 前端生产构建成功，14 个页面通过浏览器冒烟测试，无控制台错误和异常 HTTP 响应；
- 390px 宽度移动端无页面级横向溢出；
- MySQL 种子数据导入成功，各表数据规模与统计结果一致；
- Docker Compose 全栈已实际构建并启动，三个服务均为 healthy；在容器环境重新执行 14 个页面的浏览器冒烟测试，结果同样为 0 个控制台错误、0 个异常 HTTP 响应；
- 容器 MySQL 的 `sys_user.real_name` 与 `student.status` 中文字符串经 HEX 检查为正确 UTF-8 编码，管理员、教师、学生登录和成绩单查询均正常；
- `GradeCalculatorTest` 覆盖 30%/70% 权重、61.5 分→1.15 绩点、低于 60 分为 0、100 分为 5.00 等边界；后端在 H2、独立 MySQL 8.0 与 Docker MySQL 8.4 下均完成重新验证。

## 8. 说明

- 本项目为课程设计作品，用于教学演示与学习交流。
- `.env`、构建产物、依赖目录已排除在 Git 版本控制之外。
- Docker Compose 配置使用 MySQL 8.4、Nginx 1.27、Node 24、Maven 3.9 与 Temurin JDK 21 官方/通用镜像；首次构建需有可用网络环境。
