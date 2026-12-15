# _*_ coding: utf-8 _*_
# @Time     : 2026/12/15 17:29
# @Author   : GuanXK
# @File     : ep02_dijkstra.py.py

"""
scenes/basic/ep02_dijkstra.py
EP02：Dijkstra 算法｜16:9横屏
共用图数据：common/graph_data.py
内容：距离表、松弛操作、开放集合/已确定集合、完整推演、优缺点总结，承接EP01
ManimCE 0.19.1
渲染命令：
manim -ql --disable_caching scenes/basic/ep02_dijkstra.py Ep02
manim -qh scenes/basic/ep02_dijkstra.py Ep02
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from manim import *
from common.horizontal import *
from common.palette import *
from common.helpers import *
from common.graph_data import NODE_POS, EDGE_LIST, EDGE_DICT, get_node_pos

INF = 999


class Ep02(Scene):
    def construct(self):
        # ---------------- 0. 标题区 ----------------
        title = make_title("Dijkstra：能保证最短路径的算法", position=UP * 3.8)
        sub_title = make_subtitle("但是它没有方向，会盲目向外探索", position=UP * 3.0)
        self.play(FadeIn(title, shift=DOWN * 0.25), run_time=0.7)
        self.play(FadeIn(sub_title, shift=DOWN * 0.25), run_time=0.6)
        self.wait(2.2)

        info_box = make_info_box("上一集贪心只看眼前，Dijkstra 可以拿到全局最短", width=7.4, height=1.15,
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

        # ---------------- 2. 核心概念：g、已确定集合、松弛公式 ----------------
        update_info_box(self, info_box, "g：起点S到该节点当前已知最短代价", max_width=7.0)
        self.wait(2.2)

        relax_formula = MathTex(r"if\ g[v] > g[u] + w(u,v):\quad g[v] = g[u] + w(u,v)")
        relax_formula.scale(0.75)
        relax_formula.move_to(RIGHT * 5.2 + UP * 1.2)
        formula_title = make_table_title("松弛操作 Relax")
        formula_title.move_to(relax_formula.get_top() + UP * 0.4)
        self.play(FadeIn(formula_title), FadeIn(relax_formula), run_time=0.8)
        self.wait(2.6)

        update_info_box(self, info_box, "规则：每次从【未确定】里选g最小的节点，敲定它的最短距离", max_width=7.0)
        self.wait(2.6)

        # ---------------- 3. 初始化距离表 ----------------
        node_names = ["S", "A", "B", "C", "D", "E", "F", "G", "H", "T"]
        init_dist = {n: INF for n in node_names}
        init_dist["S"] = 0
        fixed = set()

        # 表格布局，放在右侧下方
        table_title = make_table_title("距离表 g")
        table_title.move_to(RIGHT * 5.2 + DOWN * 0.2)

        table_entries = VGroup()
        for idx, n in enumerate(node_names):
            col_text = Text(f"{n}: {init_dist[n]}", font_size=SIZE_SMALL)
            col_text.move_to(RIGHT * 5.2 + DOWN * (0.6 + idx * 0.42))
            table_entries.add(col_text)

        self.play(FadeIn(table_title), FadeIn(table_entries), run_time=0.8)
        self.wait(1.4)

        # 辅助函数：刷新表格动画
        def refresh_table(old_entries, dist_dict):
            new_g = VGroup()
            for idx, n in enumerate(node_names):
                s = f"{n}: {dist_dict[n]}"
                nt = Text(s, font_size=SIZE_SMALL)
                nt.move_to(RIGHT * 5.2 + DOWN * (0.6 + idx * 0.42))
                new_g.add(nt)
            return new_g

        # 邻接关系
        adj = {}
        for u, v, w in EDGE_LIST:
            if u not in adj: adj[u] = []
            adj[u].append((v, w))
            if v not in adj: adj[v] = []
            adj[v].append((u, w))

        # ---------------- 4. Dijkstra 完整迭代推演 ----------------
        dist = init_dist.copy()
        step_info = [
            ("S", "选中S，更新邻居 A(4), B(2), C(7)"),
            ("B", "选中B，更新邻居 E(2+3=5), F(2+11=13)"),
            ("A", "选中A，更新邻居 D(4+1=5), E 当前5不变"),
            ("E", "选中E，更新邻居 H(5+2=7), T(5+14=19)"),
            ("C", "选中C，更新邻居 F(7+2=9), G(7+5=12)"),
            ("D", "选中D，更新邻居 H 当前7不变"),
            ("F", "选中F，更新邻居 G(9+3=12), T(9+6=15)"),
            ("H", "选中H，更新邻居 T 当前15不变"),
            ("G", "选中G，更新邻居 T(12+4=16)"),
            ("T", "终点T确定，最短代价16")
        ]

        for pick_node, tip_text in step_info:
            update_info_box(self, info_box, tip_text, max_width=7.0)
            self.play(node_dict[pick_node][0].animate.set_color(ACCENT), run_time=0.7)
            self.wait(1.0)

            # 松弛所有邻接点
            for nb, w in adj[pick_node]:
                if nb in fixed:
                    continue
                if dist[nb] > dist[pick_node] + w:
                    dist[nb] = dist[pick_node] + w

            fixed.add(pick_node)
            new_table = refresh_table(table_entries, dist)
            self.play(ReplacementTransform(table_entries, new_table), run_time=0.7)
            table_entries = new_table
            self.wait(1.2)

        # ---------------- 5. 高亮最优路径 S→C→F→G→T ----------------
        opt_edges = [("S", "C"), ("C", "F"), ("F", "G"), ("G", "T")]
        opt_lines = VGroup()
        for u, v in opt_edges:
            k = (u, v) if u < v else (v, u)
            l = edge_line_map[k].copy()
            l.set_color(ACCENT).set_stroke_width(4.5)
            opt_lines.add(l)

        update_info_box(self, info_box, "Dijkstra 找到全局最短路径，总代价：16", max_width=7.0)
        self.play(LaggedStart(*[Create(line) for line in opt_lines], lag_ratio=0.22), run_time=2.0)
        self.wait(2.2)

        # ---------------- 6. 总结：优点、缺陷，引出A* ----------------
        update_info_box(self, info_box, "优点：边权非负时一定全局最短；缺点：四面八方盲搜，大量无效探索", max_width=7.0)
        self.wait(2.8)

        self.play(FadeOut(info_box), run_time=0.5)
        end_panel = RoundedRectangle(width=7.6, height=1.4, corner_radius=0.25,
                                     stroke_color=PRIMARY, stroke_width=1.2, fill_color=PANEL, fill_opacity=0.9)
        end_panel.move_to(DOWN * 3.4)
        t1 = Text("Dijkstra没有方向感知，加上启发函数，就是A*算法", font_size=SIZE_BODY, color=TEXT_MAIN, weight=BOLD)
        t1.scale_to_fit_width(7.2)
        t1.move_to(end_panel.get_center() + UP * 0.25)
        t2 = Text("下一集：A* 算法", font_size=SIZE_SMALL, color=TEXT_DIM)
        t2.move_to(end_panel.get_center() + DOWN * 0.4)
        self.play(FadeIn(end_panel), FadeIn(t1, shift=UP * 0.2), run_time=0.8)
        self.play(FadeIn(t2, shift=UP * 0.2), run_time=0.5)
        self.wait(3.0)


if __name__ == "__main__":
    print("\n---------------- start ----------------\n")

    print("Ep02 Dijkstra 渲染开始")

    print("\n----------------- end -----------------\n")
