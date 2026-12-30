#!/usr/bin/env python3
"""Generate reproducible demo data for GradeHub (output: 02_data.sql)."""
from __future__ import annotations

import random
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

OUT = Path(__file__).resolve().parent / "02_data.sql"
RNG = random.Random(20261231)

ADMIN_HASH = "$2a$10$yby94eumWbCdqsxZ39OBqu3kPZTvKGtRiQcCK1QHT2ZCt43u0vYQa"
TEACHER_HASH = "$2a$10$ZI6CJxwdZF1Nec1Uqc6M6uah2o58b/ftsyDZRHVQvxbpAEL/r3TM6"
STUDENT_HASH = "$2a$10$Sjd9/DBXGF1drfKcaPWn6.PGGbm.XpiHeOq0JvFTN84E2/xe58IDG"

SEMESTERS = ["2025-2026-1", "2025-2026-2", "2026-2027-1"]
SEMESTER_START = ["2025-09-01 08:00:00", "2026-03-01 08:00:00", "2026-09-01 08:00:00"]
SEMESTER_END = ["2026-01-12 17:00:00", "2026-07-06 17:00:00", "2026-12-28 17:00:00"]
OFFERING_CREATE = ["2025-08-25 09:00:00", "2026-02-20 09:00:00", "2026-08-25 09:00:00"]

MAJORS = [
    (1, "CS", "计算机科学与技术", "工业软件学院", "工学学士", 4, "面向软件产业培养计算机系统、算法与工程实践能力突出的应用型人才。"),
    (2, "SE", "软件工程", "工业软件学院", "工学学士", 4, "聚焦软件需求、设计、开发、测试与项目管理全生命周期能力培养。"),
    (3, "AI", "人工智能", "工业软件学院", "工学学士", 4, "培养机器学习、深度学习与智能系统开发方向的复合型工程人才。"),
    (4, "DS", "数据科学与大数据技术", "工业软件学院", "工学学士", 4, "培养大数据采集、存储、分析、挖掘与可视化能力的应用型人才。"),
]

TEACHERS = [
    (1, "张伟", "男", "教授"),
    (2, "李娜", "女", "副教授"),
    (3, "王强", "男", "讲师"),
    (4, "刘洋", "男", "讲师"),
    (5, "陈静", "女", "教授"),
    (6, "赵磊", "男", "副教授"),
    (7, "孙丽", "女", "讲师"),
    (8, "周涛", "男", "讲师"),
    (9, "吴敏", "女", "教授"),
    (10, "郑浩", "男", "副教授"),
    (11, "冯雪", "女", "讲师"),
    (12, "何俊", "男", "讲师"),
    (13, "徐峰", "男", "教授"),
    (14, "朱琳", "女", "副教授"),
    (15, "高远", "男", "讲师"),
    (16, "林月", "女", "讲师"),
]

CLASSES = []
for major_idx, major_code in enumerate(["CS", "SE", "AI", "DS"], start=1):
    full_name = ["计算机科学与技术", "软件工程", "人工智能", "数据科学与大数据技术"][major_idx - 1]
    for grade_year in (2023, 2024, 2025):
        class_id = len(CLASSES) + 1
        code = f"{major_code}{str(grade_year)[2:]}01"
        CLASSES.append({
            "id": class_id,
            "code": code,
            "name": f"{full_name}{grade_year}级01班",
            "major_id": major_idx,
            "major_code": major_code,
            "grade_year": grade_year,
            "advisor_id": class_id,
        })

COURSES = [
    (1, "CS101", "程序设计基础", "必修", 4.0, 64, "从零建立结构化程序设计思想，掌握基本语法、流程控制、函数与数组。"),
    (2, "CS102", "数据结构", "必修", 4.0, 64, "系统学习线性表、树、图及查找排序算法的实现与复杂度分析。"),
    (3, "CS103", "计算机组成原理", "必修", 3.5, 56, "理解计算机硬件组成、指令系统、存储层次与数据通路。"),
    (4, "CS104", "操作系统", "必修", 4.0, 64, "学习进程与线程、调度、同步互斥、内存管理与文件系统。"),
    (5, "CS105", "计算机网络", "必修", 3.5, 56, "掌握网络体系结构、TCP/IP 协议栈与常用网络应用原理。"),
    (6, "CS106", "数据库原理", "必修", 4.0, 64, "学习关系模型、SQL、事务、索引与数据库设计方法。"),
    (7, "CS107", "Web应用开发", "必修", 3.5, 56, "围绕前后端分离架构学习 Web 应用的设计、开发与部署。"),
    (8, "CS108", "软件工程", "必修", 3.0, 48, "掌握需求分析、软件设计、测试、维护与项目管理基本方法。"),
    (9, "CS109", "算法设计与分析", "选修", 3.0, 48, "学习分治、动态规划、贪心与图算法等经典算法设计策略。"),
    (10, "CS110", "人工智能导论", "选修", 2.5, 40, "了解人工智能发展脉络、知识表示、搜索与机器学习基础。"),
    (11, "CS111", "机器学习", "选修", 3.0, 48, "学习监督学习、无监督学习、模型评估与特征工程方法。"),
    (12, "CS112", "数据挖掘", "选修", 3.0, 48, "掌握关联规则、聚类、分类与数据预处理等挖掘技术。"),
    (13, "CS113", "大数据技术基础", "必修", 3.0, 48, "了解分布式存储、MapReduce 与大数据生态组件。"),
    (14, "CS114", "云原生与容器技术", "实践", 2.5, 40, "通过实验掌握容器、镜像、编排与应用上云的基本流程。"),
    (15, "CS115", "软件测试", "实践", 2.5, 40, "学习单元测试、集成测试、系统测试与测试用例设计。"),
    (16, "CS116", "编译原理", "必修", 3.5, 56, "学习词法分析、语法分析、语义分析与代码生成基础。"),
    (17, "CS117", "信息安全基础", "选修", 2.5, 40, "了解密码学基础、访问控制、Web 安全与常见攻击防护。"),
    (18, "CS118", "移动应用开发", "实践", 2.5, 40, "通过项目实践掌握移动端界面、交互与接口联调。"),
    (19, "SE201", "面向对象程序设计", "必修", 3.5, 56, "深入理解封装、继承、多态与面向对象设计原则。"),
    (20, "SE202", "设计模式", "选修", 2.5, 40, "学习常用创建型、结构型与行为型设计模式及适用场景。"),
    (21, "SE203", "前端框架技术", "实践", 3.0, 48, "基于现代前端框架完成组件化开发、状态管理与路由实践。"),
    (22, "AI201", "深度学习", "选修", 3.0, 48, "学习神经网络基础、卷积网络、循环网络与模型训练技巧。"),
    (23, "AI202", "自然语言处理", "选修", 3.0, 48, "了解文本表示、序列模型、文本分类与信息抽取方法。"),
    (24, "DS201", "数据可视化技术", "实践", 2.5, 40, "通过图表与仪表盘实践掌握数据可视化表达方法。"),
]
COURSE_BY_ID = {row[0]: row for row in COURSES}

PACKS = {
    "CS": {
        "2025-2026-1": [1, 2, 9],
        "2025-2026-2": [3, 4, 6],
        "2026-2027-1": [5, 7, 16],
    },
    "SE": {
        "2025-2026-1": [1, 19, 18],
        "2025-2026-2": [2, 6, 20],
        "2026-2027-1": [8, 15, 21],
    },
    "AI": {
        "2025-2026-1": [1, 10, 9],
        "2025-2026-2": [2, 11, 6],
        "2026-2027-1": [5, 22, 23],
    },
    "DS": {
        "2025-2026-1": [1, 9, 13],
        "2025-2026-2": [2, 17, 6],
        "2026-2027-1": [7, 14, 24],
    },
}

SURNAMES = list("王李张刘陈杨黄赵吴周徐孙马朱胡郭何高林罗郑梁谢宋唐许韩冯邓曹")
MALE_GIVEN = [
    "浩然", "子轩", "宇航", "俊杰", "泽宇", "明哲", "文博", "天佑", "嘉豪", "志强",
    "伟", "磊", "涛", "鹏", "晨", "睿", "博文", "思远", "晨曦", "一鸣",
    "家乐", "子涵", "铭轩", "振宇", "昊天", "俊豪", "逸飞", "梓豪", "文轩", "景行",
]
FEMALE_GIVEN = [
    "欣怡", "雨涵", "梓萱", "诗涵", "静怡", "梦琪", "佳怡", "语嫣", "思琪", "可馨",
    "妍", "婷", "雪", "颖", "丹", "悦", "晴", "瑶", "琪", "慧",
    "晓彤", "依琳", "若溪", "心怡", "雅静", "佳宁", "书涵", "蕊", "思彤", "婉清",
]


def sql_text(value: str) -> str:
    assert "'" not in value and "\\" not in value, value
    return f"'{value}'"


def clamp(value: float, low: float = 35.0, high: float = 100.0) -> float:
    return max(low, min(high, value))


def one(value: float) -> Decimal:
    return Decimal(str(round(value, 1))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def calc_final(regular: Decimal, exam: Decimal, weight: str) -> Decimal:
    return (regular * Decimal(weight) + exam * (Decimal("1") - Decimal(weight))).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_UP
    )


def grade_point(final: Decimal) -> str:
    score = float(final)
    for threshold, point in [
        (90, "4.00"), (85, "3.70"), (82, "3.30"), (78, "3.00"), (75, "2.70"),
        (72, "2.30"), (68, "2.00"), (64, "1.50"), (60, "1.00"),
    ]:
        if score >= threshold:
            return point
    return "0.00"


def letter_grade(final: Decimal) -> str:
    score = float(final)
    for threshold, letter in [
        (90, "A"), (85, "A-"), (82, "B+"), (78, "B"), (75, "B-"),
        (72, "C+"), (68, "C"), (64, "C-"), (60, "D"),
    ]:
        if score >= threshold:
            return letter
    return "F"


def batch_insert(table: str, columns: list[str], rows: list[list[str]], chunk: int = 200) -> list[str]:
    lines: list[str] = []
    for start in range(0, len(rows), chunk):
        lines.append(f"INSERT INTO {table} ({', '.join(columns)}) VALUES")
        part = rows[start:start + chunk]
        for index, row in enumerate(part):
            lines.append("  (" + ", ".join(row) + ")" + (";" if index == len(part) - 1 else ","))
    return lines


def build_students() -> tuple[list[dict], list[str]]:
    students: list[dict] = []
    used_names: set[str] = set()
    user_id = 17
    for class_info in CLASSES:
        for seq in range(1, 11):
            student_id = len(students) + 1
            user_id += 1
            gender = "男" if seq % 2 == 1 else "女"
            given = MALE_GIVEN if gender == "男" else FEMALE_GIVEN
            name = ""
            while not name or name in used_names:
                name = RNG.choice(SURNAMES) + RNG.choice(given)
            used_names.add(name)
            student_no = f"{class_info['grade_year']}{class_info['major_id']:02d}01{seq:02d}"
            students.append({
                "id": student_id,
                "user_id": user_id,
                "student_no": student_no,
                "gender": gender,
                "class_group_id": class_info["id"],
                "enrollment_year": class_info["grade_year"],
                "name": name,
            })
            assert len(student_no) == 10
    return students, sorted(used_names)


def main() -> None:
    students, names = build_students()
    assert len(students) == 120 and len(names) == 120

    user_rows: list[list[str]] = []
    user_rows.append([
        "1", sql_text("admin"), sql_text(ADMIN_HASH), sql_text("系统管理员"),
        sql_text("ADMIN"), "1", sql_text("admin@jxust.edu.cn"), sql_text("13907970001"),
        sql_text("2026-12-28 09:00:00"), sql_text("2024-01-01 08:00:00"),
    ])
    for tid, name, gender, title in TEACHERS:
        user_id = tid + 1
        no = f"T2023{tid:03d}"
        user_rows.append([
            str(user_id), sql_text(no), sql_text(TEACHER_HASH), sql_text(name),
            sql_text("TEACHER"), "1", sql_text(f"{no.lower()}@jxust.edu.cn"),
            sql_text(f"1380797{tid:04d}"), "NULL", sql_text(f"{2019 - (tid % 6)}-08-20 09:00:00"),
        ])
    for student in students:
        user_rows.append([
            str(student["user_id"]), sql_text(student["student_no"]), sql_text(STUDENT_HASH),
            sql_text(student["name"]), sql_text("STUDENT"), "1",
            sql_text(f"{student['student_no']}@stu.jxust.edu.cn"),
            sql_text(f"139{70000000 + student['id']:08d}"), "NULL",
            sql_text(f"{student['enrollment_year']}-08-25 08:00:00"),
        ])

    major_rows = [
        [str(m[0]), sql_text(m[1]), sql_text(m[2]), sql_text(m[3]), sql_text(m[4]), str(m[5]), sql_text(m[6])]
        for m in MAJORS
    ]

    teacher_rows = []
    for tid, name, gender, title in TEACHERS:
        major_id = (tid - 1) // 4 + 1
        teacher_rows.append([
            str(tid), str(tid + 1), sql_text(f"T2023{tid:03d}"), sql_text(gender), sql_text(title),
            str(major_id), sql_text(f"1380797{tid:04d}"), sql_text(f"t2023{tid:03d}@jxust.edu.cn"),
            sql_text(f"{2019 - (tid % 6)}-09-01"), sql_text(f"{2019 - (tid % 6)}-08-20 09:00:00"),
        ])

    class_rows = [
        [str(c["id"]), sql_text(c["code"]), sql_text(c["name"]), str(c["major_id"]),
         str(c["grade_year"]), str(c["advisor_id"]), sql_text(f"{c['grade_year']}-09-01 08:00:00")]
        for c in CLASSES
    ]

    student_rows = [
        [str(s["id"]), str(s["user_id"]), sql_text(s["student_no"]), sql_text(s["gender"]),
         str(s["class_group_id"]), str(s["enrollment_year"]),
         sql_text(f"139{70000000 + s['id']:08d}"),
         sql_text(f"{s['student_no']}@stu.jxust.edu.cn"), sql_text("在读"),
         sql_text(f"{s['enrollment_year']}-08-25 08:00:00")]
        for s in students
    ]

    course_rows = [
        [str(c[0]), sql_text(c[1]), sql_text(c[2]), sql_text(c[3]), f"{c[4]:.1f}", str(c[5]),
         sql_text("工业软件学院"), sql_text(c[6]), sql_text("2023-01-10 08:00:00")]
        for c in COURSES
    ]

    schedules = ["周一 1-2节", "周二 3-4节", "周三 5-6节", "周四 7-8节", "周五 1-2节", "周一 5-6节", "周三 1-2节"]
    locations = ["逸夫楼A201", "软件楼B305", "信息楼C102", "实验楼D401", "教学楼E203", "信息楼C305"]

    ability = {s["id"]: max(-14.0, min(12.0, RNG.gauss(0, 6.5))) for s in students}
    # Two lower-achieving students make the warning list meaningful.
    ability[17] = -13.0
    ability[54] = -11.5

    offering_rows: list[list[str]] = []
    enrollment_rows: list[list[str]] = []
    offering_id = 0
    enrollment_id = 0
    fail_count = 0
    final_count = 0
    draft_count = 0
    submitted_count = 0
    published_count = 0
    current_offering_count = 0

    for term_idx, semester in enumerate(SEMESTERS):
        for class_info in CLASSES:
            for slot, course_id in enumerate(PACKS[class_info["major_code"]][semester]):
                offering_id += 1
                course = COURSE_BY_ID[course_id]
                weight = "0.50" if course[3] == "实践" else "0.40"
                major_offset = (class_info["major_id"] - 1) * 4
                teacher_id = major_offset + ((course_id - 1) % 4) + 1
                if term_idx < 2:
                    status = "PUBLISHED"
                else:
                    status = ["SUBMITTED", "PUBLISHED", "DRAFT"][(class_info["id"] + slot) % 3]
                    current_offering_count += 1
                if status == "DRAFT":
                    draft_count += 1
                elif status == "SUBMITTED":
                    submitted_count += 1
                else:
                    published_count += 1

                created = datetime.strptime(OFFERING_CREATE[term_idx], "%Y-%m-%d %H:%M:%S")
                created += timedelta(minutes=offering_id * 3)
                offering_rows.append([
                    str(offering_id), str(course_id), str(teacher_id), str(class_info["id"]),
                    sql_text(semester),
                    sql_text(schedules[(offering_id + class_info["id"]) % len(schedules)]),
                    sql_text(locations[(offering_id * 3 + class_info["id"]) % len(locations)]),
                    "60", weight, sql_text(status), sql_text(created.strftime("%Y-%m-%d %H:%M:%S")),
                ])

                class_student_start = (class_info["id"] - 1) * 10 + 1
                class_students = students[class_student_start - 1:class_student_start + 9]
                offering_shift_reg = RNG.gauss(0, 2.5)
                offering_shift_exam = RNG.gauss(0, 2.8)
                for idx, student in enumerate(class_students):
                    enrollment_id += 1
                    regular = one(clamp(75 + ability[student["id"]] + RNG.gauss(0, 4.5) + offering_shift_reg))
                    exam = one(clamp(72 + ability[student["id"]] + RNG.gauss(0, 5.5) + offering_shift_exam))
                    has_regular, has_exam = True, True
                    if status == "DRAFT":
                        has_regular = idx < 8
                        has_exam = idx < 6
                    final = calc_final(regular, exam, weight) if has_regular and has_exam else None
                    gp = grade_point(final) if final is not None else None
                    letter = letter_grade(final) if final is not None else None
                    if final is not None:
                        final_count += 1
                        if final < Decimal("60"):
                            fail_count += 1
                        remark = "需参加补考" if final < Decimal("60") else ("表现优秀" if final >= Decimal("90") else None)
                    elif status == "DRAFT" and has_regular:
                        remark = "待补录期末成绩"
                    elif status == "DRAFT":
                        remark = "尚未录入成绩"
                    else:
                        remark = None
                    created_at = SEMESTER_START[term_idx]
                    if final is not None or has_regular:
                        updated_at = SEMESTER_END[term_idx]
                    else:
                        updated_at = None
                    enrollment_rows.append([
                        str(enrollment_id), str(offering_id), str(student["id"]),
                        str(regular) if has_regular else "NULL",
                        str(exam) if has_exam else "NULL",
                        str(final) if final is not None else "NULL",
                        gp if gp is not None else "NULL",
                        sql_text(letter) if letter is not None else "NULL",
                        sql_text(remark) if remark is not None else "NULL",
                        sql_text(created_at),
                        sql_text(updated_at) if updated_at is not None else "NULL",
                    ])

    assert offering_id == 108
    assert enrollment_id == 1080
    assert len(offering_rows) == 108
    assert len(enrollment_rows) == 1080
    # Every year/major combination should have an equal spread of offering statuses in current term.
    assert draft_count == 12 and submitted_count == 12 and published_count == 84

    lines: list[str] = []
    lines.append("-- GradeHub 大学成绩管理系统 - 测试数据")
    lines.append("-- 由 database/generate_seed.py 以固定随机种子生成，可在 MySQL 8 / H2 MySQL 模式执行")
    lines.append("-- 规模：1 管理员、16 教师、120 学生、4 专业、12 班级、24 课程、108 教学班、1080 选课成绩记录")
    lines.append("-- 密码明文：管理员 Admin@123；教师 Teacher@123；学生 Student@123")
    lines.append("")
    lines.extend(batch_insert("sys_user", [
        "id", "username", "password_hash", "real_name", "role", "enabled", "email", "phone",
        "last_login_at", "created_at",
    ], user_rows))
    lines.append("")
    lines.extend(batch_insert("major", [
        "id", "code", "name", "college", "degree", "duration", "description",
    ], major_rows))
    lines.append("")
    lines.extend(batch_insert("teacher", [
        "id", "user_id", "teacher_no", "gender", "title", "major_id", "phone", "email",
        "hire_date", "created_at",
    ], teacher_rows))
    lines.append("")
    lines.extend(batch_insert("class_group", [
        "id", "code", "name", "major_id", "grade_year", "advisor_id", "created_at",
    ], class_rows))
    lines.append("")
    lines.extend(batch_insert("student", [
        "id", "user_id", "student_no", "gender", "class_group_id", "enrollment_year",
        "phone", "email", "status", "created_at",
    ], student_rows))
    lines.append("")
    lines.extend(batch_insert("course", [
        "id", "code", "name", "category", "credits", "hours", "college", "description", "created_at",
    ], course_rows))
    lines.append("")
    lines.extend(batch_insert("course_offering", [
        "id", "course_id", "teacher_id", "class_group_id", "semester", "schedule", "location",
        "capacity", "regular_weight", "grade_status", "created_at",
    ], offering_rows, chunk=60))
    lines.append("")
    lines.extend(batch_insert("enrollment", [
        "id", "offering_id", "student_id", "regular_score", "exam_score", "final_score",
        "grade_point", "letter_grade", "remark", "created_at", "updated_at",
    ], enrollment_rows, chunk=200))
    lines.append("")

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT} ({OUT.stat().st_size} bytes)")
    print(f"users={len(user_rows)} students={len(students)} offerings={offering_id} enrollments={enrollment_id}")
    print(f"final records={final_count}, failures={fail_count}, current offerings={current_offering_count}")
    print(f"current term statuses: DRAFT={draft_count}, SUBMITTED={submitted_count}, PUBLISHED including history={published_count}")


if __name__ == "__main__":
    main()
