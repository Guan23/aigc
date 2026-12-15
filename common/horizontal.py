# _*_ encoding: utf-8 _*_
# 文件: horizontal.py
# 时间: 2026/12/13_16:27
# 作者: GuanXK
# -*- coding: utf-8 -*-
# -*- coding: utf-8 -*-
"""
common/horizontal.py
Manim 16:9 横屏配置、通用组件函数，和 vertical.py 接口对齐
适配 EP01~EP04 最短路径系列横屏中长视频
依赖：palette.py helpers.py
ManimCE 0.19.1
"""
from manim import *
from common.palette import *

# ========== 画布基础配置 16:9 ==========
# Manim 默认 16:9 分辨率：1920 × 1080
# 画布坐标范围：宽 [-8, 8]，高 [-4.5, 4.5]
CANVAS_WIDTH = 8
CANVAS_HEIGHT = 4.5

# 字号常量，和竖屏保持命名一致，数值适配横屏
SIZE_TITLE = 44
SIZE_SUBTITLE = 32
SIZE_BODY = 28
SIZE_SMALL = 24
SIZE_TINY = 20


# ========== 通用组件函数，和 vertical.py 同接口，方便一键切换画幅 ==========
def make_title(text, font_size=SIZE_TITLE, position=UP * 4.0):
    """主标题"""
    t = Text(text, font_size=font_size, color=TEXT_MAIN, weight=BOLD)
    t.move_to(position)
    return t


def make_subtitle(text, font_size=SIZE_SUBTITLE, position=UP * 3.3):
    """副标题"""
    t = Text(text, font_size=font_size, color=TEXT_DIM)
    t.move_to(position)
    return t


def make_info_box(text, width=7.2, height=1.2, position=DOWN * 3.8):
    """信息提示面板，用于旁白提示、算法说明"""
    rect = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=0.2,
        stroke_color=PRIMARY,
        stroke_width=1.2,
        fill_color=PANEL,
        fill_opacity=0.9
    )
    txt = Text(text, font_size=SIZE_BODY, color=TEXT_MAIN)
    txt.scale_to_fit_width(width - 0.4)
    group = VGroup(rect, txt)
    group.move_to(position)
    return group


def update_info_box(scene, info_box, new_text, max_width=7.0):
    """更新信息面板文字，复用面板，只替换文字动画"""
    rect = info_box[0]
    old_txt = info_box[1]
    new_txt = Text(new_text, font_size=SIZE_BODY, color=TEXT_MAIN)
    new_txt.scale_to_fit_width(max_width)
    new_txt.move_to(old_txt.get_center())
    scene.play(ReplacementTransform(old_txt, new_txt), run_time=0.6)
    info_box.remove(old_txt)
    info_box.add(new_txt)


def make_graph_node(label, center, radius=0.35, fill_color=PRIMARY):
    """图节点：圆形 + 内部文字，统一样式"""
    circle = Circle(radius=radius, fill_color=fill_color, fill_opacity=0.85, stroke_color=WHITE, stroke_width=1.2)
    circle.move_to(center)
    text = Text(label, font_size=SIZE_SMALL, color=WHITE, weight=BOLD)
    text.move_to(circle.get_center())
    return VGroup(circle, text)


def make_edge_label(text, center, font_size=SIZE_SMALL, color=TEXT_MAIN):
    """边权重标签，白底小背景，防止被线条盖住"""
    bg = RoundedRectangle(width=0.9, height=0.6, corner_radius=0.15, fill_color=BLACK, fill_opacity=0.55,
                          stroke_width=0)
    txt = Text(text, font_size=font_size, color=color)
    g = VGroup(bg, txt)
    g.move_to(center)
    return g


def make_table_title(text, font_size=SIZE_BODY):
    """表格标题（距离表、邻接矩阵标题）"""
    return Text(text, font_size=font_size, color=TEXT_MAIN, weight=BOLD)


if __name__ == "__main__":
    print("\n-------------- start --------------\n")

    print("\n--------------- end ---------------\n")
