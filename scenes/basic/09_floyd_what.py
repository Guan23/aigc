# _*_ encoding: utf-8 _*_
# 文件: 09_floyd_what.py
# 时间: 2026/12/14_19:38
# 作者: GuanXK

"""
最短路径系列 · 第二季 · Floyd 第 1 条：它到底在算什么
=====================================================================
内容方向（2026-12 新框架）：
    现实场景打底 + 反常识对比做钩子；人生隐喻不硬塞。

第二季规划（深度硬核，Floyd + 工程细节）：
    09 Floyd 第 1 条：一次性算出所有点之间的距离（本条）
    10 Floyd 第 2 条：三重循环怎么跑（k 中转）
    11 Floyd 第 3 条：它的代价——为什么导航不用它
    12 工程延伸：最短路径 ≠ 最快路径（路况权重会变）

本条（Floyd 第 1 条）只讲一件事，30~50 秒：
    钩子：导航每次只算"你现在在哪 → 目的地"一条线；
          可如果想一次性知道全城任意两个路口的距离呢？
    对比：Dijkstra / A* 都是"一个起点出发"，算完 S 到 G 就结束；
          Floyd 不管起点终点，直接把整张图的 N×N 距离表一次填满。
    画面：上方摆同一张 8 节点小图，下方亮出一张 8×8 距离矩阵，
          先填直接相邻的边权，对角线为 0，其余先填无穷大；
          结尾点出"这张表就是 Floyd 的目标"，留钩子：怎么填？下一条。

布局（竖屏 9:16，安全区 x∈[-4,4]，y∈[-6.5,7]）：
    小图放上方（UP*2.9 一带），矩阵放下方居中；
    信息框固定底部 DOWN*5.8；标题顶部 UP*6.6。

渲染命令（在 aigc/ 目录下执行）：
    低清快速预览： manim -ql --disable_caching scenes/basic/09_floyd_what.py FloydWhat
    高清出片：     manim -qh scenes/basic/09_floyd_what.py FloydWhat
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from manim import *
from common.vertical import *
from common.palette import *
from common.helpers import *
from common.graph_data import NODE_POS, EDGES

# 节点顺序（矩阵行列都用这个顺序）
NODES = ["S", "A", "C", "B", "D", "E", "F", "G"]
N = len(NODES)
INF = "∞"


def _adj_matrix():
    """根据 EDGES 生成初始邻接矩阵（无向，对称）。"""
    idx = {n: i for i, n in enumerate(NODES)}
    m = [[INF] * N for _ in range(N)]
    for i in range(N):
        m[i][i] = 0
    for u, v, w in EDGES:
        m[idx[u]][idx[v]] = w
        m[idx[v]][idx[u]] = w
    return m


class FloydWhat(Scene):
    def construct(self):
        # ==========================================================
        # 0. 钩子
        # ==========================================================
        title = make_title("Floyd：一次性算全城", font_size=40, position=UP * 6.6)
        subtitle = make_subtitle("导航只算一条线，它把所有点对都算出来",
                                 position=UP * 5.6)
        self.play(FadeIn(title, shift=DOWN * 0.3), run_time=0.6)
        self.play(FadeIn(subtitle, shift=DOWN * 0.3), run_time=0.5)
        self.wait(1.6)

        info = make_info_box("导航每次只算：你在哪 → 目的地，一条线",
                             width=8.6, position=DOWN * 5.8)
        self.play(FadeIn(info), run_time=0.5)
        self.wait(2.0)
        update_info_box(self, info, "可要是想知道全城任意两个路口的距离呢？", max_width=8.2)
        self.wait(2.2)

        # ==========================================================
        # 1. 上方摆同一张小图（整体缩小、上移，给矩阵腾地方）
        # ==========================================================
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
        self.wait(1.0)

        # ==========================================================
        # 2. 下方居中亮出 8×8 距离矩阵（格子小、整体居中）
        # ==========================================================
        cell_w, cell_h = 0.62, 0.55
        # 矩阵中心放在 DOWN*0.6，列从左到右铺开，整体水平居中
        grid_origin_x = -((N - 1) * cell_w) / 2.0
        grid_origin_y = 0.6  # 第一行（S）的 y

        mat = _adj_matrix()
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
                val = mat[i][j]
                c = make_cell(val, width=cell_w, height=cell_h,
                              fill_color=PRIMARY, font_size=SIZE_TINY)
                c.move_to(RIGHT * (grid_origin_x + j * cell_w)
                          + UP * (grid_origin_y - i * cell_h))
                cells[(i, j)] = c
                self.add(c)
        self.wait(0.8)

        # ==========================================================
        # 3. 高亮对角线（自己到自己 = 0）
        # ==========================================================
        for i in range(N):
            set_cell_color(cells[(i, i)], ACCENT, text_color=ACCENT, opacity=0.3)
        self.play(*[cells[(i, i)][0].animate.set_stroke_color(ACCENT)
                    for i in range(N)], run_time=0.7)
        update_info_box(self, info, "对角线：自己到自己，距离 = 0", max_width=8.2)
        self.wait(2.0)

        # ==========================================================
        # 4. 高亮直接相邻的格子（边权已填好），其余是 ∞
        # ==========================================================
        adj_pairs = []
        for u, v, w in EDGES:
            i, j = NODES.index(u), NODES.index(v)
            adj_pairs.append((i, j))
            adj_pairs.append((j, i))
        for i, j in adj_pairs:
            set_cell_color(cells[(i, j)], HIGHLIGHT, text_color=HIGHLIGHT, opacity=0.25)
        self.play(*[cells[(i, j)][0].animate.set_stroke_color(HIGHLIGHT)
                    for i, j in adj_pairs], run_time=0.8)
        update_info_box(self, info, "直接相邻的格子，已经填好边权", max_width=8.2)
        self.wait(2.0)

        update_info_box(self, info, "剩下的 ∞：两点没直连，距离还不知道", max_width=8.2)
        self.wait(2.4)

        # 数一下：直连只填了一小半，大量格子还是 ∞
        update_info_box(self, info, "8×8 共 64 格，直连只填了一小半", max_width=8.2)
        self.wait(2.2)

        # ==========================================================
        # 5. 点题：Floyd 的目标 = 把整张表填满
        # ==========================================================
        update_info_box(self, info, "Floyd 的目标：靠中转点，把 ∞ 一格格填成最短距离",
                        max_width=8.2)
        self.wait(2.6)

        # 结尾面板：和 Dijkstra 的分工 + 下一条钩子
        self.play(FadeOut(info), run_time=0.5)
        panel = RoundedRectangle(width=8.2, height=1.7, corner_radius=0.25,
                                 stroke_color=PRIMARY, stroke_width=1.5,
                                 fill_color=PANEL, fill_opacity=0.9)
        panel.move_to(DOWN * 5.6)
        line1 = Text("Dijkstra 算一个起点，Floyd 算所有点对",
                     font_size=SIZE_BODY, color=TEXT_MAIN, weight=BOLD)
        line1.move_to(panel.get_center() + UP * 0.28)
        line2 = Text("下一条：三重循环，靠中转点把 ∞ 一个个填掉",
                     font_size=SIZE_TINY, color=TEXT_DIM)
        line2.move_to(panel.get_center() + DOWN * 0.45)
        self.play(FadeIn(panel), FadeIn(line1, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(line2, shift=UP * 0.2), run_time=0.5)
        self.wait(3.0)


if __name__ == "__main__":
    print("\n-------------- start --------------\n")

    print("\n--------------- end ---------------\n")
