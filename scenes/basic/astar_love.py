# _*_ coding: utf-8 _*_
# @Time     : 2026/12/7 14:34
# @Author   : GuanXK
# @File     : astar_love.py

"""
info:

"""

# system

# third_party

# custom

# -*- coding: utf-8 -*-
"""
A* 最短路径 · 感情/人生通俗版（算法里的人生 系列 01）
=====================================================

这一版不再一上来讲公式，而是用"找一个对的人 / 选一条不后悔的路"做比喻，
让普通观众先被生活困境拉住，再顺带看懂 A* 的 f = g + h。

比喻映射（画面上节点保持 S/A/C/B/D/G 的技术标注，但信息框讲人话）：
    S = 此刻的你（起点）
    G = 你想去的那种生活 / 对的人（终点）
    g = 你已经实实在在走过、付出的代价（沉没成本 / 现实代价）
    h = 你心里对终点的向往程度（理想、方向感）
    f = g + h = 综合分：既看已经付出多少，也看还离目标多远
    开放表 = 现在还在考虑的选项
    关闭表 = 已经想清楚、不再回头的选择

核心道理（结尾金句）：
    只盯着已经付出的（g），容易在错的路上越陷越深；
    只盯着心里的理想（h），容易空想翻车。
    成熟的选择 = 不辜负走过的路（g），也不忘记想去的方向（h）。

画面分工（9:16 竖屏，逻辑坐标系 9 宽 x 16 高）：
  - 开头 3 秒：一句扎心钩子，不提算法
  - 中部：节点图，节点名仍用 S/A/C/B/D/G，下方 badge 显示 f/g/h
  - 底部双栏：开放表（黄）/ 关闭表（蓝），实时刷新
  - 底部信息框：每一步都用大白话讲"这一步在感情里意味着什么"
  - 结尾：高亮最短路径，公式 f=g+h 才出现，翻译成人生金句

渲染命令（在 aigc/ 目录下执行）：
    低清快速预览： manim -ql --disable_caching scenes/basic/astar_love.py AStarLove
    高清出片：     manim -qh scenes/basic/astar_love.py AStarLove
"""

import os
import sys

# 三级回退定位项目根目录，保证在 PyCharm / 终端、双机环境都能 import common
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from manim import *
from common.vertical import *
from common.palette import *
from common.helpers import *


class AStarLove(Scene):
    def construct(self):
        # ==========================================================
        # 0. 钩子开场（0-3 秒）：先抛人生困境，不提算法
        # ==========================================================
        # 主钩子：一句扎心提问，大字居中，先把人留住
        hook = Text("为什么有的人找对象，可以一路避开错的人？",
                    font_size=SIZE_SUBTITLE, color=TEXT_MAIN, weight=BOLD)
        hook.move_to(UP * 3.2)
        sub_hook = Text("并非运气好，而是他心里有一个综合分",
                        font_size=SIZE_BODY, color=TEXT_DIM)
        sub_hook.move_to(UP * 2.1)
        self.play(FadeIn(hook, shift=DOWN * 0.4), run_time=0.7)
        self.play(FadeIn(sub_hook, shift=DOWN * 0.3), run_time=0.6)
        self.wait(1.6)
        # 钩子退场，腾出画面给正题
        self.play(FadeOut(hook), FadeOut(sub_hook), run_time=0.5)

        # ==========================================================
        # 1. 正题标题 + 比喻说明
        # ==========================================================
        title = make_title("找对人，其实是一道 A* 选择题", font_size=44)
        subtitle = make_subtitle("g 是你已经付出的，h 是你心里向往的")
        self.play(FadeIn(title, shift=DOWN * 0.4), run_time=0.6)
        self.play(FadeIn(subtitle, shift=DOWN * 0.3), run_time=0.5)

        # 信息框：先把三个符号用人话解释清楚，再开始走
        info = make_info_box("S 是此刻的你，G 是你想要的生活；每一步都同时算两笔账",
                             width=8.4, position=DOWN * 5.6)
        self.play(FadeIn(info), run_time=0.5)
        self.wait(2.5)

        # ==========================================================
        # 2. 建图：6 个节点的小图（坐标与技术版一致，已验证不压边）
        #    S 左下 = 此刻的你；G 右上 = 想要的生活
        # ==========================================================
        pos = {
            "S": np.array([-3.0, 1.4, 0]),
            "A": np.array([-1.1, 2.6, 0]),
            "C": np.array([-1.3, -0.4, 0]),
            "B": np.array([1.0, 2.4, 0]),
            "D": np.array([1.2, -0.2, 0]),
            "G": np.array([2.9, 1.5, 0]),
        }
        # 边权 = 走这条路要付出的现实代价（时间、精力、妥协）
        edges = [
            ("S", "A", 4),
            ("S", "C", 2),
            ("A", "B", 5),
            ("C", "D", 3),
            ("B", "G", 4),
            ("D", "G", 4),
            ("A", "D", 6),
            ("C", "B", 8),
        ]
        # h = 心里离理想还有多远的感觉（越小越接近想要的生活）
        h = {"S": 7, "A": 5, "C": 6, "B": 3, "D": 4, "G": 0}

        # 建节点：S、G 用强调色，其余主色
        nodes = {}
        for name, p in pos.items():
            color = ACCENT if name in ("S", "G") else PRIMARY
            n = make_graph_node(name, p, radius=0.5, fill_color=color)
            nodes[name] = n
            self.add(n)

        # 建边
        edge_objs = {}
        for u, v, w in edges:
            e = make_edge(nodes[u], nodes[v], weight=w)
            edge_objs[(u, v)] = e
            edge_objs[(v, u)] = e
            self.add(e)

        # 开放表 / 关闭表 底部双栏（左：还在考虑；右：已经想清楚）
        open_box = RoundedRectangle(width=3.7, height=2.5, corner_radius=0.2,
                                    stroke_color=HIGHLIGHT, stroke_width=1.5,
                                    fill_color=PANEL, fill_opacity=0.85)
        open_box.move_to(LEFT * 2.05 + DOWN * 2.9)
        open_title = Text("还在考虑", font_size=SIZE_TINY, color=HIGHLIGHT)
        open_title.move_to(open_box.get_top() + UP * 0.45)
        close_box = RoundedRectangle(width=3.7, height=2.5, corner_radius=0.2,
                                     stroke_color=VISITED, stroke_width=1.5,
                                     fill_color=PANEL, fill_opacity=0.85)
        close_box.move_to(RIGHT * 2.05 + DOWN * 2.9)
        close_title = Text("已经想清楚", font_size=SIZE_TINY, color=VISITED)
        close_title.move_to(close_box.get_top() + UP * 0.45)
        self.play(FadeIn(open_box), FadeIn(open_title),
                  FadeIn(close_box), FadeIn(close_title), run_time=0.5)

        # 每个节点下方只挂一个短 badge：综合分 f（g、h 的含义在信息框讲，
        # 不在图上堆三行字，避免和边权、节点互相压字）
        badges = {}

        # ==========================================================
        # 3. A* 逐步模拟（手写确定步骤；信息框讲人话）
        # ==========================================================
        g = {"S": 0}
        parent = {}

        def show_badge(name, fv, color=HIGHLIGHT):
            """节点下方短 badge：只显示综合分 f。"""
            text = f"综合{fv}"
            if name in badges:
                badges[name] = replace_badge(self, badges[name], text, color=color)
            else:
                b = make_node_badge(nodes[name], text, color=color, offset=DOWN * 0.62)
                badges[name] = b
                self.add(b)

        show_badge("S", g["S"] + h["S"], color=HIGHLIGHT)

        open_list = ["S"]
        closed_list = []

        def fmt(node):
            """列表里显示：节点名 + 当前综合分 f。"""
            fv = g[node] + h[node]
            return f"{node} 综合{fv}"

        # 列表项作为独立顶层 mobject，扁平记录，刷新逐个 remove（0.19 可靠）
        self._list_items = []

        def render_lists(open_items, closed_items):
            """刷新底部两栏列表文字：先全部移除旧项再重画，杜绝叠字。"""
            for it in self._list_items:
                self.remove(it)
            self._list_items = []
            # 标题在框外上方，列表在框内从中心向下排，第一项落在框内中部
            for i, it in enumerate(open_items):
                t = Text(fmt(it), font_size=SIZE_TINY, color=HIGHLIGHT)
                t.move_to(open_box.get_center() + UP * 0.1 - DOWN * 0.45 * i)
                self.add(t)
                self._list_items.append(t)
            for i, it in enumerate(closed_items):
                t = Text(fmt(it), font_size=SIZE_TINY, color=VISITED)
                t.move_to(close_box.get_center() + UP * 0.1 - DOWN * 0.45 * i)
                self.add(t)
                self._list_items.append(t)

        render_lists(open_list, closed_list)

        def relax(u, v, w):
            """从 u 走到 v，若这条路更省现实代价就更新，并刷新综合分 badge。"""
            tentative = g[u] + w
            if v not in g or tentative < g[v]:
                g[v] = tentative
                parent[v] = u
                fv = tentative + h[v]
                show_badge(v, fv, color=HIGHLIGHT)
                return True
            return False

        # ---- 步骤 1：从此刻的你 S 出发，看两个眼前选项 ----
        update_info_box(self, info, "先从此刻的你出发：眼前两条路，A 要付出4，C 只要2")
        set_node_color(nodes["S"], VISITED, text_color=TEXT_MAIN, opacity=0.3)
        closed_list.append("S"); open_list.remove("S")
        render_lists(open_list, closed_list)
        self.wait(0.8)

        for v, w, talk in [("A", 4, "A 看起来光鲜，但要你先付出4"),
                           ("C", 2, "C 起步平淡，只要付出2，而且更接近心里的方向")]:
            e = edge_objs[("S", v)]
            self.play(e[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                      run_time=0.3)
            updated = relax("S", v, w)
            if updated:
                open_list.append(v)
                update_info_box(self, info, talk + f"（综合{g[v]+h[v]}），先放进‘还在考虑’")
            render_lists(open_list, closed_list)
            self.wait(0.8)

        # ---- 步骤 2：综合分 C=8 最低，先认真看 C ----
        update_info_box(self, info, "综合分 C=8 最低：不是最光鲜，却是现实+方向最划算的")
        set_node_color(nodes["C"], VISITED, text_color=TEXT_MAIN, opacity=0.3)
        closed_list.append("C"); open_list.remove("C")
        render_lists(open_list, closed_list)
        self.wait(0.8)

        for v, w, talk in [("D", 3, "C 走到 D 只要再付3，越走越顺"),
                           ("B", 8, "C 硬拐去 B 要付8，太远，不划算")]:
            e = edge_objs[("C", v)]
            self.play(e[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                      run_time=0.3)
            updated = relax("C", v, w)
            if updated:
                if v not in open_list and v not in closed_list:
                    open_list.append(v)
                update_info_box(self, info, talk + f"（综合{g[v]+h[v]}）")
            render_lists(open_list, closed_list)
            self.wait(0.8)

        # ---- 步骤 3：A、D 并列综合9，选谁都行，这里先看 A ----
        update_info_box(self, info, "A 和 D 并列综合9，先看一眼 A——它要的代价更高")
        set_node_color(nodes["A"], VISITED, text_color=TEXT_MAIN, opacity=0.3)
        closed_list.append("A"); open_list.remove("A")
        render_lists(open_list, closed_list)
        self.wait(0.8)

        for v, w, talk in [("B", 5, "A 到 B 还要再付5，绕"),
                           ("D", 6, "A 去 D 要付6，不如走 C 那条已经更省")]:
            e = edge_objs[("A", v)]
            self.play(e[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                      run_time=0.3)
            updated = relax("A", v, w)
            if updated:
                if v not in open_list and v not in closed_list:
                    open_list.append(v)
                update_info_box(self, info, talk + f"（综合{g[v]+h[v]}）")
            render_lists(open_list, closed_list)
            self.wait(0.8)

        # ---- 步骤 4：取 D，通往终点 G ----
        update_info_box(self, info, "轮到 D：走 C 过来的路最省，再往前就是想要的生活")
        set_node_color(nodes["D"], VISITED, text_color=TEXT_MAIN, opacity=0.3)
        closed_list.append("D"); open_list.remove("D")
        render_lists(open_list, closed_list)
        self.wait(0.8)

        e = edge_objs[("D", "G")]
        self.play(e[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4), run_time=0.3)
        relax("D", "G", 4)
        open_list.append("G")
        render_lists(open_list, closed_list)
        update_info_box(self, info, "D 到 G 再付4，综合9，终点出现了")
        self.wait(0.8)

        # ---- 步骤 5：到达 G ----
        update_info_box(self, info, "取出 G，到了！回头看看这一路是怎么走过来的")
        set_node_color(nodes["G"], ACCENT, text_color=ACCENT, opacity=0.4)
        closed_list.append("G"); open_list.remove("G")
        render_lists(open_list, closed_list)
        self.wait(1.0)

        # ==========================================================
        # 4. 回溯最短路径 S -> C -> D -> G
        # ==========================================================
        path_edges = [("G", "D"), ("D", "C"), ("C", "S")]
        for u, v in path_edges:
            e = edge_objs[(u, v)]
            self.play(e[0].animate.set_stroke_color(ACCENT).set_stroke_width(6),
                      run_time=0.5)
        for name in ["S", "C", "D", "G"]:
            set_node_color(nodes[name], ACCENT, text_color=ACCENT, opacity=0.4)

        update_info_box(self, info, "最优路线：S→C→D→G，总共只付出9，没走冤枉路")
        self.wait(1.4)

        # 收尾前把双栏表和列表淡出，给公式 / 金句腾出下方空间，避免叠字
        for it in self._list_items:
            self.remove(it)
        self._list_items = []
        # 信息框连同其文字一起淡出，金句单独占据底部，避免两行字叠在一起
        self.play(FadeOut(open_box), FadeOut(open_title),
                  FadeOut(close_box), FadeOut(close_title),
                  FadeOut(info), run_time=0.5)

        # ==========================================================
        # 5. 金句落点：公式 f=g+h 这时才出现，翻译成人生
        # ==========================================================
        formula = VGroup(
            Text("综合分 = ", font_size=SIZE_BODY, color=TEXT_MAIN),
            MathTex("g", font_size=36, color=PRIMARY),
            Text(" 已付出 + ", font_size=SIZE_BODY, color=TEXT_MAIN),
            MathTex("h", font_size=36, color=SECONDARY),
            Text(" 心里方向", font_size=SIZE_BODY, color=TEXT_MAIN),
        ).arrange(RIGHT, buff=0.18)
        formula.move_to(DOWN * 3.0)
        self.play(FadeIn(formula, shift=UP * 0.3), run_time=0.6)

        note1 = Text("只看已经付出的，会在错的路上越陷越深（沉没成本）",
                     font_size=SIZE_TINY, color=WARN)
        note1.move_to(DOWN * 3.9)
        note2 = Text("只看心里想要的，容易空想翻车",
                     font_size=SIZE_TINY, color=TEXT_DIM)
        note2.move_to(DOWN * 4.5)
        self.play(FadeIn(note1, shift=UP * 0.2), run_time=0.5)
        self.play(FadeIn(note2, shift=UP * 0.2), run_time=0.5)

        # 最后一句可截图转发的金句：配一个半透明面板衬托，独占底部
        punch_panel = RoundedRectangle(width=8.4, height=1.5, corner_radius=0.25,
                                       stroke_color=ACCENT, stroke_width=1.5,
                                       fill_color=PANEL, fill_opacity=0.9)
        punch_panel.move_to(DOWN * 5.6)
        punch = Text("好的选择：不辜负走过的路，也不忘记想去的方向",
                     font_size=SIZE_BODY - 4, color=ACCENT, weight=BOLD)
        punch.move_to(punch_panel.get_center())
        self.play(FadeIn(punch_panel), FadeIn(punch, shift=UP * 0.3), run_time=0.7)
        self.wait(2.4)


if __name__ == "__main__":
    print("\n---------------- start ----------------\n")

    print("\n----------------- end -----------------\n")
