#!/usr/bin/env python3
"""Build the GradeHub course-design report from the school template."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from report_helpers import ReportBuilder

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent
TEMPLATE = WORKSPACE / "Java Web课程设计报告模板 .docx"
REPORT_ASSETS = ROOT / "docs" / "report"
CROPS = REPORT_ASSETS / "crops"
SCHEMA_FILE = ROOT / "database" / "01_schema.sql"

TOC_ENTRIES = [
    ("一 引言", 1),
    ("1.1 项目介绍", 2),
    ("1.2 系统开发环境", 2),
    ("1.3 主要技术与工具简介", 2),
    ("二 需求分析", 1),
    ("2.1 功能需求", 2),
    ("2.2 非功能需求（性能、安全性、可用性等）", 2),
    ("三 系统设计", 1),
    ("3.1 系统总体结构", 2),
    ("3.2 功能模块划分与设计", 2),
    ("3.2.1 表现层设计（接口设计）", 3),
    ("3.2.2 业务层设计（核心业务逻辑、方法实现）", 3),
    ("3.2.3 持久层设计（Mapper 接口）", 3),
    ("3.3 数据库设计", 2),
    ("3.3.1 E-R图", 3),
    ("3.3.2 数据表结构", 3),
    ("3.4 界面设计", 2),
    ("四 系统实现", 1),
    ("4.1 开发环境配置", 2),
    ("4.2 后端基础架构", 2),
    ("4.3 主要功能模块实现", 2),
    ("4.3.1 用户登录与权限认证模块", 3),
    ("4.3.2 基础数据管理模块", 3),
    ("4.3.3 教学班与成绩审核模块", 3),
    ("4.3.4 学生门户与质量分析模块", 3),
    ("4.3.5 前端交互与响应式设计", 3),
    ("五 系统测试", 1),
    ("5.1 测试环境", 2),
    ("5.2 功能测试用例及结果", 2),
    ("5.3 性能与兼容性测试（如有）", 2),
    ("六 部署与运行说明", 1),
    ("6.1 部署步骤", 2),
    ("6.2 系统运行环境要求与访问方式", 2),
    ("七 总结与展望", 1),
    ("7.1 项目总结", 2),
    ("7.2 遇到的问题及解决方法", 2),
    ("7.3 系统不足与改进方向", 2),
    ("附录", 1),
    ("附录1：主要源代码目录结构", 2),
    ("附录2：数据库建表 SQL 脚本", 2),
    ("附录3：系统运行截图", 2),
]


# ---------------------------------------------------------------------------
# 第一章 引言
# ---------------------------------------------------------------------------
def section_intro(b: ReportBuilder) -> None:
    b.h1("一 引言", new_page=False)

    b.h2("1.1 项目介绍")
    b.p(
        "大学成绩管理是高校教学运行中数据最密集、角色协同最频繁的业务之一。"
        "教务管理人员需要维护专业、行政班、教师、课程和教学班等基础数据，教师需要按教学班录入并提交成绩，"
        "学生需要查询已发布的课程成绩和学业情况。传统表格式管理容易产生名单不同步、成绩口径不一致、"
        "审核状态不透明等问题。本课程设计据此实现“GradeHub 大学成绩管理系统”，"
        "以统一的数据模型承载教学基础数据、开课名单、成绩录入审核与学业分析。"
    )
    b.p(
        "系统采用前后端分离结构，后端基于 Spring Boot 4.2.1 提供 REST 接口，前端基于 Vue 3 实现单页应用，"
        "数据层支持 H2 内存数据库开发自检与 MySQL 8 生产部署两种模式。系统面向管理员、教师和学生三类角色，"
        "分别提供基础数据管理、成绩审核发布、授课工作台、成绩录入、个人成绩单和学业质量分析等功能，"
        "并通过统一的响应模型、异常处理、参数校验和角色权限控制保证业务边界清晰。"
    )
    b.p(
        "项目围绕“可运行、可演示、可验证”的目标组织。除完整源码外，项目还提供 MySQL 建表脚本、"
        "可重复生成的测试数据脚本、Docker 编排文件、接口与环境验证结果，以及本报告中的数据库设计、"
        "功能测试和运行说明。测试数据覆盖多个专业、班级、学期、课程和成绩状态，可直接支撑三类角色的演示流程。"
    )

    b.h2("1.2 系统开发环境")
    b.p(
        "开发和验证在 Windows 11 x64 环境下完成，使用 JDK 21 与 Maven Wrapper 构建后端，"
        "使用 Node.js 24 与 pnpm 构建前端；数据库层先用 H2 的 MySQL 兼容模式进行快速验证，"
        "再用独立 MySQL 8 实例和 Docker MySQL 8.4 容器导入全量脚本进行等价性检查。"
        "最终在 Docker Desktop 与 WSL 2 环境中构建并启动完整 Compose 栈。主要软硬件环境如表 1-1 所示。"
    )
    b.table(
        caption="表1-1 系统开发与验证环境",
        headers=["类别", "环境与版本"],
        rows=[
            ("操作系统", "Windows 11 家庭版，x64，16 GB 内存"),
            ("后端运行环境", "Oracle JDK 21；Spring Boot 4.2.1；Maven Wrapper 3.10.2"),
            ("前端运行环境", "Node.js 24.21.0；pnpm 11.28.5；Vite 8.4.6"),
            ("数据库", "H2 内存数据库（MySQL 兼容模式）；MySQL 8.0.45 独立测试实例；Docker 容器 MySQL 8.4.13"),
            ("容器环境", "Docker Desktop 4.103.0；Docker Engine 29.10.2；Docker Compose v5.8.1；WSL 3.0.5"),
            ("浏览器", "Google Chrome 158.0.8127.108；Microsoft Edge 159.0.4402.78"),
            ("测试与构建工具", "浏览器 CDP 冒烟脚本、Maven 打包、pnpm 生产构建、Docker Compose、Pillow 与 python-docx"),
            ("AI 辅助工具", "DeepSeek Harness 智能体（deepseek-flash），用途见 1.3 节及随附的 AI 使用说明文件"),
        ],
        widths=[4.0, 10.5],
        font_size=9.5,
        aligns=["left", "left"],
    )

    b.h2("1.3 主要技术与工具简介")
    b.p(
        "**后端技术。** 系统后端使用 Spring Boot 4.2.1 与 Java 21。Spring MVC 负责 REST 接口分发，"
        "Spring Data JPA 负责实体映射、分页查询与动态条件检索，Spring Security 负责登录态过滤和角色授权。"
        "业务层通过 Service 完成开课同步、成绩计算、状态流转与事务边界控制，接口层只负责参数接收与结果返回。"
        "全局异常处理将参数校验、业务拒绝、越权访问、资源不存在和数据库约束冲突映射为一致的 HTTP 状态和错误信息。"
    )
    b.p(
        "**前端技术。** 前端使用 Vue 3 的组合式 API 和单文件组件，Vue Router 承担角色化路由与导航守卫，"
        "Axios 统一封装请求头、错误提示和登录失效处理。界面采用自定义的 CSS 变量、卡片与表格体系，"
        "图表由 ECharts 6 绘制，图标来自 lucide-vue-next。页面在桌面端使用侧边栏与多列响应式布局，"
        "在窄屏下折叠为抽屉菜单并保留页面级无横向滚动。"
    )
    b.p(
        "**数据与部署技术。** 数据库共 9 张业务表，使用外键、唯一约束和索引维护一致性；测试数据由 Python "
        "脚本生成固定可复现的 SQL。Docker 编排由 MySQL 8.4、Spring Boot 后端和 Nginx 前端三个服务组成，"
        "数据库首次启动时由 `docker/db-init.sql` 统一设置 utf8mb4 字符集并依次执行建库、建表和测试数据脚本。"
        "开发环境默认加载 H2 种子数据，MySQL profile 通过环境变量读取连接信息，便于容器化部署。"
    )
    b.p(
        "**AI 辅助使用说明。** 本项目在需求梳理、代码脚手架、测试数据生成、页面与文档排版、缺陷排查等环节"
        "使用了 DeepSeek Harness 中的 deepseek-flash 智能体。AI 生成内容并非直接作为结论使用，"
        "而是经过编译、接口调用、MySQL 导入和浏览器冒烟测试验证后才能进入最终版本。"
        "完整说明和对话整理见提交材料中的《AI使用说明与对话.md》。"
    )


# ---------------------------------------------------------------------------
# 第二章 需求分析
# ---------------------------------------------------------------------------
def section_requirements(b: ReportBuilder) -> None:
    b.h1("二 需求分析")

    b.h2("2.1 功能需求")
    b.p(
        "依据高校教学运行的实际分工，系统将用户划分为教务管理员、教师、学生三类角色。"
        "角色权限由服务端强制校验，前端只根据当前角色展示可访问的导航和操作。三类角色的主要职责如表 2-1 所示。"
    )
    b.table(
        caption="表2-1 角色与功能需求",
        headers=["角色", "主要功能", "业务边界"],
        rows=[
            (
                "教务管理员",
                "数据总览；专业、班级、教师、学生、课程维护；教学班创建、编辑、删除与名单同步；"
                "成绩审核发布与退回；全校教学质量分析。",
                "可查看全部基础数据与教学班；成绩只在已提交后审核发布；处于已发布状态的教学班可由管理员退回重新编辑。",
            ),
            (
                "教师",
                "授课工作台；本人教学班列表；按教学班查看学生名单和成绩；保存草稿、提交审核。",
                "只能访问本人承担教学班；只有草稿状态可以编辑成绩；提交后教师端只读，需管理员退回才能再次录入。",
            ),
            (
                "学生",
                "学业首页；成绩单；按学期筛选；学业分析。",
                "只能访问本人数据；只能看到已由教务发布的成绩，未发布、待审核和草稿成绩不可见。",
            ),
        ],
        widths=[2.3, 6.7, 5.5],
        font_size=9.0,
        aligns=["center", "left", "left"],
    )
    b.p(
        "从业务流程看，系统需要满足以下功能要求。"
    )
    b.bullet(
        "**统一身份认证与授权。** 使用账号和密码登录，成功后返回访问令牌；后续请求携带令牌并识别角色，"
        "未登录访问返回 401，角色无权访问返回 403。用户可退出登录，修改密码后旧令牌失效。"
    )
    b.bullet(
        "**教学基础数据维护。** 管理员可对专业、行政班、教师、学生和课程进行新增、修改、删除和条件查询；"
        "教师和学生的账号与业务档案保持一对一关联，业务编码具有唯一性。"
    )
    b.bullet(
        "**教学班与名单管理。** 管理员在同一学期内为课程、教师和行政班编排教学班，记录上课时间、地点、"
        "容量。教学班创建时按行政班自动同步学生名单，后续也可在草稿状态重新同步。"
    )
    b.bullet(
        "**成绩录入与审核发布。** 教师按教学班录入平时成绩、期末成绩和备注，系统实时计算总评、绩点和等级；"
        "在全部学生成绩完整后提交审核；管理员审核并发布到学生成绩单，也可退回为草稿。"
    )
    b.bullet(
        "**成绩单与学业质量分析。** 学生端提供按学期筛选的成绩单、GPA 趋势、成绩分布、课程类别统计、"
        "相对优势和需要关注的课程；管理员端提供全校成绩分布、课程质量、专业概览与学业预警名单。"
    )
    b.bullet(
        "**教学数据初始化与验证。** 系统需准备足够覆盖核心业务流程的测试数据，供不同角色登录并验证各功能页面。"
        "测试数据覆盖多个专业、多个班级、多个学期与不同成绩状态。"
    )
    b.p(
        "种子数据规模如表 2-2 所示。三个学期共设置 108 个教学班，每班 10 名学生；"
        "当前学期 36 个教学班平均分为草稿、待审核、已发布三种状态，历史学期成绩全部发布，"
        "因此系统同时具备可编辑、待审核和可查询三种典型页面场景。"
    )
    b.table(
        caption="表2-2 测试数据规模",
        headers=["数据对象", "数量", "说明"],
        rows=[
            ("登录用户", "137", "1 名管理员、16 名教师、120 名学生"),
            ("专业", "4", "覆盖不同专业方向的完整教学单位"),
            ("行政班", "12", "每个专业 3 个班级，每班 10 名学生"),
            ("教师 / 学生", "16 / 120", "教师与账号、专业关联；学生与账号、行政班关联"),
            ("课程", "24", "覆盖必修、选修、实践等类别"),
            ("教学班", "108", "三个学期各 36 个；当前学期为 12 草稿、12 待审核、12 已发布，历史学期全部已发布"),
            ("选课/成绩记录", "1080", "每个教学班 10 条选课记录"),
            ("已登记总评", "1032", "已填写总评的选课记录"),
            ("已发布总评", "840", "平均分 72.5，及格率 94.8%，其中 44 条不及格"),
        ],
        widths=[3.6, 2.5, 8.4],
        font_size=9.0,
        aligns=["left", "center", "left"],
    )

    b.h2("2.2 非功能需求（性能、安全性、可用性等）")
    b.p(
        "**安全性与完整性。** 密码使用 BCrypt 不可逆摘要保存；访问令牌只保存哈希值并设置有效期；"
        "修改密码后撤销该用户已有令牌。接口层使用 Bean Validation 校验请求字段，服务层再次检查业务归属、"
        "状态和完整性；数据库通过唯一约束、外键和索引防止重复与孤立数据。成绩只允许在草稿状态修改，"
        "提交、发布和退回均由服务端根据当前状态判定，不能依赖前端按钮的禁用状态。"
    )
    b.p(
        "**性能与可维护性。** 列表查询使用服务端分页或条件筛选，教学班、学生、教师等对象建立常用索引；"
        "批量名单同步和成绩保存放在事务边界内，避免部分成功造成数据不一致。代码按 Controller、Service、"
        "Repository、Domain、DTO 和 Security 分层，公共响应与异常处理集中管理，便于扩展和排查问题。"
    )
    b.p(
        "**可用性与交互。** 页面遵循一致的视觉层级和操作反馈：界面统一采用黑白灰中性色，以边框、字重和灰度区分层次，"
        "成功和失败通过 Toast、状态标签、空状态和确认对话框表达；删除、发布、退回等不可逆或影响面较大的操作"
        "要求二次确认；表格支持横向滚动、筛选和空状态说明；窄屏下导航可折叠，图表在容器宽度变化时自动重绘。"
    )

# ---------------------------------------------------------------------------
# 第三章 系统设计
# ---------------------------------------------------------------------------
def section_design(b: ReportBuilder) -> None:
    b.h1("三 系统设计")

    b.h2("3.1 系统总体结构")
    b.p(
        "系统采用前后端分离的分层架构。浏览器中的 Vue 单页应用负责界面和交互，通过 Axios 请求 `/api` 下的 "
        "REST 接口；Spring Boot 后端按“表现层—接口层—业务层—持久层—数据层”组织，"
        "后端在同一个 JVM 进程中完成鉴权、校验、业务计算和数据访问。开发环境由 Vite 代理转发 API 到 H2 后端，"
        "部署环境由 Nginx 同时提供静态资源和 `/api` 反向代理。总体结构如图 3-1 所示。"
    )
    b.image(REPORT_ASSETS / "architecture.png", 14.2, "图3-1 系统总体架构")
    b.p(
        "这种结构的主要优点是职责分离明确：前端不直接接触数据库，接口输入由 DTO 接收并在服务端校验；"
        "数据库访问通过 Repository 封装，业务规则集中在 Service；切换开发数据库或 MySQL 只需调整 profile 与连接配置。"
        "同时，接口和页面可以分别构建、测试和部署。"
    )

    b.h2("3.2 功能模块划分与设计")
    b.p(
        "系统功能划分为认证与权限、教学基础数据、教学班与名单、成绩录入与审核、学生门户与分析五个领域。"
        "其中管理端模块为教师端和学生端提供基础数据与审核结果，教师端成绩变化会直接影响学生端的成绩单与分析。"
        "各领域通过明确的接口边界协作，避免页面直接拼接或绕过业务状态。"
    )

    b.h3("3.2.1 表现层设计（接口设计）")
    b.p(
        "接口统一以 `/api` 为前缀，按角色划分管理端、教师端和学生端路径；登录、当前用户和修改密码属于公共认证接口。"
        "成功响应直接返回业务 DTO，错误统一返回包含 `message`、`fieldErrors` 和 `timestamp` 的 `ApiError`，"
        "不使用额外的 `code/data` 包装。主要接口如表 3-1 所示。"
    )
    b.table(
        caption="表3-1 系统主要 REST 接口",
        headers=["方法", "路径", "角色", "功能说明"],
        rows=[
            ("POST", "/api/auth/login", "公开", "账号密码登录并签发访问令牌"),
            ("GET/POST", "/api/auth/me、/api/auth/logout、/api/auth/password", "登录用户", "当前用户、退出与修改密码"),
            ("GET", "/api/meta/options", "登录用户", "返回专业、班级、教师、课程、学期选项"),
            ("GET/POST/PUT/DELETE", "/api/admin/majors、classes、teachers、students、courses", "管理员", "基础数据维护；学生列表支持分页和关键词筛选"),
            ("GET", "/api/admin/offerings", "管理员", "按学期、课程、教师、班级和状态筛选教学班"),
            ("POST/PUT/DELETE", "/api/admin/offerings…", "管理员", "创建、修改、删除教学班，修改受草稿状态约束"),
            ("POST", "/api/admin/offerings/{id}/sync-students", "管理员", "按行政班重新同步学生名单，返回新增数量"),
            ("GET", "/api/admin/offerings/{id}/grades", "管理员", "查看教学班成绩明细与汇总"),
            ("POST", "/api/admin/offerings/{id}/publish、/reopen", "管理员", "审核发布成绩或退回为草稿"),
            ("GET", "/api/admin/dashboard、/api/admin/analytics", "管理员", "全校数据总览与教学质量分析"),
            ("GET", "/api/teacher/dashboard、/api/teacher/offerings", "教师", "本人授课工作台与教学班列表"),
            ("GET/PUT", "/api/teacher/offerings/{id}/grades", "教师", "读取或保存本人教学班成绩草稿"),
            ("POST", "/api/teacher/offerings/{id}/submit", "教师", "完整录入后提交成绩审核"),
            ("GET", "/api/student/dashboard、/transcript、/analytics", "学生", "个人学业首页、成绩单与学业分析"),
        ],
        widths=[1.4, 6.2, 1.6, 5.3],
        font_size=8.2,
        aligns=["center", "left", "center", "left"],
    )
    b.p(
        "接口输入通过 DTO 和 Bean Validation 进行字段级校验，例如成绩必须在 0～100 分之间、容量必须为正、"
        "学期需符合 `YYYY-YYYY-N` 格式。服务层对“只能操作本人教学班”“只有草稿可修改”“提交前必须全部成绩完整”"
        "等规则再次校验。全局异常处理将业务拒绝、资源不存在、数据约束冲突和未认证访问转换为稳定的 HTTP 状态，"
        "便于前端统一提示。"
    )

    b.h3("3.2.2 业务层设计（核心业务逻辑、方法实现）")
    b.p(
        "业务层由基础数据服务、教学班服务、成绩服务、门户与分析服务、认证服务构成。"
        "各服务职责和关键规则如表 3-2 所示。"
    )
    b.table(
        caption="表3-2 主要业务服务",
        headers=["服务", "职责", "关键规则"],
        rows=[
            ("MajorService、ClassService、TeacherService、StudentService、CourseService", "维护基础数据和选项；提供分页/条件查询", "编码唯一；删除前检查被引用关系；教师、学生账号与档案同步创建"),
            ("OfferingService", "创建、编辑、删除教学班；同步名单；聚合列表统计", "教学班由课程、教师、行政班和学期确定；只在 DRAFT 状态下修改、同步和删除；容量不能低于已选人数"),
            ("GradeService", "读取成绩单、保存草稿、提交、发布和退回", "教师只能操作本人教学班；只有 DRAFT 可修改；提交/发布前所有学生成绩完整；状态按流程流转"),
            ("DashboardService、AnalyticsService、TranscriptService", "生成管理端、学生端统计与成绩单", "学生端仅统计已发布成绩；GPA 按学分加权；成绩分布、及格率与预警按统一口径计算"),
            ("AuthService", "登录、密码校验、令牌签发与撤销", "BCrypt 校验密码；令牌随机生成且数据库只存 SHA-256 摘要；修改密码后旧令牌失效"),
        ],
        widths=[4.8, 5.0, 4.7],
        font_size=8.6,
        aligns=["left", "left", "left"],
    )
    b.p(
        "**教学班与名单同步。** 创建教学班时，服务按行政班读取当前学生并批量写入选课记录；"
        "同一教学班重复同步时跳过已存在的学生，只新增缺失记录。教学班的唯一约束为“课程 + 行政班 + 学期”，"
        "避免同一学期重复开班。若已有学生选课，删除教学班会被服务拒绝，确保不会留下孤立选课。"
    )
    b.p(
        "**成绩计算与状态机。** 总评成绩固定按 `总评 = 平时成绩 × 30% + 期末成绩 × 70%` 计算，保留一位小数；"
        "绩点采用线性规则：低于 60 分为 0，60 分及以上为 `1 + (总评 − 60) ÷ 10`，最高 5.00，四舍五入保留两位小数"
        "（如 61 分为 1.10、61.5 分为 1.15、70 分为 2.00、100 分为 5.00）；累计绩点按课程学分加权平均。"
        "等级对应 A、A-、B+、B、B-、C+、C、C-、D、F。"
        "成绩状态从 DRAFT 开始，教师提交后进入 SUBMITTED，管理员发布后进入 PUBLISHED；"
        "管理员可将非 DRAFT 教学班退回 DRAFT，退回后教师端重新可编辑。"
    )
    b.p(
        "**分析与预警。** GPA 按课程学分加权计算，平均分与及格率基于已发布总评；"
        "学业预警同时考虑不及格课程和 GPA：有不及格课程或 GPA 低于 2.0 的学生进入预警名单。"
        "学生端成绩单只聚合 PUBLISHED 记录，支持按学期筛选；管理员端质量分析统计成绩分布、课程质量、"
        "专业概览和预警名单，统计口径保持一致。"
    )

    b.h3("3.2.3 持久层设计（Mapper 接口）")
    b.p(
        "模板中的“Mapper 接口”在本项目中对应 Spring Data JPA 的 Repository 接口。"
        "实体类通过 JPA 注解映射数据库表和关联关系，Repository 继承 `JpaRepository`，"
        "部分接口同时继承 `JpaSpecificationExecutor` 以组合动态条件。系统没有使用 MyBatis 的 XML Mapper，"
        "但同样遵循“接口隔离数据访问、业务层不直接操作 SQL”的原则。主要 Repository 职责如表 3-3 所示。"
    )
    b.table(
        caption="表3-3 主要 Repository 与持久化能力",
        headers=["组件", "技术", "职责与说明"],
        rows=[
            ("UserRepository、AuthTokenRepository", "Spring Data JPA", "用户按账号查询、令牌按摘要查询与删除；支持过期令牌清理"),
            ("MajorRepository、ClassGroupRepository、TeacherRepository", "Spring Data JPA", "基础数据 CRUD、唯一编码校验和引用检查；按名称或专业过滤"),
            ("StudentRepository、CourseRepository", "Spring Data JPA + Specification", "学生分页、关键词与班级过滤；课程按类别检索"),
            ("CourseOfferingRepository", "Spring Data JPA + JPQL", "按学期、教师、班级、状态筛选；带课程、教师、班级信息的结果查询"),
            ("EnrollmentRepository", "Spring Data JPA", "按教学班读取成绩明细，按学生读取成绩单和已发布记录；提供教师维度统计"),
        ],
        widths=[5.1, 4.2, 5.2],
        font_size=8.8,
        aligns=["left", "left", "left"],
    )
    b.p(
        "实体关系的加载方式由 JPA 管理，业务层通过 DTO 投影避免把内部关联结构直接暴露给前端。"
        "查询层使用唯一约束、外键和索引保证完整性；对于一次需要多个写操作的场景，"
        "例如创建教学班并同步名单、保存整张成绩单，使用事务边界保证要么全部成功要么全部回滚。"
    )

    b.h2("3.3 数据库设计")
    b.p(
        "数据库设计遵循“账号与业务档案分离、基础数据与教学运行数据分离”的原则。登录信息放在 `sys_user`，"
        "教师和学生档案分别通过 `user_id` 一对一关联账号；教学班把课程、教师、行政班和学期组织在一起；"
        "选课记录同时承载学生名单与成绩，是成绩录入和成绩单查询的核心表。核心实体关系如图 3-2 所示。"
    )
    b.h3("3.3.1 E-R图")
    b.image(REPORT_ASSETS / "er-diagram.png", 14.0, "图3-2 核心数据实体关系（E-R 图）")
    b.p(
        "主要关系包括：一个专业对应多个行政班和多个教师；一个行政班对应多个学生和多个教学班；"
        "一门课程、一名教师和一个行政班可以组合成多个学期教学班；一个教学班对应多条选课/成绩记录；"
        "一个学生对应多条选课记录；一个登录用户可以签发多条令牌记录。教师与班级之间还存在可选的指导关系。"
        "通过 `enrollment` 中的唯一约束，每个学生在同一教学班内只保留一条成绩记录。"
    )

    b.h3("3.3.2 数据表结构")
    b.p(
        "数据库共 9 张表：`sys_user`、`auth_token`、`major`、`teacher`、`class_group`、`student`、"
        "`course`、`course_offering` 和 `enrollment`。以下逐表列出主要字段、类型、约束和含义；"
        "完整建表语句见附录 2。"
    )
    db_header = ["字段名", "类型", "约束", "含义"]
    db_widths = [4.2, 3.0, 3.2, 4.2]
    db_aligns = ["left", "left", "left", "left"]
    b.table(
        caption="表3-4 系统用户表（sys_user）",
        headers=db_header,
        rows=[
            ("id", "BIGINT", "PK，自增", "用户主键"),
            ("username", "VARCHAR(50)", "NOT NULL，UNIQUE", "登录账号"),
            ("password_hash", "VARCHAR(100)", "NOT NULL", "BCrypt 密码摘要"),
            ("real_name", "VARCHAR(50)", "NOT NULL", "真实姓名"),
            ("role", "VARCHAR(20)", "NOT NULL", "ADMIN / TEACHER / STUDENT"),
            ("enabled", "TINYINT(1)", "NOT NULL，DEFAULT 1", "是否启用"),
            ("email", "VARCHAR(100)", "可空", "电子邮箱"),
            ("phone", "VARCHAR(30)", "可空", "联系电话"),
            ("last_login_at", "DATETIME", "可空", "最近登录时间"),
            ("created_at", "DATETIME", "NOT NULL，DEFAULT CURRENT_TIMESTAMP", "创建时间"),
        ],
        widths=db_widths,
        font_size=8.5,
        aligns=db_aligns,
    )
    b.table(
        caption="表3-5 访问令牌表（auth_token）",
        headers=db_header,
        rows=[
            ("id", "BIGINT", "PK，自增", "令牌主键"),
            ("token_hash", "CHAR(64)", "NOT NULL，UNIQUE", "令牌 SHA-256 摘要"),
            ("user_id", "BIGINT", "NOT NULL，FK→sys_user.id", "所属用户"),
            ("expires_at", "DATETIME", "NOT NULL", "失效时间"),
            ("created_at", "DATETIME", "NOT NULL，DEFAULT CURRENT_TIMESTAMP", "签发时间"),
        ],
        widths=db_widths,
        font_size=8.5,
        aligns=db_aligns,
    )
    b.table(
        caption="表3-6 专业表（major）",
        headers=db_header,
        rows=[
            ("id", "BIGINT", "PK，自增", "专业主键"),
            ("code", "VARCHAR(20)", "NOT NULL，UNIQUE", "专业编码"),
            ("name", "VARCHAR(80)", "NOT NULL，UNIQUE", "专业名称"),
            ("college", "VARCHAR(100)", "NOT NULL", "所属学院"),
            ("degree", "VARCHAR(30)", "NOT NULL", "学位类型"),
            ("duration", "INT", "NOT NULL", "学制（年）"),
            ("description", "VARCHAR(500)", "可空", "专业简介"),
        ],
        widths=db_widths,
        font_size=8.5,
        aligns=db_aligns,
    )
    b.table(
        caption="表3-7 教师表（teacher）",
        headers=db_header,
        rows=[
            ("id", "BIGINT", "PK，自增", "教师主键"),
            ("user_id", "BIGINT", "NOT NULL，UNIQUE，FK→sys_user.id", "登录账号"),
            ("teacher_no", "VARCHAR(30)", "NOT NULL，UNIQUE", "教师工号"),
            ("gender", "VARCHAR(10)", "NOT NULL", "性别"),
            ("title", "VARCHAR(30)", "NOT NULL", "职称"),
            ("major_id", "BIGINT", "NOT NULL，FK→major.id", "所属专业"),
            ("phone", "VARCHAR(30)", "可空", "联系电话"),
            ("email", "VARCHAR(100)", "可空", "电子邮箱"),
            ("hire_date", "DATE", "可空", "入职日期"),
            ("created_at", "DATETIME", "NOT NULL，DEFAULT CURRENT_TIMESTAMP", "创建时间"),
        ],
        widths=db_widths,
        font_size=8.5,
        aligns=db_aligns,
    )
    b.table(
        caption="表3-8 行政班表（class_group）",
        headers=db_header,
        rows=[
            ("id", "BIGINT", "PK，自增", "班级主键"),
            ("code", "VARCHAR(30)", "NOT NULL，UNIQUE", "班级编码"),
            ("name", "VARCHAR(80)", "NOT NULL", "班级名称"),
            ("major_id", "BIGINT", "NOT NULL，FK→major.id", "所属专业"),
            ("grade_year", "INT", "NOT NULL", "入学年级"),
            ("advisor_id", "BIGINT", "可空，FK→teacher.id", "指导教师"),
            ("created_at", "DATETIME", "NOT NULL，DEFAULT CURRENT_TIMESTAMP", "创建时间"),
        ],
        widths=db_widths,
        font_size=8.5,
        aligns=db_aligns,
    )
    b.table(
        caption="表3-9 学生表（student）",
        headers=db_header,
        rows=[
            ("id", "BIGINT", "PK，自增", "学生主键"),
            ("user_id", "BIGINT", "NOT NULL，UNIQUE，FK→sys_user.id", "登录账号"),
            ("student_no", "VARCHAR(30)", "NOT NULL，UNIQUE", "学号"),
            ("gender", "VARCHAR(10)", "NOT NULL", "性别"),
            ("class_group_id", "BIGINT", "NOT NULL，FK→class_group.id", "所属行政班"),
            ("enrollment_year", "INT", "NOT NULL", "入学年份"),
            ("phone", "VARCHAR(30)", "可空", "联系电话"),
            ("email", "VARCHAR(100)", "可空", "电子邮箱"),
            ("status", "VARCHAR(20)", "NOT NULL，DEFAULT '在读'", "学籍状态"),
            ("created_at", "DATETIME", "NOT NULL，DEFAULT CURRENT_TIMESTAMP", "创建时间"),
        ],
        widths=db_widths,
        font_size=8.5,
        aligns=db_aligns,
    )
    b.table(
        caption="表3-10 课程表（course）",
        headers=db_header,
        rows=[
            ("id", "BIGINT", "PK，自增", "课程主键"),
            ("code", "VARCHAR(30)", "NOT NULL，UNIQUE", "课程编码"),
            ("name", "VARCHAR(100)", "NOT NULL", "课程名称"),
            ("category", "VARCHAR(20)", "NOT NULL", "必修 / 选修 / 实践"),
            ("credits", "DECIMAL(3,1)", "NOT NULL", "学分"),
            ("hours", "INT", "NOT NULL", "学时"),
            ("college", "VARCHAR(100)", "NOT NULL", "开课学院"),
            ("description", "VARCHAR(500)", "可空", "课程简介"),
            ("created_at", "DATETIME", "NOT NULL，DEFAULT CURRENT_TIMESTAMP", "创建时间"),
        ],
        widths=db_widths,
        font_size=8.5,
        aligns=db_aligns,
    )
    b.table(
        caption="表3-11 教学班表（course_offering）",
        headers=db_header,
        rows=[
            ("id", "BIGINT", "PK，自增", "教学班主键"),
            ("course_id", "BIGINT", "NOT NULL，FK→course.id", "课程"),
            ("teacher_id", "BIGINT", "NOT NULL，FK→teacher.id", "授课教师"),
            ("class_group_id", "BIGINT", "NOT NULL，FK→class_group.id", "行政班"),
            ("semester", "VARCHAR(20)", "NOT NULL", "学期；与课程、班级联合唯一"),
            ("schedule", "VARCHAR(80)", "可空", "上课安排"),
            ("location", "VARCHAR(80)", "可空", "上课地点"),
            ("capacity", "INT", "NOT NULL，DEFAULT 60", "容量"),
            ("regular_weight", "DECIMAL(4,2)", "NOT NULL，DEFAULT 0.30", "固定平时成绩权重（30%）"),
            ("grade_status", "VARCHAR(20)", "NOT NULL，DEFAULT DRAFT", "成绩状态"),
            ("created_at", "DATETIME", "NOT NULL，DEFAULT CURRENT_TIMESTAMP", "创建时间"),
        ],
        widths=db_widths,
        font_size=8.5,
        aligns=db_aligns,
    )
    b.table(
        caption="表3-12 选课与成绩表（enrollment）",
        headers=db_header,
        rows=[
            ("id", "BIGINT", "PK，自增", "选课记录主键"),
            ("offering_id", "BIGINT", "NOT NULL，FK→course_offering.id", "教学班"),
            ("student_id", "BIGINT", "NOT NULL，FK→student.id；与 offering_id 联合唯一", "学生"),
            ("regular_score", "DECIMAL(5,1)", "可空", "平时成绩"),
            ("exam_score", "DECIMAL(5,1)", "可空", "期末成绩"),
            ("final_score", "DECIMAL(5,1)", "可空", "总评成绩"),
            ("grade_point", "DECIMAL(3,2)", "可空", "绩点"),
            ("letter_grade", "VARCHAR(4)", "可空", "等级"),
            ("remark", "VARCHAR(255)", "可空", "备注"),
            ("created_at", "DATETIME", "NOT NULL，DEFAULT CURRENT_TIMESTAMP", "创建时间"),
            ("updated_at", "DATETIME", "可空", "更新时间"),
        ],
        widths=db_widths,
        font_size=8.5,
        aligns=db_aligns,
    )
    b.p(
        "除上述字段外，数据库为学生班级、教师专业、班级专业、教学班学期/教师/班级、选课学生/教学班以及令牌用户"
        "和失效时间建立了索引。外键约束保证了业务数据引用完整性，唯一约束覆盖了用户名、课程、班级、教师工号、"
        "学号和同一教学班内的学生等关键业务规则。"
    )

    b.h2("3.4 界面设计")
    b.p(
        "界面采用黑白灰中性配色：黑色侧边栏、白色内容卡片与浅灰背景，通过 1px 边框、字重和灰度区分层次，"
        "不使用高饱和度彩色或彩色状态强调。侧边栏按角色呈现“教学总览、教务基础数据、教学运行、学业空间”等分组，"
        "当前页面用浅灰背景和左侧竖线标识；顶部栏给出页面标题、副标题、当前学期和登录用户，"
        "主要操作放在页面右上角或卡片标题右侧，符合用户从上到下阅读、先看概览再处理明细的习惯。"
    )
    b.p(
        "页面大量使用可复用的信息卡片、状态徽标、统一表格、模态框、确认框、空状态和 Toast。"
        "状态使用文字、灰度填充和边框共同表达，避免只依赖颜色区分；卡片之间、表头与内容之间以及筛选区与列表之间"
        "均保留明确边界。登录页提供演示账号下拉选择，选中后自动填充对应账号和密码；登录页如图 3-3 所示。"
    )
    b.image(ROOT / "docs" / "screenshots" / "01-login.png", 14.5, "图3-3 登录界面")
    b.p(
        "响应式设计采用 CSS 变量和断点布局：桌面端显示完整侧边栏和多列卡片，窄屏下侧边栏变为可展开的抽屉，"
        "统计卡片从多列变为单列，表格保留自身横向滚动而不撑开整个页面；图表面板使用 ResizeObserver 监听容器尺寸，"
        "在窗口变化后重新计算画布。界面文字和图表标签均使用统一格式函数处理，避免空值、长名称和超长小数导致布局异常。"
    )


# ---------------------------------------------------------------------------
# 第四章 系统实现
# ---------------------------------------------------------------------------
def section_implementation(b: ReportBuilder) -> None:
    b.h1("四 系统实现")

    b.h2("4.1 开发环境配置")
    b.p(
        "项目在仓库根目录下按“后端、前端、数据库、部署配置”组织。后端使用 Maven Wrapper，"
        "前端使用 pnpm 锁定依赖版本，数据库脚本同时被 H2 开发模式和 Docker 的 MySQL 初始化流程复用。"
        "主要目录结构如下。"
    )
    b.code(
        r"""gradehub/
├─ backend/                 Spring Boot 后端
│  ├─ src/main/java/com/jxust/gradehub/
│  │  ├─ controller/  service/  repository/
│  │  ├─ domain/  dto/  security/  config/  common/
│  │  └─ GradeHubApplication.java
│  ├─ src/main/resources/application*.yml
│  └─ pom.xml
├─ frontend/                Vue 3 单页应用
│  ├─ src/views/  components/  api/  router/  stores/  styles/
│  ├─ Dockerfile  nginx.conf  vite.config.js
│  └─ package.json
├─ database/                建库、建表和测试数据脚本
├─ scripts/                 数据生成、冒烟测试和报告构建脚本
├─ docs/                    截图与验证记录
├─ docker-compose.yml
├─ .env.example
└─ README.md""",
        font_size=8.2,
    )
    b.p(
        "后端默认使用 `dev` profile，连接 H2 内存数据库并以 MySQL 兼容模式启动；"
        "启动时由 Spring SQL 初始化器从 classpath 下的 `db/01_schema.sql` 与 `db/02_data.sql` 导入数据，"
        "因此每次重启都恢复为干净的演示数据。`mysql` profile 通过环境变量 `DB_URL`、`DB_USERNAME`、"
        "`DB_PASSWORD` 读取连接信息，并将 JPA 的 DDL 自动更新和 SQL 初始化关闭，由外部 MySQL 负责初始化。"
        "后端和前端在开发模式下的启动命令如下。"
    )
    b.code(
        r"""cd backend
.\mvnw.cmd spring-boot:run        # Windows；Linux/macOS 使用 ./mvnw spring-boot:run

cd frontend
pnpm install
pnpm dev                          # http://127.0.0.1:5173""",
        font_size=8.5,
    )
    b.p(
        "前端开发服务器监听 5173 端口，通过 Vite 代理把 `/api` 请求转发到 8080 端口的后端；"
        "生产构建输出到 `frontend/dist`，在容器环境中由 Nginx 提供静态资源并反向代理 API。"
        "仓库同时提供 `.env.example`，用于覆盖 Compose 中 MySQL 演示口令。"
    )

    b.h2("4.2 后端基础架构")
    b.p(
        "后端采用 Controller—Service—Repository—Domain 分层。Controller 只负责解析路径与请求 DTO 并返回业务对象；"
        "Service 承载事务和业务规则；Repository 继承 Spring Data JPA 接口，复杂筛选使用 Specification 或 JPQL；"
        "Domain 实体通过 JPA 注解映射 9 张数据表。DTO 与实体分离，列表查询通过投影或聚合对象返回，"
        "避免前端依赖数据库内部关联结构。"
    )
    b.p(
        "安全链路由 `SecurityConfig` 配置，访问令牌由自定义过滤器在每次请求中解析："
        "前端使用 `Authorization: Bearer <token>` 传递令牌，后端以 SHA-256 摘要查询 `auth_token` 表，"
        "并检查令牌是否过期、用户是否启用。令牌 TTL 默认为 12 小时，登录和修改密码会按需清理或撤销令牌。"
        "认证失败返回 401，角色权限不足返回 403；权限既依赖路径前缀，也依赖当前用户的角色。"
    )
    b.p(
        "全局异常处理器把业务拒绝、资源不存在、参数校验失败、数据完整性冲突和未认证访问转换为统一的 "
        "`ApiError` 结构，包含 `message`、`fieldErrors` 和 `timestamp`。例如提交不完整成绩时返回 400 和明确的业务提示，"
        "访问不存在接口时返回 404，而不是由容器默认错误页输出。统一的错误结构使前端能够在拦截器中给出稳定提示。"
    )

    b.h2("4.3 主要功能模块实现")
    b.p(
        "后端按管理端、教师端、学生端三个入口提供业务接口，前端按角色加载对应的路由页面。"
        "下面按登录认证、基础数据、教学班与成绩、学生门户与质量分析、前端交互五个部分说明实现。"
    )

    b.h3("4.3.1 用户登录与权限认证模块")
    b.p(
        "登录接口接收账号和密码，先按账号查询启用用户，再使用 BCrypt 验证密码；验证成功后签发 32 字节随机令牌，"
        "数据库只保存令牌的 SHA-256 摘要和过期时间，原始令牌仅返回给客户端。登录页提供账号密码输入、密码可见性切换、"
        "演示账号下拉选择（选中后自动填充账号与密码）和错误提示，登录成功后根据角色跳转到各自首页；路由守卫在进入页面前再次检查令牌和角色，"
        "避免无权页面被直接输入地址访问。退出登录和修改密码都会让旧令牌失效，特别是修改密码后该用户的全部令牌被撤销。"
    )
    b.p(
        "系统使用三类角色：管理员可进入教务基础数据、教学班和全校质量分析页面；教师可进入授课工作台和成绩录入页面；"
        "学生可进入学业首页、成绩单和学业分析页面。前端依据返回的角色渲染导航，但真正的权限判定在服务端完成，"
        "前端隐藏按钮不会作为安全边界。未登录时访问受保护页面会被导向登录页并记录返回地址。"
    )

    b.h3("4.3.2 基础数据管理模块")
    b.p(
        "管理员在基础数据页面维护专业、行政班、教师、学生和课程。列表页提供搜索、筛选、刷新、分页或滚动查看，"
        "新增和编辑使用模态框，删除、重置密码等影响面较大的操作使用二次确认。教师和学生保存时会同时创建或关联登录账号；"
        "业务编码（专业编码、教师工号、学号、课程编码、班级编码）由数据库唯一约束兜底，服务层在保存前给出更明确的重复提示。"
        "对于仍被教学班、选课记录或其他业务引用的对象，删除操作会被服务层拒绝并给出中文原因，避免留下孤立数据。"
    )
    b.p(
        "学生管理页面采用服务端分页和关键词筛选，默认每页 20 条，并可按行政班等条件组合筛选。"
        "页面除了显示学生基本信息外，还展示所属专业、行政班、学号、联系方式和学籍状态，管理员可在一个表格中完成查询与维护。"
        "课程页面覆盖必修、选修、实践三类课程及学分、学时信息；专业和班级页面同时提供所属学院、学制、年级和指导教师等字段。"
        "图 4-1 为学生管理页面的运行情况。"
    )
    b.image(CROPS / "admin-students.png", 14.5, "图4-1 学生管理页面")

    b.h3("4.3.3 教学班与成绩审核模块")
    b.p(
        "教学班把课程、教师、行政班和学期组合在一起，并记录上课安排、地点和容量。"
        "创建教学班时，服务按行政班读取当前学生并批量写入 `enrollment`；重复同步会跳过已存在记录，只补充新增学生。"
        "教学班列表支持按学期、课程、教师、专业、班级和成绩状态组合筛选，服务端聚合已评分人数、平均分、及格率和成绩进度。"
        "只有草稿状态的教学班可以修改、删除或重新同步名单，容量不能小于当前选课人数；创建和编辑学期时还会校验"
        "“课程 + 行政班 + 学期”的唯一性。"
    )
    b.table(
        caption="表4-1 成绩状态与角色操作",
        headers=["成绩状态", "教师操作", "管理员操作", "学生端可见性"],
        rows=[
            ("DRAFT（草稿）", "可保存、可修改；可提交审核", "可修改、同步、删除；不可直接发布", "不可见"),
            ("SUBMITTED（待审核）", "只读，需管理员退回后才能修改", "可审核发布，也可退回草稿", "不可见"),
            ("PUBLISHED（已发布）", "只读", "可退回草稿重新编辑", "可见"),
        ],
        widths=[3.3, 4.0, 4.3, 2.9],
        font_size=9.0,
        aligns=["left", "left", "left", "center"],
    )
    b.p(
        "成绩录入页面由教师选择本人教学班进入。接口按教学班读取学生名单和已有成绩，教师可录入 0～100 分的平时成绩、"
        "期末成绩和备注，页面实时展示总评、绩点和等级预览；保存时后端按固定的 30%/70% 比例计算总评并保留一位小数，"
        "并按线性规则映射为最高 5.00 的绩点和 A 至 F 的等级。只有全部学生两项成绩都完整时才能提交审核，"
        "提交后教师端只读。管理员在教学班页面查看成绩明细，审核后发布到学生成绩单，也可将已发布教学班退回为草稿。"
        "图 4-2 和图 4-3 分别展示了教学班管理页面与教师成绩录入页面。"
    )
    b.image(CROPS / "admin-offerings.png", 14.5, "图4-2 教学班管理页面")
    b.image(CROPS / "teacher-grade-entry.png", 14.5, "图4-3 教师成绩录入页面")
    b.p(
        "成绩审核的时间顺序由服务端状态机保证，不依赖前端按钮。前端在取得成绩单时会根据状态显示“保存草稿”“提交成绩”"
        "或只读状态，并在提交前提示需要补齐的学生人数；管理员发布或退回时会看到二次确认。计算和状态流转都放在事务内，"
        "避免保存部分学生成绩后因异常留下不一致的半张成绩单。"
    )

    b.h3("4.3.4 学生门户与质量分析模块")
    b.p(
        "管理员数据总览聚合在校学生、教师、课程、教学班、已发布成绩、及格率和不合格记录等指标，并用环形图和柱状图展示"
        "教学班状态与成绩等级结构；最近教学班列表按创建时间展示最新教学班和成绩进度。教学质量分析页面进一步提供成绩等级分布、"
        "绩点分布、课程质量表、专业概览和学业预警名单，预警同时考虑不及格课程和累计 GPA，便于教务人员定位需要关注的学生。"
        "图 4-4 与图 4-5 分别为管理员数据总览和教学质量分析页面。"
    )
    b.image(CROPS / "admin-dashboard.png", 12.8, "图4-4 管理员数据总览页面")
    b.image(CROPS / "admin-analytics.png", 12.8, "图4-5 管理员教学质量分析页面")
    b.p(
        "学生成绩单只展示已由教务管理员发布的成绩，并支持按学期筛选。页面顶部给出累计绩点、平均成绩、已获学分、"
        "修读课程数和不及格课程数；表格逐条列出课程、学分、平时、期末、总评、绩点和等级，并提供成绩单打印功能。"
        "学生学业分析页面在成绩单基础上提供学期 GPA 趋势、成绩等级分布、课程性质统计、优势课程与需要关注的课程，"
        "帮助学生在不泄露其他同学数据的前提下理解自己的学习情况。图 4-6 和图 4-7 展示了学生端的主要页面。"
    )
    b.image(CROPS / "student-transcript.png", 12.0, "图4-6 学生成绩单页面")
    b.image(CROPS / "student-analytics.png", 12.0, "图4-7 学生学业分析页面")
    b.p(
        "管理员端与学生端的统计口径保持一致：只有 PUBLISHED 记录进入成绩单、平均分、及格率和预警计算，"
        "未发布成绩不会提前泄露；GPA 按课程学分加权，不及格课程也按规则计入累计。图表由 ECharts 绘制，"
        "统计结果由后端计算后下发，前端只负责展示，不在浏览器中重复实现业务公式。"
    )

    b.h3("4.3.5 前端交互与响应式设计")
    b.p(
        "前端入口由 `App.vue`、路由和 `AppShell` 布局组成。AppShell 在桌面端显示深色侧边栏和顶部信息栏，"
        "按角色分组渲染菜单；在宽度小于 1080 像素时侧边栏变为抽屉，通过遮罩和关闭按钮控制，页面内容保持可读。"
        "小于 760 像素时统计卡片、网格布局和筛选栏转为单列，表格在内部区域保留横向滚动而不撑开整个页面。"
        "学生成绩单还提供打印样式，在打印时隐藏侧边栏和顶部栏。"
    )
    b.p(
        "页面通过 `BaseChart` 封装 ECharts 容器，使用 ResizeObserver 监听容器尺寸，在窗口变化后重新计算画布；"
        "学期轴标签使用统一格式函数缩写，避免窄屏下被截断。通用组件包括信息卡片、状态徽标、模态框、确认框、Toast、"
        "分页、空状态和图表组件。Axios 统一处理令牌、错误提示和 401 失效跳转；路由守卫和元素级权限同时限制可访问的页面和操作。"
        "全站采用可复用的 CSS 变量与组件样式，保证不同角色页面的字体、卡片、按钮和表格保持一致。"
    )
    b.image(CROPS / "mobile-dashboard.png", 4.5, "图4-8 移动端学生学业首页")


# ---------------------------------------------------------------------------
# 第五章 系统测试
# ---------------------------------------------------------------------------
def section_testing(b: ReportBuilder) -> None:
    b.h1("五 系统测试")
    b.p(
        "系统测试围绕核心业务流程和部署方式展开，采用接口调用、数据库导入、浏览器自动化冒烟和构建检查相结合的方式。"
        "测试不仅覆盖功能是否可用，也检查多角色权限边界、成绩状态流转、MySQL 兼容性和窄屏布局。"
    )

    b.h2("5.1 测试环境")
    b.p(
        "功能验证在 H2 开发模式和 Docker Compose 部署环境中完成；数据库等价性验证使用独立的 MySQL 8.0.45 实例；"
        "容器环境使用 Docker Desktop、WSL 2 与 MySQL 8.4.13。测试环境如表 5-1 所示。"
    )
    b.table(
        caption="表5-1 测试环境",
        headers=["测试项", "环境与配置"],
        rows=[
            ("后端", "Spring Boot 4.2.1，JDK 21，Maven Wrapper 3.10.2；H2 内存数据库（MySQL 兼容模式），端口 8080"),
            ("MySQL 等价验证", "MySQL 8.0.45 独立实例（端口 3307）；后端 mysql profile，端口 8081"),
            ("Docker 部署验证", "Docker Desktop 4.103.0，Docker Engine 29.10.2，Docker Compose v5.8.1，WSL 3.0.5；MySQL 8.4.13，前端 8088"),
            ("前端", "Node.js 24.21.0，pnpm 11.28.5，Vite 8.4.6；Vite 开发服务器端口 5173"),
            ("浏览器", "Google Chrome 158.0.8127.108（headless），Microsoft Edge 159.0.4402.78；CDP 自动化"),
            ("测试数据", "137 个用户、4 个专业、12 个班级、16 名教师、120 名学生、24 门课程、108 个教学班、1080 条选课记录、1032 条已登记总评、840 条已发布总评"),
            ("验证工具", "Chrome CDP 冒烟脚本、PowerShell/Python 接口调用、Maven 打包、pnpm 生产构建、Docker Compose、office_render 报告渲染"),
        ],
        widths=[3.3, 10.8],
        font_size=9.0,
        aligns=["left", "left"],
    )

    b.h2("5.2 功能测试用例及结果")
    b.p(
        "测试先通过接口验证登录、权限、数据初始化、教学班名单、成绩草稿、提交、发布、退回和删除；再使用浏览器脚本"
        "遍历三个角色共 14 个页面并截图；最后在 Docker Compose 启动的环境中重复接口与页面检查。表 5-2 汇总了主要用例及实际结果。"
    )
    b.table(
        caption="表5-2 主要功能测试用例及结果",
        headers=["测试场景", "验证要点", "结果"],
        rows=[
            ("三类角色登录", "管理员、教师、学生分别登录成功；错误密码返回 401", "通过"),
            ("请求鉴权", "未携带令牌返回 401；使用学生令牌访问管理员接口返回 403", "通过"),
            ("学生列表分页", "page=0、size=20 返回 total=120、items=20、totalPages=6", "通过"),
            ("基础选项接口", "元数据接口返回专业、班级、教师、课程和学期选项", "通过"),
            ("教学班创建与同步", "新建测试教学班后自动生成 10 条选课记录；名单同步只补充缺失学生", "通过"),
            ("成绩草稿保存", "保存 10 名学生的平时和期末成绩；后端按 30%/70% 计算总评、绩点和等级，状态仍为草稿", "通过"),
            ("成绩规则单元测试", "`GradeCalculatorTest` 验证 80/90 得 87.0、61.5 分绩点 1.15、70 分 2.00、100 分 5.00、61.55 分四舍五入为 1.16，102 分封顶 5.00", "通过"),
            ("登录页演示账号", "下拉框提供 admin、T2023001、2024010101；选择后自动填入账号和密码", "通过"),
            ("不完整提交拦截", "草稿教学班 76 尚有 4 人未录完，提交返回 400 和“还有 4 名学生的成绩未录入完整”", "通过"),
            ("提交与发布", "完整教学班提交后为 SUBMITTED，管理员审核后为 PUBLISHED", "通过"),
            ("学生成绩可见性", "测试学生成绩单包含已发布课程；成绩单聚合使用已发布记录", "通过"),
            ("退回与删除", "已发布教学班可退回草稿；测试教学班删除后教学班总数恢复为 108", "通过"),
            ("不存在接口", "未知路径返回 404 和统一的错误结构，而非默认错误页", "通过"),
            ("接口性能抽样", "教学分析、总览、教学班和学生列表接口各重复请求，记录均值与最大值", "通过"),
            ("H2 种子数据", "重启后恢复 108 个教学班、1080 条选课记录、1032 条已登记总评及 840 条已发布总评", "通过"),
            ("MySQL 全量导入", "在 MySQL 8.0.45 中执行建库、建表和测试数据脚本；中文和数量与 H2 一致", "通过"),
            ("MySQL profile 启动", "mysql profile 连接测试 MySQL，健康检查正常，管理员登录和总览接口可用", "通过"),
            ("前端生产构建", "`pnpm build` 完成 2442 个模块构建并生成 dist，无错误", "通过"),
            ("浏览器冒烟测试", "三个角色共 14 个页面在 1440×1000 下加载，控制台错误为 0、异常 HTTP 响应为 0", "通过"),
            ("窄屏布局", "390×844 下页面宽度与视口一致，无页面级横向滚动；侧边栏可打开和关闭", "通过"),
            ("Docker 镜像与 Compose 启动", "后端、前端镜像和 MySQL 8.4 镜像构建成功；docker compose up -d --build --wait 退出码 0，三个服务均为 healthy", "通过"),
            ("容器 MySQL 初始化", "重新创建数据卷后导入 00/01/02 三份脚本，137 用户、108 教学班、1080 选课、840 条已发布成绩", "通过"),
            ("容器中文字符集", "管理员姓名和学籍状态的 HEX 均为正确 UTF-8；管理员、教师、学生登录与中文课程查询正常", "通过"),
            ("Docker 端浏览器冒烟", "在 8088 容器前端重复 14 个页面检查，控制台错误和异常 HTTP 响应均为 0", "通过"),
        ],
        widths=[3.5, 8.9, 1.4],
        font_size=8.6,
        aligns=["left", "left", "center"],
    )
    b.p(
        "其中教学班与成绩链路的完整验证使用了临时新建的教学班：管理员创建教学班并自动同步 10 名学生，"
        "教师保存并提交整张成绩单，管理员发布后学生成绩单出现对应课程，随后管理员退回并删除该教学班。"
        "测试结束后恢复为原始 108 个教学班的演示数据。H2 种子数据与 MySQL 导入数据的学生、教学班、成绩记录和"
        "成绩状态数量一致，说明建表脚本和测试数据脚本不依赖具体数据库实现。Docker Compose 首次初始化时发现官方 MySQL 客户端会话字符集不是 utf8mb4，"
        "曾导致中文被二次编码；改为由 `docker/db-init.sql` 设置会话字符集后重新初始化数据卷，HEX 与接口返回均已恢复正确。"
    )

    b.h2("5.3 性能与兼容性测试（如有）")
    b.p(
        "在单机开发环境、默认种子数据规模下，使用管理端令牌对几个典型接口进行多次重复请求，取平均值和最大值作为相对参考。"
        "结果如表 5-3 所示；由于没有进行并发压测，这些数据不能代替生产环境的容量评估。"
    )
    b.table(
        caption="表5-3 接口响应时间抽样",
        headers=["接口", "平均响应（ms）", "最大响应（ms）", "说明"],
        rows=[
            ("管理员质量分析", "20.2", "36.0", "成绩分布、课程与专业统计"),
            ("管理员数据总览", "47.1", "61.2", "多组统计汇总"),
            ("管理员教学班列表", "64.4", "85.2", "包含筛选与关联信息聚合"),
            ("管理员学生列表", "7.3", "8.7", "服务端分页，每页 20 条"),
        ],
        widths=[4.5, 2.7, 2.7, 4.2],
        font_size=9.0,
        aligns=["left", "center", "center", "left"],
    )
    b.p(
        "兼容性方面，前端在 Chrome 与 Edge 上使用相同 Chromium 内核，1440×1000 桌面视口和 390×844 窄屏视口均完成冒烟检查；"
        "移动端的主要导航、筛选栏和成绩单排版保持可用，图表在窄屏下自动缩窄并保留横轴标签。后端在 H2、独立 MySQL 8 与 Docker MySQL 8.4 三种模式下"
        "使用同一套 Repository 和业务逻辑；Docker 前端还重复通过了 14 个页面的浏览器冒烟，证明数据库和部署方式切换只影响 profile、连接配置与运行载体。"
    )
    b.p(
        "生产构建正常完成，但 Vite 提示 ECharts 相关产物体积超过 500 kB 的默认告警线（约 1.1 MB，压缩后约 368 kB）。"
        "该告警不影响课程设计环境下的运行；若部署到公网，可进一步采用按需引入图表组件、路由懒加载和手动分包来降低首屏体积。"
        "本课程设计未进行大规模并发压力测试，性能结论仅基于当前演示数据规模。"
    )


# ---------------------------------------------------------------------------
# 第六章 部署与运行说明
# ---------------------------------------------------------------------------
def section_deployment(b: ReportBuilder) -> None:
    b.h1("六 部署与运行说明")

    b.h2("6.1 部署步骤")
    b.p("项目提供三种运行方式：H2 开发模式、本机 MySQL 模式和 Docker Compose 容器模式。开发和演示推荐使用 H2，"
        "需要验证 MySQL 兼容性时使用第二种，具备 Docker Desktop/WSL 2 的环境可使用第三种。")

    b.p(
        "**（1）H2 开发模式。** 安装 JDK 21 和 Node.js 24 后，在 `backend` 目录执行 Maven Wrapper 启动后端，"
        "在 `frontend` 目录安装依赖并启动 Vite。后端默认 dev profile，会从 classpath 下的数据库脚本初始化 4 个专业、"
        "12 个班级、16 名教师、120 名学生、24 门课程、108 个教学班和 1080 条选课记录。"
    )
    b.code(
        r"""cd backend
.\mvnw.cmd spring-boot:run
# 另开终端
cd frontend
pnpm install
pnpm dev""",
        font_size=8.5,
    )

    b.p(
        "**（2）本机 MySQL 模式。** 先执行三份 SQL 脚本完成建库、建表和测试数据导入，再通过环境变量指定 mysql profile。"
        "脚本按 `00_create_database.sql`、`01_schema.sql`、`02_data.sql` 的顺序执行；在 Bash 或 cmd 下可使用如下命令，"
        "PowerShell 下可用 mysql 客户端的 `SOURCE` 命令。"
    )
    b.code(
        r"""mysql --default-character-set=utf8mb4 -u root -p < database/00_create_database.sql
mysql --default-character-set=utf8mb4 -u root -p gradehub < database/01_schema.sql
mysql --default-character-set=utf8mb4 -u root -p gradehub < database/02_data.sql

cd backend
set SPRING_PROFILES_ACTIVE=mysql
set DB_URL=jdbc:mysql://127.0.0.1:3306/gradehub?useUnicode=true&characterEncoding=utf8&serverTimezone=Asia/Shanghai
set DB_USERNAME=gradehub
set DB_PASSWORD=gradehub123
.\mvnw.cmd spring-boot:run""",
        font_size=8.0,
    )

    b.p(
        "**（3）Docker Compose 容器模式。** 仓库根目录的 `docker-compose.yml` 定义 `db`、`backend`、`frontend` 三个服务："
        "`db` 使用 MySQL 8.4 并在首次创建数据卷时由 `docker/db-init.sql` 设置 utf8mb4 会话字符集，再按顺序 `SOURCE` 三份 SQL；"
        "`backend` 使用多阶段 Maven 镜像构建 Spring Boot JAR，以非 root 用户和 `mysql` profile 运行；"
        "`frontend` 使用 Node 构建后由 Nginx 监听 80 端口，并反向代理 `/api`。"
        "数据库不向宿主机暴露端口，避免与本机 MySQL 冲突；如需外部连接可自行增加 `3307:3306` 端口映射。"
    )
    b.code(
        r"""docker compose up -d --build --wait
docker compose ps
docker compose logs -f backend

# 浏览器访问
http://localhost:8088          # 前端
http://localhost:8080/api/...  # 后端 REST 接口
# 停止并保留数据
docker compose down
# 停止并清空数据库卷（下次会重新执行初始化 SQL）
docker compose down -v""",
        font_size=8.0,
    )
    b.p(
        "**实测验证。** 在 Windows 11 家庭版、Docker Desktop 4.103.0、Docker Engine 29.10.2、"
        "Docker Compose v5.8.1 和 WSL 3.0.5 环境中实际执行 `docker compose up -d --build --wait` 成功，"
        "`db`、`backend`、`frontend` 三个服务均为 healthy。访问 `http://localhost:8088` 可正常获得前端单页应用，"
        "`/api` 由 Nginx 反向代理到后端；管理员、教师和学生登录及主要业务接口均可用。"
    )
    b.p(
        "在该容器环境中，MySQL 8.4.13 中保存 137 个用户、4 个专业、12 个班级、120 名学生、16 名教师、24 门课程、"
        "108 个教学班、1080 条选课记录和 840 条已发布成绩；管理员姓名与学籍状态的中文字符串 HEX 经检查为正确 UTF-8，"
        "接口返回的中文姓名和课程名称也正常。使用同一浏览器冒烟脚本针对 `http://127.0.0.1:8088` 重新执行，"
        "14 个页面全部加载成功，控制台错误与异常 HTTP 响应均为 0。"
    )
    b.p(
        "MySQL 官方镜像初始化时，命令行客户端会话的默认字符集不是 utf8mb4，曾把中文测试数据保存为二次编码。"
        "项目保留 H2 可直接使用的原始 SQL，并增加 `docker/db-init.sql` 作为容器专用入口：先执行 `SET NAMES utf8mb4`，"
        "再 `SOURCE` 建库、建表和测试数据脚本。清空数据卷重新初始化后，数据库与接口中的中文均已验证正确。"
    )

    b.h2("6.2 系统运行环境要求与访问方式")
    b.p("推荐的客户端和服务器环境如表 6-1 所示。课程演示在 16 GB 内存的普通笔记本上即可运行；Docker 环境至少应准备 2 GB 可用内存。")
    b.table(
        caption="表6-1 运行环境要求",
        headers=["层次", "要求"],
        rows=[
            ("浏览器 / 前端", "支持 ES Module 的现代 Chromium 浏览器；Node.js 24（仅开发构建时需要）"),
            ("后端", "JDK 21；Spring Boot 4.2.1 可执行 JAR；端口 8080"),
            ("数据库", "H2 内存数据库用于开发；MySQL 8.0+ 用于持久化；容器编排使用 MySQL 8.4"),
            ("容器部署", "Docker Engine 24+ 与 Docker Compose v2；建议 Linux 容器模式，2 GB 以上可用内存"),
            ("硬件", "双核处理器、8 GB 内存、1 GB 可用磁盘（课程演示数据规模）"),
        ],
        widths=[3.2, 10.9],
        font_size=9.0,
        aligns=["left", "left"],
    )
    b.p(
        "H2 开发模式的前端地址为 `http://127.0.0.1:5173`，后端地址为 `http://localhost:8080`；Docker 模式的前端地址为 "
        "`http://localhost:8088`，后端地址仍为 `http://localhost:8080`。后端的业务接口统一以 `/api` 开头，"
        "健康检查使用 Spring Boot Actuator。项目源码仓库为 https://github.com/Past-redress/gradehub 。默认演示账号如表 6-2 所示。"
    )
    b.table(
        caption="表6-2 默认演示账号",
        headers=["角色", "账号", "密码", "说明"],
        rows=[
            ("教务管理员", "admin", "Admin@123", "全校数据、基础数据、教学班审核与质量分析"),
            ("教师", "T2023001", "Teacher@123", "本人授课工作台、成绩录入与提交"),
            ("学生", "2024010101", "Student@123", "本人成绩单、学业首页与学业分析"),
        ],
        widths=[2.2, 3.0, 2.8, 6.1],
        font_size=9.0,
        aligns=["left", "left", "left", "left"],
    )
    b.p(
        "登录页提供演示账号下拉框，分别对应管理员、教师和学生角色，选中后自动填充账号与密码。管理员可在教师和学生管理页面重置指定账号的密码；"
        "用户登录后可在个人菜单中修改自己的密码，修改成功后旧令牌失效，需要重新登录。演示数据是 H2 内存数据，"
        "后端重启即恢复；Docker 模式的 MySQL 数据保存在 `mysql_data` 卷中，可使用 `docker compose down -v` 清空重新初始化。"
    )


# ---------------------------------------------------------------------------
# 第七章 总结与展望
# ---------------------------------------------------------------------------
def section_summary(b: ReportBuilder) -> None:
    b.h1("七 总结与展望")

    b.h2("7.1 项目总结")
    b.p(
        "本课程设计完成了一个面向高校教学场景的大学成绩管理系统。系统以 9 张数据表承载账号、专业、班级、教师、学生、"
        "课程、教学班、选课与成绩数据，以 108 个教学班、1080 条选课记录和 840 条已发布总评作为基础演示数据，"
        "实现了管理员、教师、学生三类角色的完整业务闭环。管理员可以维护基础数据、编排教学班、同步名单并审核发布成绩；"
        "教师可以在本人教学班录入和提交成绩；学生可以查看按学期筛选的成绩单、学业首页和学业分析。"
    )
    b.p(
        "系统采用 Spring Boot 4.2.1 + Vue 3 的前后端分离架构，后端通过 Controller、Service、Repository、Domain、DTO 和 "
        "Security 分层保证职责清晰，前端通过 Vue Router、Axios、ECharts 和统一的组件样式构建响应式界面。访问令牌只保存摘要，"
        "密码使用 BCrypt，成绩状态机与完整性校验在服务端执行。项目同时提供 H2 开发数据和 MySQL 初始化脚本，"
        "在同一套代码下通过 profile 切换数据库，从而兼顾开发效率与部署一致性。界面采用黑白灰中性配色，以边框、字重和灰度区分层次；"
        "成绩录入按固定 30%/70% 计算总评，绩点由 60 分 1.0 线性递增到 100 分 5.0，累计 GPA 按课程学分加权。"
    )
    b.p(
        "从验证结果看，Maven 编译、pnpm 生产构建、接口调用、MySQL 8.0.45 与 Docker MySQL 8.4 全量导入、浏览器冒烟、"
        "窄屏检查和 Docker Compose 全栈启动均通过；14 个角色页面在桌面视口可正常加载，三个类别的测试账号均可完成各自的主要流程，"
        "容器 MySQL 初始化后的中文数据也已通过 HEX 和接口核对。项目源码已推送至 "
        "https://github.com/Past-redress/gradehub 。项目还通过统一的界面语言、"
        "访问令牌安全设计、可复用的组件和清晰的数据模型，为后续扩展选课、审批和教学质量分析等功能提供了基础。"
    )

    b.h2("7.2 遇到的问题及解决方法")
    b.p(
        "**（1）多角色权限与数据隔离。** 初期只在前端按角色隐藏菜单，容易出现直接访问接口越权的问题。"
        "解决方式是把角色判断放在服务端安全过滤器和服务方法中：接口路径按管理端、教师端和学生端分组，"
        "教师在读取或写入成绩时必须校验教学班归属，学生查询成绩时强制按本人账号取学生主键。前端仍保留导航权限控制，"
        "但只作为用户体验优化。"
    )
    b.p(
        "**（2）成绩状态与计算一致性。** 成绩涉及草稿、提交、发布和退回多个状态，若只在页面禁用输入，"
        "接口仍可能接受不合规修改。实现中把状态判断、完整性校验、总评计算和事务写入集中到 `GradeService`，"
        "并将 30%/70% 总评公式和线性绩点规则封装在 `GradeCalculator` 中，保证教师端预览、正式保存和成绩单查询使用同一口径。"
        "测试时对不完整教学班提交返回明确的 400 提示，验证了服务的拦截逻辑。"
    )
    b.p(
        "**（3）测试数据规模与数据库字符集。** 需要同时覆盖多专业、多班级、多学期和多状态。项目用 Python 脚本生成固定可复现的 "
        "SQL，按每个教学班 10 名学生组织选课记录；在 H2、MySQL 8.0.45 与 Docker MySQL 8.4.13 中分别导入并比较用户、"
        "教学班、选课和已发布成绩数量。容器初始化时发现官方 mysql 命令行客户端会话默认使用 latin1，直接导入 UTF-8 SQL "
        "会把管理员姓名等中文保存为二次编码。排查确认源 SQL 文件编码正确后，项目新增 `docker/db-init.sql`：先执行 "
        "`SET NAMES utf8mb4`，再 `SOURCE` 原始三份脚本。H2 不支持 `SET NAMES`，因此共享 SQL 保持原样，由 H2 直接加载。"
        "重新创建数据卷并初始化后，管理员姓名 HEX 为 `E7B3BBE7BB9FE7AEA1E79086E59198`，数据库与接口中文均正确。"
    )
    b.p(
        "**（4）窄屏图表的可读性。** 成绩趋势图在 390 像素宽度下，过长的学期标签会挤占横轴。解决方式是统一学期格式函数，"
        "将标签缩写为短学期名；同时让表格在窄屏下保留自身横向滚动，使页面宽度不随表格内容增大。"
        "此调整后重新进行浏览器冒烟检查，页面无横向溢出。"
    )
    b.p(
        "**（5）错误处理与运行结果可视化。** 前后端从零搭建时，未知接口会落到容器默认错误页，前端难以统一提示；"
        "通过全局异常处理器增加 404 分支，使所有错误返回一致的 `ApiError`。同时，为报告和演示加入截图脚本和浏览器控制台检查，"
        "使页面数量、接口错误和窄屏布局能够被自动记录。"
    )

    b.h2("7.3 系统不足与改进方向")
    b.p(
        "当前版本以课程设计演示为目标，仍有一些可以继续完善的地方。第一，系统没有独立的成绩变更审计日志，"
        "目前的状态字段仅能说明当前状态，不能追溯每一次分数修改的历史；后续可增加审计表记录操作人、时间、旧值和新值。"
        "第二，访问令牌保存在浏览器本地存储中，理论上面临 XSS 风险，后续可改为 HttpOnly Cookie 配合刷新令牌，"
        "并增加登录限流、验证码和密码重置流程。"
    )
    b.p(
        "第三，虽然已增加成绩规则单元测试，但整体仍以接口冒烟、浏览器冒烟、全量数据导入和容器启动为主，服务层与 Repository 级的测试覆盖仍不充分；"
        "仓库已增加 GitHub Actions 的 Docker Compose 验证工作流，但编写本报告时托管运行器的任务仍在排队，尚未取得完成结论。"
        "生产使用前应补充自动化测试，并在目标部署环境进行容量和并发验证。"
        "第四，Docker Compose 全栈已在本机 Docker Desktop + WSL 2 中实际构建并运行通过，Nginx、Spring Boot 与 MySQL 8.4 三个服务均为 healthy；"
        "尚未在独立 Linux Docker Engine 上进行长期稳定性和多实例并发验证。"
    )
    b.p(
        "第五，业务功能还可以继续扩展：学生自主选课与退课、重修与缓考管理、课程目标达成度、教学班容量上限的细粒度校验、"
        "成绩审核的多级审批和消息通知等。前端方面，当前 ECharts 产物体积偏大，可通过按需引入和路由分包进一步降低首屏加载；"
        "图表和表格也可以增加导出 Excel/PDF 的能力。以上改进不改变现有分层结构，可在已有模块边界上逐步迭代。"
    )


# ---------------------------------------------------------------------------
# 附录
# ---------------------------------------------------------------------------
def appendices(b: ReportBuilder) -> None:
    b.h1("附录")

    b.h2("附录1：主要源代码目录结构")
    b.code(
        r"""gradehub/
├─ backend/
│  ├─ src/main/java/com/jxust/gradehub/
│  │  ├─ common/          统一响应、异常处理、常量
│  │  ├─ config/          SecurityConfig、WebConfig
│  │  ├─ controller/      管理端、教师端、学生端和认证控制器
│  │  ├─ domain/          User、Major、ClassGroup、Teacher、Student、Course
│  │  │                   AuthToken、CourseOffering、Enrollment
│  │  ├─ dto/             请求、响应和统计 DTO
│  │  ├─ repository/      Spring Data JPA Repository
│  │  └─ service/         基础数据、教学班、成绩、门户和分析服务
│  ├─ src/main/resources/
│  │  ├─ application.yml  application-dev.yml  application-mysql.yml
│  │  └─ db/              01_schema.sql  02_data.sql
│  └─ pom.xml
├─ frontend/
│  ├─ src/
│  │  ├─ api/             Axios 封装与模块接口
│  │  ├─ components/      布局、卡片、图表、表格、表单、模态框
│  │  ├─ composables/     Toast、页面辅助逻辑
│  │  ├─ router/          路由与角色守卫
│  │  ├─ stores/          登录状态与本地存储
│  │  ├─ styles/          设计变量、组件样式、响应式和打印样式
│  │  ├─ utils/           日期、成绩、状态和图表格式化
│  │  └─ views/           admin/ teacher/ student/ 页面
│  ├─ Dockerfile  nginx.conf  package.json  vite.config.js
├─ database/
│  ├─ 00_create_database.sql
│  ├─ 01_schema.sql
│  ├─ 02_data.sql
│  └─ generate_seed.py
├─ docker/
│  └─ db-init.sql         容器初始化：SET NAMES utf8mb4 后加载 SQL
├─ .github/workflows/
│  └─ docker-verify.yml   GitHub Actions Docker Compose 验证
├─ scripts/
│  ├─ ui_capture.mjs      浏览器冒烟与截图
│  ├─ make_report_assets.py  报告图形生成
│  └─ build_report.py     报告排版构建
├─ docs/                  截图、验证输出、报告素材
├─ docker-compose.yml
├─ .env.example
├─ .gitignore
└─ README.md""",
        font_size=7.8,
    )

    b.new_page()
    b.h2("附录2：数据库建表 SQL 脚本")
    b.p(
        "以下为 `database/01_schema.sql` 的完整内容，按 MySQL 8 语法编写，并在 H2 的 MySQL 兼容模式下验证。"
        "建库语句 `00_create_database.sql` 独立执行，测试数据脚本 `02_data.sql` 由 `generate_seed.py` 生成，"
        "均随源代码一同提交。"
    )
    b.code(SCHEMA_FILE.read_text(encoding="utf-8"), font_size=7.2)

    b.new_page()
    b.h2("附录3：系统运行截图")
    b.p(
        "以下补充展示教师工作台和学生学业首页的运行情况。其余页面截图见第四章。"
    )
    b.image(CROPS / "teacher-dashboard.png", 11.2, "附图1 教师授课工作台")
    b.image(CROPS / "student-dashboard.png", 11.2, "附图2 学生学业首页")


def build_content(b: ReportBuilder) -> None:
    section_intro(b)
    section_requirements(b)
    section_design(b)
    section_implementation(b)
    section_testing(b)
    section_deployment(b)
    section_summary(b)
    appendices(b)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=str(REPORT_ASSETS / "report-draft.docx"), help="output docx path")
    parser.add_argument("--page-map", default="", help="JSON mapping from heading text to page numbers")
    parser.add_argument("--template", default=str(TEMPLATE), help="template docx")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    page_map: dict[str, str | int] = {}
    if args.page_map:
        page_map = json.loads(Path(args.page_map).read_text(encoding="utf-8"))

    b = ReportBuilder(args.template)
    b.add_toc(TOC_ENTRIES, page_map)
    build_content(b)
    b.save(args.out)

    missing = [title for title, _ in TOC_ENTRIES if page_map and title not in page_map]
    print(f"Wrote {args.out}")
    print(f"TOC entries: {len(TOC_ENTRIES)}; missing page numbers: {len(missing)}")
    for title in missing:
        print("  MISSING", title)


if __name__ == "__main__":
    main()
