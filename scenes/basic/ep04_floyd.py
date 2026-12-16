# _*_ coding: utf-8 _*_
# @Time     : 2026/12/15 17:31
# @Author   : GuanXK
# @File     : ep04_floyd.py.py

"""
scenes/basic/ep04_floyd.py
EP04：Floyd-Warshall 算法｜16:9横屏
共用图数据：common/graph_data.py
内容：全点对最短路径、邻接矩阵、中转松弛公式、核心思想：允许经过k作为中转点
ManimCE 0.19.1
渲染命令：
manim -ql --disable_caching scenes/basic/ep04_floyd.py Ep04
manim -qh scenes/basic/ep04_floyd.py Ep04
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from manim import *
from common.horizontal import *
from common.palette import *
# from common.helpers import *
from common.graph_data import NODE_POS, EDGE_LIST, EDGE_DICT, get_node_pos

INF = 999
NODE_NAMES = ["S", "A", "B", "C", "D", "E", "F", "G", "H", "T"]
N = len(NODE_NAMES)
idx_map = {name: i for i, name in enumerate(NODE_NAMES)}


class Ep04(Scene):
    def construct(self):
        # ---------------- 0. 标题区 ----------------
        title = make_title("Floyd-Warshall：一次性求所有点两两最短路径", position=UP * 3.8)
        sub_title = make_subtitle("不再固定起点，用中转点不断松弛距离矩阵", position=UP * 3.0)
        self.play(FadeIn(title, shift=DOWN * 0.25), run_time=0.7)
        self.play(FadeIn(sub_title, shift=DOWN * 0.25), run_time=0.6)
        self.wait(2.2)

        info_box = make_info_box("Dijkstra/A*是单点到单点；Floyd直接算全点对最短路径", width=7.4, height=1.15,
                                 position=DOWN * 3.6)
        self.play(FadeIn(info_box), run_time=0.6)
        self.wait(2.0)

        # ---------------- 1. 绘制复用图 ----------------
        node_group = VGroup()
        node_dict = {}
        for name, (x, y) in NODE_POS.items():
            nc = get_node_pos(name)
            node = make_graph_node(name, nc)
            node_dict[name] = node
            node_group.add(node)

        edge_group = VGroup()
        label_group = VGroup()
        edge_line_map = dict()
        for u, v, w in EDGE_LIST:
            p1 = get_node_pos(u)
            p2 = get_node_pos(v)
            line = Line(p1, p2, stroke_width=2.4, color=GRAY_B)
            key = (u, v) if u < v else (v, u)
            edge_line_map[key] = line
            edge_group.add(line)
            mid = (p1 + p2) / 2
            label = make_edge_label(str(w), mid)
            label_group.add(label)

        self.play(LaggedStart(*[FadeIn(n) for n in node_group], lag_ratio=0.15), run_time=1.8)
        self.play(LaggedStart(*[Create(e) for e in edge_group], lag_ratio=0.08), run_time=2.2)
        self.play(FadeIn(label_group), run_time=1.2)
        self.wait(1.6)

        # ---------------- 2. Floyd核心公式 ----------------
        update_info_box(self, info_box, "Floyd核心松弛公式", max_width=7.0)
        self.wait(2.0)

        formula = MathTex(r"d[i][j] = \min(d[i][j],\ d[i][k] + d[k][j])")
        formula.scale(0.75)
        formula.move_to(RIGHT * 5.2 + UP * 1.8)
        f_title = make_table_title("Floyd 松弛")
        f_title.move_to(formula.get_top() + UP * 0.4)

        note1 = Text("k = 中转节点", font_size=SIZE_SMALL, color=TEXT_MAIN)
        note1.scale(0.9)
        note1.move_to(RIGHT * 5.2 + UP * 1.0)
        note2 = Text("含义：i到j，是否走 i→k→j 更近", font_size=SIZE_SMALL, color=TEXT_MAIN)
        note2.scale(0.9)
        note2.move_to(RIGHT * 5.2 + UP * 0.4)

        self.play(FadeIn(f_title), FadeIn(formula), run_time=0.8)
        self.play(FadeIn(note1), FadeIn(note2), run_time=1.0)
        self.wait(2.6)

        # ---------------- 3. 初始化邻接矩阵 ----------------
        # 初始化矩阵
        dist_mat = [[INF] * N for _ in range(N)]
        for i in range(N):
            dist_mat[i][i] = 0
        for u, v, w in EDGE_LIST:
            i = idx_map[u]
            j = idx_map[v]
            dist_mat[i][j] = w
            dist_mat[j][i] = w

        matrix_title = make_table_title("距离矩阵 d")
        matrix_title.move_to(RIGHT * 5.2 + DOWN * 0.2)

        def build_matrix_vgroup(mat):
            vg = VGroup()
            for i, row in enumerate(mat):
                row_text = []
                for val in row:
                    s = str(val) if val != INF else "∞"
                    t = Text(s, font_size=SIZE_TINY)
                    row_text.append(t)
                row_g = VGroup(*row_text).arrange(RIGHT, buff=0.22)
                row_g.move_to(RIGHT * 5.2 + DOWN * (0.6 + i * 0.36))
                vg.add(row_g)
            return vg

        matrix_vg = build_matrix_vgroup(dist_mat)
        self.play(FadeIn(matrix_title), FadeIn(matrix_vg), run_time=0.8)
        self.wait(1.4)

        # ---------------- 4. 选中转点k=F，演示一次松弛（直观例子 S->T） ----------------
        update_info_box(self, info_box, "取中转点 k=F，看看 S 到 T 能不能变短", max_width=7.0)
        self.wait(2.0)

        k_name = "F"
        k_idx = idx_map[k_name]
        self.play(node_dict[k_name][0].animate.set_color(ACCENT), run_time=0.7)
        self.wait(1.0)

        # 执行k=F这一轮松弛
        for i in range(N):
            for j in range(N):
                if dist_mat[i][j] > dist_mat[i][k_idx] + dist_mat[k_idx][j]:
                    dist_mat[i][j] = dist_mat[i][k_idx] + dist_mat[k_idx][j]

        new_matrix = build_matrix_vgroup(dist_mat)
        self.play(ReplacementTransform(matrix_vg, new_matrix), run_time=0.7)
        matrix_vg = new_matrix
        self.wait(1.2)

        update_info_box(self, info_box, "遍历全部节点依次作为中转点，矩阵最终收敛，得到所有点最短距离", max_width=7.0)
        self.wait(2.4)

        # ---------------- 5. 总结 Floyd 的优缺点 ----------------
        update_info_box(self, info_box, "优点：代码极简、一次性拿到全点对；缺点：复杂度高 O(N^3)，节点多的时候很慢",
                        max_width=7.0)
        self.wait(2.8)

        self.play(FadeOut(info_box), run_time=0.5)
        end_panel = RoundedRectangle(width=7.6, height=1.4, corner_radius=0.25,
                                     stroke_color=PRIMARY, stroke_width=1.2, fill_color=PANEL, fill_opacity=0.9)
        end_panel.move_to(DOWN * 3.4)
        t1 = Text("最短路径系列到此完结，下一期开启AI基础算子板块", font_size=SIZE_BODY, color=TEXT_MAIN, weight=BOLD)
        t1.scale_to_fit_width(7.2)
        t1.move_to(end_panel.get_center() + UP * 0.25)
        t2 = Text("预告：AI基础算子", font_size=SIZE_SMALL, color=TEXT_DIM)
        t2.move_to(end_panel.get_center() + DOWN * 0.4)
        self.play(FadeIn(end_panel), FadeIn(t1, shift=UP * 0.2), run_time=0.8)
        self.play(FadeIn(t2, shift=UP * 0.2), run_time=0.5)
        self.wait(3.0)


if __name__ == "__main__":
    print("\n---------------- start ----------------\n")

    print("Ep04 Floyd-Warshall 渲染开始")

    print("\n----------------- end -----------------\n")
