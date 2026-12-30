"""Generate diagrams used by the GradeHub course-design report.

The script only depends on Pillow and the Chinese fonts bundled with Windows.
It produces:
  docs/report/er-diagram.png
  docs/report/architecture.png
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Sequence

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "report"
OUT.mkdir(parents=True, exist_ok=True)

SCALE = 2  # supersampling factor for smoother text and lines

FONT_REGULAR = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"

COLORS = {
    "ink": "#172033",
    "muted": "#667085",
    "line": "#94A3B8",
    "blue": "#2557D6",
    "blue_soft": "#EEF4FF",
    "teal": "#0F766E",
    "teal_soft": "#E8FBF7",
    "orange": "#C2410C",
    "orange_soft": "#FFF4E8",
    "violet": "#6D28D9",
    "violet_soft": "#F5EEFF",
    "green": "#15803D",
    "green_soft": "#ECFDF3",
    "white": "#FFFFFF",
    "border": "#DDE5F1",
}


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REGULAR, size * SCALE)


def S(value: float) -> int:
    return int(round(value * SCALE))


class Board:
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.image = Image.new("RGB", (S(width), S(height)), COLORS["white"])
        self.draw = ImageDraw.Draw(self.image)

    def line(self, points: Sequence[tuple[float, float]], color: str, width: int = 3, dash: bool = False):
        if dash:
            for start, end in zip(points, points[1:]):
                if start is None or end is None:
                    continue
                self._dashed_segment(start, end, color, width)
            return
        self.draw.line([(S(x), S(y)) for x, y in points], fill=color, width=S(width), joint="curve")

    def _dashed_segment(self, start, end, color, width):
        import math

        x1, y1 = start
        x2, y2 = end
        length = math.hypot(x2 - x1, y2 - y1)
        if length <= 0:
            return
        dash, gap = 11, 8
        position = 0
        while position < length:
            a = position / length
            b = min(position + dash, length) / length
            self.draw.line(
                [(S(x1 + (x2 - x1) * a), S(y1 + (y2 - y1) * a)),
                 (S(x1 + (x2 - x1) * b), S(y1 + (y2 - y1) * b))],
                fill=color, width=S(width)
            )
            position += dash + gap

    def arrow(self, point, previous, color: str, size: int = 12):
        import math

        x2, y2 = point
        x1, y1 = previous
        angle = math.atan2(y2 - y1, x2 - x1)
        left = (x2 - size * math.cos(angle - math.pi / 7), y2 - size * math.sin(angle - math.pi / 7))
        right = (x2 - size * math.cos(angle + math.pi / 7), y2 - size * math.sin(angle + math.pi / 7))
        self.draw.polygon(
            [(S(x2), S(y2)), (S(left[0]), S(left[1])), (S(right[0]), S(right[1]))],
            fill=color,
        )

    def curve(self, points: Sequence[tuple[float, float]], color: str, width: int = 3,
              arrow: bool = True, dash: bool = False):
        self.line(points, color, width, dash=dash)
        if arrow and len(points) >= 2:
            self.arrow(points[-1], points[-2], color)

    def label(self, text: str, x: float, y: float, color: str = COLORS["blue"],
              size: int = 24, bold: bool = True, bg: str | None = None):
        f = font(size, bold)
        bbox = self.draw.textbbox((S(x), S(y)), text, font=f, anchor="mm")
        if bg:
            padding_x, padding_y = 8, 4
            self.draw.rounded_rectangle(
                (bbox[0] - padding_x, bbox[1] - padding_y, bbox[2] + padding_x, bbox[3] + padding_y),
                radius=S(8), fill=bg,
            )
        self.draw.text((S(x), S(y)), text, font=f, fill=color, anchor="mm")

    def text(self, value: str, x: float, y: float, size: int = 28, bold: bool = False,
             color: str = COLORS["ink"], anchor: str = "la"):
        self.draw.text((S(x), S(y)), value, font=font(size, bold), fill=color, anchor=anchor)

    def save(self, filename: str):
        final = self.image.resize((self.width, self.height), Image.Resampling.LANCZOS)
        final.save(OUT / filename, format="PNG", optimize=True)


def bezier(p0, p1, p2, p3, steps: int = 70):
    points = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1 - t
        x = mt ** 3 * p0[0] + 3 * mt ** 2 * t * p1[0] + 3 * mt * t ** 2 * p2[0] + t ** 3 * p3[0]
        y = mt ** 3 * p0[1] + 3 * mt ** 2 * t * p1[1] + 3 * mt * t ** 2 * p2[1] + t ** 3 * p3[1]
        points.append((x, y))
    return points


def point_on(points, ratio: float):
    index = min(len(points) - 1, max(0, int(round((len(points) - 1) * ratio))))
    return points[index]


def draw_title(board: Board, title: str, subtitle: str, legend: str | None = None):
    board.text(title, 70, 38, size=48, bold=True, color=COLORS["ink"])
    board.text(subtitle, 72, 102, size=23, color=COLORS["muted"])
    if legend:
        board.text(legend, 1930, 62, size=23, color=COLORS["muted"], anchor="ra")


def draw_er_box(board: Board, key: str, title: str, attrs: Iterable[tuple[str, str]],
                x: float, y: float, color: str, soft: str, width: float = 440) -> dict:
    attrs = list(attrs)
    height = 90 + len(attrs) * 44
    radius = 18

    # Outer card
    board.draw.rounded_rectangle(
        (S(x), S(y), S(x + width), S(y + height)),
        radius=S(radius), fill=COLORS["white"], outline=color, width=S(3),
    )
    # Header and body panels
    board.draw.rounded_rectangle(
        (S(x + 3), S(y + 3), S(x + width - 3), S(y + 76)),
        radius=S(radius - 3), fill=color,
    )
    # Square off the bottom of the header so the seam is straight.
    board.draw.rectangle(
        (S(x + 3), S(y + 48), S(x + width - 3), S(y + 76)),
        fill=color,
    )
    board.draw.rounded_rectangle(
        (S(x + 3), S(y + 74), S(x + width - 3), S(y + height - 3)),
        radius=S(radius - 3), fill=COLORS["white"],
    )

    board.text(title, x + 24, y + 9, size=35, bold=True, color=COLORS["white"])
    board.text(key, x + 26, y + 50, size=19, color="#E7EEFF")

    top = y + 92
    for index, (tag, name) in enumerate(attrs):
        row_y = top + index * 44
        field_x = x + 28
        if tag:
            tag_color = COLORS["blue"] if tag == "PK" else COLORS["orange"]
            board.draw.rounded_rectangle(
                (S(field_x), S(row_y + 1), S(field_x + 48), S(row_y + 30)),
                radius=S(7), fill=tag_color,
            )
            board.text(tag, field_x + 24, row_y + 13, size=18, bold=True, color=COLORS["white"], anchor="mm")
            field_x += 62
        board.text(name, field_x, row_y - 1, size=29, color=COLORS["ink"])

    return {
        "x": x, "y": y, "w": width, "h": height,
        "left": (x, y + height / 2),
        "right": (x + width, y + height / 2),
        "top": (x + width / 2, y),
        "bottom": (x + width / 2, y + height),
        "cx": x + width / 2,
        "cy": y + height / 2,
    }


def make_er_diagram():
    blue = COLORS["blue"]
    teal = COLORS["teal"]
    orange = COLORS["orange"]
    violet = COLORS["violet"]

    # Connectors are drawn before cards so that their ends are covered cleanly.
    board = Board(2000, 1800)
    draw_title(
        board,
        "GradeHub 核心数据实体关系（E-R 图）",
        "PK 主键 / FK 外键；边上 1、N 表示一对多关系，橙色虚线表示教学班指导教师关系。",
        "数据库：gradehub（MySQL 8 / H2 MySQL 模式）",
    )

    # Geometry for every card, matching the attributes used below.
    geo = {
        "user": {"x": 80, "y": 160, "w": 440, "n": 4},
        "token": {"x": 1380, "y": 160, "w": 440, "n": 4},
        "major": {"x": 760, "y": 160, "w": 440, "n": 4},
        "teacher": {"x": 240, "y": 520, "w": 440, "n": 5},
        "klass": {"x": 760, "y": 520, "w": 440, "n": 5},
        "course": {"x": 1400, "y": 520, "w": 440, "n": 5},
        "student": {"x": 460, "y": 900, "w": 440, "n": 5},
        "offering": {"x": 1220, "y": 900, "w": 440, "n": 6},
    }
    for key, value in geo.items():
        value["h"] = 90 + value["n"] * 44

    def box(key):
        g = geo[key]
        return {
            **g,
            "cx": g["x"] + g["w"] / 2,
            "cy": g["y"] + g["h"] / 2,
            "left": (g["x"], g["y"] + g["h"] / 2),
            "right": (g["x"] + g["w"], g["y"] + g["h"] / 2),
            "top": (g["x"] + g["w"] / 2, g["y"]),
            "bottom": (g["x"] + g["w"] / 2, g["y"] + g["h"]),
        }

    b = {key: box(key) for key in geo}
    edge = "#7D8AA1"

    # system user -> auth token，走图表顶部的独立通道，避免遮挡其他实体。
    lane_y = 145
    board.line(
        [(b["user"]["cx"], b["user"]["y"]), (b["user"]["cx"], lane_y),
         (b["token"]["cx"], lane_y), (b["token"]["cx"], b["token"]["y"])],
        edge, 3,
    )
    board.arrow((b["token"]["cx"], b["token"]["y"]), (b["token"]["cx"], lane_y), edge)
    board.label("1", b["user"]["cx"] + 42, lane_y, size=21, bg=COLORS["white"])
    board.label("N", b["token"]["cx"] - 42, lane_y, size=21, bg=COLORS["white"])

    # major -> teacher
    points = bezier(b["major"]["bottom"], (b["major"]["cx"], 480), (b["teacher"]["cx"] + 80, 475), b["teacher"]["top"])
    board.curve(points, edge, width=3)
    board.label("1", *point_on(points, 0.1), size=22, bg=COLORS["white"])
    board.label("N", *point_on(points, 0.9), size=22, bg=COLORS["white"])

    # major -> class group
    points = bezier(b["major"]["bottom"], (b["major"]["cx"] - 30, 470), (b["klass"]["cx"] + 40, 470), b["klass"]["top"])
    board.curve(points, edge, width=3)
    board.label("1", *point_on(points, 0.1), size=22, bg=COLORS["white"])
    board.label("N", *point_on(points, 0.9), size=22, bg=COLORS["white"])

    # teacher (advisor) -> class group, optional and dashed
    board.curve([b["teacher"]["right"], b["klass"]["left"]], "#9A6B1F", width=3, dash=True)
    board.label("指导", (b["teacher"]["right"][0] + b["klass"]["left"][0]) / 2, b["teacher"]["right"][1] - 34, color="#9A6B1F", size=22, bg=COLORS["white"])
    board.label("0..1", b["teacher"]["right"][0] + 30, b["teacher"]["right"][1] + 26, color="#9A6B1F", size=18, bg=COLORS["white"])
    board.label("N", b["klass"]["left"][0] - 18, b["klass"]["left"][1] + 26, color="#9A6B1F", size=20, bg=COLORS["white"])

    # class group -> student
    points = bezier(b["klass"]["bottom"], (b["klass"]["cx"] - 40, 865), (b["student"]["cx"] + 70, 870), b["student"]["top"])
    board.curve(points, edge, width=3)
    board.label("1", *point_on(points, 0.12), size=22, bg=COLORS["white"])
    board.label("N", *point_on(points, 0.88), size=22, bg=COLORS["white"])

    # teacher -> course offering
    points = bezier(b["teacher"]["bottom"], (b["teacher"]["cx"], 875), (800, 845), b["offering"]["top"])
    board.curve(points, edge, width=3)
    board.label("1", *point_on(points, 0.08), size=22, bg=COLORS["white"])
    board.label("N", *point_on(points, 0.92), size=22, bg=COLORS["white"])

    # class group -> course offering
    points = bezier((b["klass"]["x"] + 300, b["klass"]["y"] + b["klass"]["h"]), (b["klass"]["x"] + 310, 850), (b["offering"]["cx"] - 80, 860), b["offering"]["top"])
    board.curve(points, edge, width=3)
    board.label("1", *point_on(points, 0.14), size=22, bg=COLORS["white"])
    board.label("N", *point_on(points, 0.9), size=22, bg=COLORS["white"])

    # course -> course offering
    points = bezier(b["course"]["bottom"], (b["course"]["cx"], 840), (b["offering"]["cx"] + 90, 850), (b["offering"]["x"] + 300, b["offering"]["y"]))
    board.curve(points, edge, width=3)
    board.label("1", *point_on(points, 0.12), size=22, bg=COLORS["white"])
    board.label("N", *point_on(points, 0.9), size=22, bg=COLORS["white"])

    # student -> enrollment
    enrollment_geo = {"x": 840, "y": 1320, "w": 440, "n": 5}
    enrollment_h = 90 + enrollment_geo["n"] * 44
    enrollment_left = (enrollment_geo["x"], enrollment_geo["y"] + enrollment_h / 2)
    enrollment_top = (enrollment_geo["x"] + enrollment_geo["w"] / 2, enrollment_geo["y"])
    points = bezier(b["student"]["bottom"], (b["student"]["cx"], 1250), (enrollment_geo["x"] + 170, 1260), enrollment_left)
    board.curve(points, edge, width=3)
    board.label("1", *point_on(points, 0.14), size=22, bg=COLORS["white"])
    board.label("N", *point_on(points, 0.88), size=22, bg=COLORS["white"])

    # offering -> enrollment
    points = bezier(b["offering"]["bottom"], (b["offering"]["cx"], 1290), (enrollment_geo["x"] + 280, 1280), (enrollment_geo["x"] + 300, enrollment_geo["y"]))
    board.curve(points, edge, width=3)
    board.label("1", *point_on(points, 0.14), size=22, bg=COLORS["white"])
    board.label("N", *point_on(points, 0.9), size=22, bg=COLORS["white"])

    # Draw cards on top of connectors
    draw_er_box(board, "sys_user", "系统用户", [
        ("PK", "id"), ("", "username"), ("", "real_name"), ("", "role"),
    ], 80, 160, blue, COLORS["blue_soft"])
    draw_er_box(board, "auth_token", "登录令牌", [
        ("PK", "id"), ("FK", "user_id"), ("", "token_hash"), ("", "expires_at"),
    ], 1380, 160, blue, COLORS["blue_soft"])
    draw_er_box(board, "major", "专业", [
        ("PK", "id"), ("", "code"), ("", "name"), ("", "college"),
    ], 760, 160, teal, COLORS["teal_soft"])
    draw_er_box(board, "teacher", "教师", [
        ("PK", "id"), ("FK", "user_id"), ("", "teacher_no"), ("FK", "major_id"), ("", "title"),
    ], 240, 520, teal, COLORS["teal_soft"])
    draw_er_box(board, "class_group", "行政班", [
        ("PK", "id"), ("", "code"), ("", "name"), ("FK", "major_id"), ("FK", "advisor_id"),
    ], 760, 520, teal, COLORS["teal_soft"])
    draw_er_box(board, "course", "课程", [
        ("PK", "id"), ("", "code"), ("", "name"), ("", "category"), ("", "credits"),
    ], 1400, 520, violet, COLORS["violet_soft"])
    draw_er_box(board, "student", "学生", [
        ("PK", "id"), ("FK", "user_id"), ("", "student_no"), ("FK", "class_group_id"), ("", "status"),
    ], 460, 900, teal, COLORS["teal_soft"])
    draw_er_box(board, "course_offering", "教学班", [
        ("PK", "id"), ("FK", "course_id"), ("FK", "teacher_id"),
        ("FK", "class_group_id"), ("", "semester"), ("", "grade_status"),
    ], 1220, 900, orange, COLORS["orange_soft"])
    draw_er_box(board, "enrollment", "选课/成绩", [
        ("PK", "id"), ("FK", "offering_id"), ("FK", "student_id"),
        ("", "regular_score"), ("", "exam_score"), ("", "final_score"), ("", "grade_point"),
    ], 840, 1320, orange, COLORS["orange_soft"])

    # Legend pieces bottom-left, away from boxes
    board.text(
        "说明：E-R 图展示核心字段；系统用户与教师/学生通过 user_id 建立 1:0..1 档案关联，为保持布局清晰未画连线；完整字段与约束见 3.3.2 节。",
        72, 1752, size=20, color=COLORS["muted"],
    )
    board.save("er-diagram.png")


def make_architecture_diagram():
    board = Board(2000, 1320)
    draw_title(
        board,
        "GradeHub 系统总体架构",
        "前后端分离、分层解耦；开发环境使用 Vite + H2，容器环境使用 Nginx + MySQL 8.4。",
        "Docker Compose 一键部署",
    )

    def layer(y, height, name, color, soft, blocks):
        x0, x1 = 130, 1870
        board.draw.rounded_rectangle(
            (S(x0), S(y), S(x1), S(y + height)),
            radius=S(20), fill=soft, outline="#D8E2F2", width=S(2),
        )
        board.draw.rounded_rectangle(
            (S(x0 + 16), S(y + 16), S(x0 + 190), S(y + height - 16)),
            radius=S(14), fill=color,
        )
        board.text(name, x0 + 103, y + height / 2, size=29, bold=True, color=COLORS["white"], anchor="mm")
        bx = x0 + 226
        gap = 18
        total = x1 - 16 - bx
        width = (total - gap * (len(blocks) - 1)) / len(blocks)
        for index, (title, body) in enumerate(blocks):
            left = bx + index * (width + gap)
            board.draw.rounded_rectangle(
                (S(left), S(y + 20), S(left + width), S(y + height - 20)),
                radius=S(14), fill=COLORS["white"], outline="#D7E0EF", width=S(2),
            )
            board.text(title, left + 22, y + 38, size=26, bold=True, color=COLORS["ink"])
            board.text(body, left + 22, y + 84, size=20, color=COLORS["muted"])

    layer(155, 160, "表现层", COLORS["blue"], COLORS["blue_soft"], [
        ("Vue 3 单页应用", "管理员端 / 教师端 / 学生端"),
        ("路由与请求封装", "Vue Router 守卫 · Axios 拦截器"),
        ("数据可视化", "ECharts 折线图 / 柱状图 / 饼图"),
    ])

    layer(380, 160, "接口层", "#0E7490", "#ECFBFF", [
        ("认证鉴权", "Token 过滤链 · 角色权限控制"),
        ("REST API", "Spring MVC Controller"),
        ("统一规范", "Bean Validation · 全局异常处理"),
    ])

    layer(605, 170, "业务层", COLORS["teal"], COLORS["teal_soft"], [
        ("基础数据", "专业 · 班级 · 学生 · 教师 · 课程"),
        ("教学运行", "OfferingService · GradeService"),
        ("分析服务", "Dashboard · Analytics · Transcript"),
    ])

    layer(840, 150, "持久层", COLORS["violet"], COLORS["violet_soft"], [
        ("Spring Data JPA", "Repository 接口 · 实体映射"),
        ("动态查询", "Specification 组合筛选"),
        ("事务边界", "Service 层事务与业务校验"),
    ])

    layer(1055, 145, "数据层", "#154E9C", "#EEF5FF", [
        ("MySQL 8.4", "Docker 生产/部署环境"),
        ("H2 内存数据库", "开发与自动化验证"),
        ("初始化脚本", "00 建库 · 01 建表 · 02 测试数据"),
    ])

    # vertical deployment badge
    board.draw.rounded_rectangle(
        (S(130), S(1228), S(1870), S(1285)),
        radius=S(12), fill="#162033",
    )
    board.text(
        "部署链路：浏览器 → Nginx（静态资源 + /api 反向代理）→ Spring Boot → MySQL；开发链路：浏览器 → Vite 代理 → Spring Boot → H2",
        1000, 1256, size=21, color="#E8F0FF", anchor="mm",
    )
    board.save("architecture.png")


if __name__ == "__main__":
    make_er_diagram()
    make_architecture_diagram()
    print("Generated report assets in", OUT)
