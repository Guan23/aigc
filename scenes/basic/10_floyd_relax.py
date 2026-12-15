# _*_ encoding: utf-8 _*_
# 文件: 10_floyd_relax.py
# 时间: 2026/12/14_19:43
# 作者: GuanXK

"""
最短路径系列 · 第二季 · Floyd 第 2 条：三重循环，靠中转点填 ∞
=====================================================================

本条（Floyd 第 2 条）只讲一件事，30~50 秒：
    钩子：∞ 怎么变成数字？答案是「借道」——两点不直连，就找个中转点绕一下。
    核心动作：固定一个中转点 k，看所有点对 (i, j) 能不能走 i→k→j 更近。
              dist[i][j] = min(原距离, dist[i][k] + dist[k][j])
    画面：用 A→G 举例。表里 A 行 G 列原本是 ∞；
          借道 B：A→B = 4，B→G = 6，合计 10，比 ∞ 小，于是填 10。
          再展示三重循环：k 依次当中转点（A、C、B……），每个 k 都把整张表扫一遍，
          ∞ 被一个个填掉。
    结尾：和 Dijkstra 对比——它不靠"一个起点"，而是让每个点都当过一次中转站。

布局（竖屏 9:16）：小图在上、矩阵居中偏下；高亮当前中转点与正在松弛的格子。

渲染命令（在 aigc/ 目录下执行）：
    低清快速预览： manim -ql --disable_caching scenes/basic/10_floyd_relax.py FloydRelax
    高清出片：     manim -qh scenes/basic/10_floyd_relax.py FloydRelax
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from manim import *
from common.vertical import *
from common.palette import *
from common.helpers import *
from common.graph_data import NODE_POS, EDGES

NODES = ["S", "A", "C", "B", "D", "E", "F", "G"]
N = len(NODES)
INF = "∞"

# 初始邻接矩阵（和 09 一致）
INIT = {
    ("S", "S"): 0, ("S", "A"): 2, ("S", "C"): 5,
    ("A", "A"): 0, ("A", "B"): 4, ("A", "D"): 7,
    ("C", "C"): 0, ("C", "D"): 3,
    ("B", "B"): 0, ("B", "G"): 6, ("B", "E"): 2,
    ("D", "D"): 0, ("D", "E"): 4, ("D", "F"): 6,
    ("E", "E"): 0, ("E", "F"): 3,
    ("F", "F"): 0, ("F", "G"): 4,
    ("G", "G"): 0,
}


def _get(i, j):
    a, b = NODES[i], NODES[j]
    if (a, b) in INIT:
        return INIT[(a, b)]
    if (b, a) in INIT:
        return INIT[(b, a)]
    return INF


class FloydRelax(Scene):
    def construct(self):
        # ---------------- 0. 标题 / 钩子 ----------------
        title = make_title("Floyd：靠中转点填 ∞", font_size=40, position=UP * 6.6)
        subtitle = make_subtitle("两点不直连，就借一个中转站绕一下",
                                 position=UP * 5.6)
        self.play(FadeIn(title, shift=DOWN * 0.3), run_time=0.6)
        self.play(FadeIn(subtitle, shift=DOWN * 0.3), run_time=0.5)
        self.wait(1.4)

        info = make_info_box("∞ 不是真的无限，只是暂时没找到路",
                             width=8.6, position=DOWN * 5.8)
        self.play(FadeIn(info), run_time=0.5)
        self.wait(2.0)
        update_info_box(self, info, "找个中转点 k：i → k → j，会不会更近？", max_width=8.2)
        self.wait(2.2)

        # ---------------- 1. 上方小图 ----------------
        MAP_SHIFT = UP * 2.9
        SCALE = 0.42
        nodes = {}
        for name, p in NODE_POS.items():
            n = make_graph_node(name, p * SCALE + MAP_SHIFT,
                                radius=0.34, fill_color=PRIMARY)
            nodes[name] = n
            self.add(n)
        edge_objs = {}
        for u, v, w in EDGES:
            e = make_edge(nodes[u], nodes[v], weight=w, weight_fs=16)
            edge_objs[(u, v)] = e
            edge_objs[(v, u)] = e
            self.add(e)
        self.wait(0.8)

        # ---------------- 2. 矩阵 ----------------
        cell_w, cell_h = 0.62, 0.55
        grid_origin_x = -((N - 1) * cell_w) / 2.0
        grid_origin_y = 0.6
        col_header = VGroup()
        for j, nm in enumerate(NODES):
            h = Text(nm, font_size=SIZE_TINY, color=TEXT_DIM)
            h.move_to(RIGHT * (grid_origin_x + j * cell_w) + UP * (grid_origin_y + 0.55))
            col_header.add(h)
        row_header = VGroup()
        for i, nm in enumerate(NODES):
            h = Text(nm, font_size=SIZE_TINY, color=TEXT_DIM)
            h.move_to(RIGHT * (grid_origin_x - 0.55) + UP * (grid_origin_y - i * cell_h))
            row_header.add(h)
        self.play(FadeIn(col_header), FadeIn(row_header), run_time=0.6)

        cells = {}
        for i in range(N):
            for j in range(N):
                val = _get(i, j)
                c = make_cell(val, width=cell_w, height=cell_h,
                              fill_color=PRIMARY, font_size=SIZE_TINY)
                c.move_to(RIGHT * (grid_origin_x + j * cell_w)
                          + UP * (grid_origin_y - i * cell_h))
                cells[(i, j)] = c
                self.add(c)
        self.wait(0.8)

        # ---------------- 3. 例子：A→G 借道 B（单中转 k=B） ----------------
        # A、G 不直连，表里是 ∞；借道 B：A→B=4，B→G=6，合计 10
        ai, gi = NODES.index("A"), NODES.index("G")
        bi = NODES.index("B")

        # 高亮中转点 B（图上）
        set_node_color(nodes["B"], HIGHLIGHT, text_color=TEXT_MAIN, opacity=0.4)
        self.play(nodes["B"][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(5),
                  run_time=0.6)
        update_info_box(self, info, "中转点 = B：看看 A → B → G", max_width=8.2)
        self.wait(2.0)

        # 高亮 A-B、B-G 两条边
        self.play(
            edge_objs[("A", "B")][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
            edge_objs[("B", "G")][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
            run_time=0.7,
        )
        # 矩阵里高亮 A行B列(4)、B行G列(6)
        set_cell_color(cells[(ai, bi)], HIGHLIGHT, text_color=HIGHLIGHT, opacity=0.3)
        set_cell_color(cells[(bi, gi)], HIGHLIGHT, text_color=HIGHLIGHT, opacity=0.3)
        self.play(
            cells[(ai, bi)][0].animate.set_stroke_color(HIGHLIGHT),
            cells[(bi, gi)][0].animate.set_stroke_color(HIGHLIGHT),
            run_time=0.6,
        )
        update_info_box(self, info, "A→B = 4，B→G = 6，合计 10", max_width=8.2)
        self.wait(2.2)

        # 原来 A行G列 是 ∞，填成 10（命中绿色）
        target = cells[(ai, gi)]
        self.play(target[0].animate.set_stroke_color(WARN), run_time=0.4)
        update_info_box(self, info, "原来 A→G 是 ∞，现在变成 10！", max_width=8.2)
        self.wait(1.8)
        set_cell_text(target, "10", text_color=ACCENT)
        set_cell_color(target, ACCENT, text_color=ACCENT, opacity=0.3)
        self.play(FadeIn(target[1], scale=1.2), run_time=0.6)
        self.wait(1.8)

        # 恢复 B 高亮、边
        set_node_color(nodes["B"], PRIMARY, opacity=0.25)
        self.play(
            nodes["B"][0].animate.set_stroke_color(PRIMARY).set_stroke_width(2),
            edge_objs[("A", "B")][0].animate.set_stroke_color("#2A3550").set_stroke_width(2),
            edge_objs[("B", "G")][0].animate.set_stroke_color("#2A3550").set_stroke_width(2),
            run_time=0.5,
        )

        # ---------------- 4. 三重循环：每个点都当中转 ----------------
        update_info_box(self, info, "固定一个 k，整张表扫一遍；再换下一个 k", max_width=8.2)
        self.wait(2.2)

        # 依次把 k = A、C、B、D、E、F、G 高亮一遍（只演示机制，不逐个算）
        for k in ["A", "C", "B", "D", "E", "F"]:
            set_node_color(nodes[k], SECONDARY, text_color=TEXT_MAIN, opacity=0.35)
            self.play(nodes[k][0].animate.set_stroke_color(SECONDARY).set_stroke_width(4),
                      run_time=0.35)
            self.play(nodes[k][0].animate.set_stroke_color(PRIMARY).set_stroke_width(2),
                      run_time=0.3)
        update_info_box(self, info, "每个点都当过一次中转站，∞ 被逐个填掉", max_width=8.2)
        self.wait(2.4)

        # ---------------- 5. 结尾面板 ----------------
        self.play(FadeOut(info), run_time=0.5)
        panel = RoundedRectangle(width=8.2, height=1.7, corner_radius=0.25,
                                 stroke_color=PRIMARY, stroke_width=1.5,
                                 fill_color=PANEL, fill_opacity=0.9)
        panel.move_to(DOWN * 5.6)
        line1 = Text("不靠一个起点，让每个点都当中转",
                     font_size=SIZE_BODY, color=TEXT_MAIN, weight=BOLD)
        line1.move_to(panel.get_center() + UP * 0.28)
        line2 = Text("下一条：这么全算一遍，代价是什么？导航为什么不用它",
                     font_size=SIZE_TINY, color=TEXT_DIM)
        line2.move_to(panel.get_center() + DOWN * 0.45)
        self.play(FadeIn(panel), FadeIn(line1, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(line2, shift=UP * 0.2), run_time=0.5)
        self.wait(3.0)


if __name__ == "__main__":
    print("\n-------------- start --------------\n")

    print("\n--------------- end ---------------\n")
