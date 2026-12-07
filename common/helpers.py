# _*_ encoding: utf-8 _*_
# 文件: helpers.py
# 时间: 2026/12/4_22:31
# 作者: GuanXK

"""
helpers.py —— 算法可视化通用动画工具函数
=========================================

作用：
    把每条视频都会重复写的"数组格子、高亮、指针、文字浮现、
    状态切换"等操作封装成函数，新视频只换数据和步骤，不用重复造轮子。

设计原则：
    1. 所有函数都接收 scene（当前场景）作为第一个参数，
       内部统一用 scene.play(...) 播放动画，调用方不用再写 play；
    2. 颜色统一从 palette.py 取，不在这里随手写色值；
    3. 函数返回创建好的 Mobject 或元素组，方便调用方继续引用、移动；
    4. 动画时长默认 0.4~0.6 秒，可通过 run_time 覆盖。

依赖：
    from manim import *
    from common.palette import *
"""
# -*- coding: utf-8 -*-
"""
helpers.py —— 算法可视化通用动画工具函数
=========================================

作用：
    把每条视频都会重复写的"数组格子、高亮、指针、文字浮现、
    状态切换"等操作封装成函数，新视频只换数据和步骤，不用重复造轮子。

设计原则：
    1. 所有函数都接收 scene（当前场景）作为第一个参数，
       内部统一用 scene.play(...) 播放动画，调用方不用再写 play；
    2. 颜色统一从 palette.py 取，不在这里随手写色值；
    3. 函数返回创建好的 Mobject 或元素组，方便调用方继续引用、移动；
    4. 动画时长默认 0.4~0.6 秒，可通过 run_time 覆盖。

依赖：
    from manim import *
    from common.palette import *
"""

from manim import *
from common.palette import (
    PRIMARY, HIGHLIGHT, HIGHLIGHT_FILL,
    ACCENT, ACCENT_FILL, WARN, WARN_FILL,
    TEXT_MAIN, TEXT_DIM, POINTER, PANEL,
    SIZE_BODY, SIZE_CODE, SIZE_SUBTITLE, SIZE_TINY, SIZE_TITLE,
)


# ======================================================================
# 一、数组 / 格子类元素
# ======================================================================

def make_cell(value, width=1.0, height=1.0,
              fill_color=PRIMARY, font_size=SIZE_CODE,
              text_color=TEXT_MAIN):
    """
    创建单个数组格子（一个带数字的矩形）。

    参数：
        value      : 格子里显示的数字/文字
        width      : 格子宽度（逻辑单位）
        height     : 格子高度
        fill_color : 格子边框主色
        font_size  : 内部数字字号
        text_color : 数字颜色

    返回：
        VGroup(矩形, 数字)。调用方用 cell[0] 拿矩形、cell[1] 拿数字，
        方便单独改色或做动画。
    """
    rect = Rectangle(
        width=width, height=height,
        stroke_color=fill_color, stroke_width=2,
        fill_color=fill_color, fill_opacity=0.25,
    )
    label = Text(str(value), font_size=font_size, color=text_color)
    cell = VGroup(rect, label)
    return cell


def make_array(values, cell_width=1.0, gap=0.15, font_size=SIZE_CODE):
    """
    一排水平排列的数组格子，常用于排序、二分查找、滑动窗口等。

    参数：
        values    : 数字列表，如 [1, 3, 5, 7, 9]
        cell_width: 每个格子宽度
        gap       : 格子间距
        font_size : 数字字号

    返回：
        VGroup 一整排格子；每个子元素是 make_cell 返回的 (rect, label)。
        调用方可以用 cells[i][0] 拿到第 i 个格子的矩形来改色。
    """
    cells = VGroup()
    for v in values:
        cell = make_cell(v, width=cell_width, font_size=font_size)
        cells.add(cell)
    # 水平等距排列，整体居中
    cells.arrange(RIGHT, buff=gap)
    return cells


def set_cell_color(cell, fill_color, text_color=TEXT_MAIN, opacity=0.25):
    """
    改变某个格子的颜色（用于高亮 / 标红 / 标绿）。

    参数：
        cell       : make_cell 返回的 VGroup(rect, label)
        fill_color : 新的边框+填充色
        text_color : 新的数字颜色
        opacity    : 填充透明度
    """
    rect, label = cell[0], cell[1]
    rect.set_stroke_color(fill_color)
    rect.set_fill(fill_color, opacity=opacity)
    label.set_color(text_color)


def set_cell_text(cell, new_text, font_size=None, text_color=TEXT_MAIN):
    """
    稳妥地替换格子里的数字文本。

    说明：
        Manim 的 Text.set_text 在部分版本里替换后不会触发重绘，
        数字可能不显示。这里直接把旧 label 子对象移除、新建一个
        同位置的 Text 替换进去，渲染一定刷新。

    参数：
        cell      : make_cell 返回的 VGroup(rect, label)
        new_text  : 新的数字/文字
        font_size : 字号（默认沿用旧 label 字号）
        text_color: 新文字颜色
    """
    old = cell[1]
    fs = font_size or getattr(old, "font_size", SIZE_CODE)
    new_label = Text(str(new_text), font_size=fs, color=text_color)
    new_label.move_to(old.get_center())
    cell.remove(old)
    cell.add(new_label)


def animate_highlight(scene, cell, run_time=0.4,
                      color=HIGHLIGHT, fill=HIGHLIGHT_FILL):
    """
    把某个格子临时高亮（正在比较 / 正在访问）。

    用法：
        animate_highlight(self, cells[mid])
    """
    rect, label = cell[0], cell[1]
    scene.play(
        rect.animate.set_stroke_color(color).set_fill(fill, opacity=0.4),
        label.animate.set_color(color),
        run_time=run_time,
    )


def swap_adjacent(scene, cells, i, j, run_time=0.45):
    """
    交换数组中相邻（或任意两个）格子的位置，并同步更新 cells 列表引用。

    说明：
        只移动 label 会导致数字与格子错位；正确做法是把整个格子
        （矩形+数字）作为整体移动到对方中心，再交换列表里的引用，
        保证 cells[i] 始终指向 i 位置上的格子。

    参数：
        cells : make_array 返回的格子 VGroup（会被原地改顺序）
        i, j  : 要交换的两个索引
    """
    ci, cj = cells[i], cells[j]
    scene.play(
        ci.animate.move_to(cj.get_center()),
        cj.animate.move_to(ci.get_center()),
        run_time=run_time,
    )
    cells[i], cells[j] = cells[j], cells[i]


def flash_cell(scene, cell, color=ACCENT, run_time=0.6):
    """
    目标命中时的绿色闪烁强调（找到答案时用），带一次放大回弹。
    """
    rect, label = cell[0], cell[1]
    scene.play(
        rect.animate.set_stroke_color(color).set_fill(ACCENT_FILL, opacity=0.5),
        label.animate.set_color(color),
        run_time=run_time,
    )
    # 轻微放大再回弹，形成"命中"的节奏感
    scene.play(cell.animate.scale(1.15), run_time=0.15)
    scene.play(cell.animate.scale(1 / 1.15), run_time=0.15)


def dim_cell(scene, cell, run_time=0.4):
    """
    把格子置红变暗，表示"被排除、不再考虑"（二分砍掉半边时用）。
    """
    rect, label = cell[0], cell[1]
    scene.play(
        rect.animate.set_stroke_color(WARN).set_fill(WARN_FILL, opacity=0.35),
        label.animate.set_color(WARN),
        run_time=run_time,
    )


# ======================================================================
# 二、指针 / 游标标签（left、right、mid 等）
# ======================================================================

def make_pointer(label_text, color=POINTER, font_size=SIZE_TINY):
    """
    创建一个向下的箭头 + 文字标签，用来指向某个数组格子。

    返回：
        VGroup(箭头, 文字)，默认竖直排列；调用方用 move_pointer() 定位。
    """
    arrow = Arrow(
        start=UP * 0.4, end=DOWN * 0.4,
        color=color, stroke_width=3,
        max_tip_length_to_length_ratio=0.4,
    )
    text = Text(label_text, font_size=font_size, color=color)
    group = VGroup(arrow, text).arrange(DOWN, buff=0.08)
    return group


def move_pointer(scene, pointer, target_cell, direction=UP, run_time=0.5):
    """
    把指针移动到目标格子的正上方（或正下方）。

    参数：
        pointer    : make_pointer 返回的组
        target_cell: 目标格子
        direction  : UP=在格子上方，DOWN=在格子下方
    """
    # 注意：UP / DOWN 是 numpy 数组常量，不能用 == 比较，要用身份判断
    if direction is UP:
        target = target_cell.get_top() + UP * 0.6
    else:
        target = target_cell.get_bottom() + DOWN * 0.6
    scene.play(pointer.animate.move_to(target), run_time=run_time)


# ======================================================================
# 三、文字 / 标题 / 信息框
# ======================================================================

def make_title(text, font_size=SIZE_TITLE,
               color=TEXT_MAIN, position=UP * 6.5):
    """
    顶部大标题，竖屏默认放在上方安全区内。
    """
    t = Text(text, font_size=font_size, color=color, weight=BOLD)
    t.move_to(position)
    return t


def make_subtitle(text, font_size=SIZE_SUBTITLE,
                  color=TEXT_DIM, position=UP * 5.5):
    """
    副标题 / 章节说明，放在大标题下方。
    """
    t = Text(text, font_size=font_size, color=color)
    t.move_to(position)
    return t


def make_info_box(text, width=8.0, font_size=SIZE_BODY,
                  position=DOWN * 5.6, color=TEXT_MAIN):
    """
    底部信息框：显示当前步骤说明、结论。
    半透明面板 + 文字，避免遮挡主体动画。
    """
    box = RoundedRectangle(
        width=width, height=1.4, corner_radius=0.2,
        stroke_color=PRIMARY, stroke_width=1.5,
        fill_color=PANEL, fill_opacity=0.85,
    )
    label = Text(text, font_size=font_size, color=color)
    label.move_to(box.get_center())
    group = VGroup(box, label)
    group.move_to(position)
    return group


def update_info_box(scene, info_box, new_text, run_time=0.4, max_width=7.6):
    """
    平滑替换信息框里的文字（旧文字淡出，新文字淡入）。

    参数：
        max_width : 文字最大宽度（逻辑单位），超出自动折行，防止长句溢出面板。
    """
    box, old_label = info_box[0], info_box[1]
    # 旧标签可能是单行 Text，也可能是上次折行后的 VGroup；统一取字号
    old_fs = getattr(old_label, "font_size", None)
    if old_fs is None:
        old_fs = old_label[0].font_size
    new_label = Text(new_text, font_size=old_fs, color=TEXT_MAIN)
    # 文字超出面板宽度时折行；优先在空格处断行，避免把英文单词从中间拆开
    if new_label.width > max_width:
        # 按空格切词，贪心装行：一行装不下下一个词就换行
        words = new_text.split(" ")
        lines, cur = [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if Text(trial, font_size=old_fs).width <= max_width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        new_label = VGroup(*[
            Text(line, font_size=old_fs, color=TEXT_MAIN) for line in lines
        ]).arrange(DOWN, buff=0.12)
    new_label.move_to(box.get_center())
    # 先把旧标签彻底移出画面并淡出，再淡入新标签，避免两帧叠字
    scene.play(FadeOut(old_label, shift=UP * 0.2), run_time=run_time * 0.6)
    scene.remove(old_label)
    scene.play(FadeIn(new_label, shift=UP * 0.2), run_time=run_time * 0.6)
    # 用新标签替换组内旧标签，保证下次 update 还能拿到
    info_box.remove(old_label)
    info_box.add(new_label)


# ======================================================================
# 四、通用过渡动画
# ======================================================================

# ======================================================================
# 五、图节点 / 边（A*、Dijkstra、DFS/BFS 等图算法复用）
# ======================================================================

def make_graph_node(label_text, position, radius=0.45,
                    fill_color=PRIMARY, text_color=TEXT_MAIN, font_size=SIZE_CODE):
    """
    创建一个圆形图节点：圆 + 内部标签。

    返回：
        VGroup(circle, label)，circle 用于改色，label 是节点名。
        节点旁的 f/g/h 等数值标签需调用方另外用 make_node_badge 叠加。
    """
    circle = Circle(radius=radius, stroke_color=fill_color, stroke_width=2,
                    fill_color=fill_color, fill_opacity=0.25)
    label = Text(str(label_text), font_size=font_size, color=text_color)
    node = VGroup(circle, label)
    node.move_to(position)
    return node


def make_edge(node_a, node_b, weight=None, color="#2A3550", weight_color=TEXT_DIM,
              stroke_width=2, weight_fs=SIZE_TINY):
    """
    连接两个节点的无向边（直线），可选在中点标注边权。

    返回：
        VGroup(line, weight_label)；weight_label 为 Text 或 VMobject() 占位。
    """
    line = Line(node_a.get_center(), node_b.get_center(),
                color=color, stroke_width=stroke_width)
    if weight is None:
        wlabel = VMobject()
    else:
        mid = (node_a.get_center() + node_b.get_center()) / 2
        wlabel = Text(str(weight), font_size=weight_fs, color=weight_color)
        wlabel.move_to(mid + UP * 0.18)
    edge = VGroup(line, wlabel)
    return edge


def set_node_color(node, fill_color, text_color=TEXT_MAIN, opacity=0.25):
    """改变图节点的边框/填充/文字颜色。"""
    circle, label = node[0], node[1]
    circle.set_stroke_color(fill_color)
    circle.set_fill(fill_color, opacity=opacity)
    label.set_color(text_color)


def make_node_badge(node, text, color=HIGHLIGHT, font_size=SIZE_TINY, offset=DOWN * 0.62):
    """
    在节点下方挂一个小数值标签（如 f=10 / g=6 / h=4），返回 Text。
    调用方保留返回值；改数值时先 FadeOut 旧 badge、再 add 新 badge。
    """
    badge = Text(str(text), font_size=font_size, color=color)
    badge.move_to(node.get_center() + offset)
    return badge


def replace_badge(scene, old_badge, new_text, color=HIGHLIGHT,
                 font_size=SIZE_TINY, run_time=0.3):
    """
    平滑替换节点数值标签：旧 badge 淡出、新 badge 在同位置淡入。
    返回新 badge（调用方后续引用它）。
    """
    center = old_badge.get_center()
    new_badge = Text(str(new_text), font_size=font_size, color=color)
    new_badge.move_to(center)
    scene.play(FadeOut(old_badge), FadeIn(new_badge), run_time=run_time)
    return new_badge


def fade_in(scene, mobject, run_time=0.5):
    """淡入一个元素。"""
    scene.play(FadeIn(mobject), run_time=run_time)


def fade_out(scene, mobject, run_time=0.4):
    """淡出一个元素。"""
    scene.play(FadeOut(mobject), run_time=run_time)




if __name__ == "__main__":
    print("\n-------------- start --------------\n")

    print("\n--------------- end ---------------\n")
