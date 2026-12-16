# _*_ coding: utf-8 _*_
# @Time     : 2026/12/15 17:30
# @Author   : GuanXK
# @File     : ep03_astar.py.py

"""
scenes/basic/ep03_astar.py
EP03：A* 算法｜16:9横屏
共用图数据：common/graph_data.py
内容：f = g + h，g已走代价、h启发预估代价(直线距离)、可采纳性、开放/关闭表、同图推演，对比Dijkstra盲搜
ManimCE 0.19.1
渲染命令：
manim -ql --disable_caching scenes/basic/ep03_astar.py Ep03
manim -qh scenes/basic/ep03_astar.py Ep03
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import math

from manim import *
from common.horizontal import *
from common.palette import *
# from common.helpers import *
from common.graph_data import NODE_POS, EDGE_LIST, EDGE_DICT, get_node_pos

INF = 999


def euclidean_dist(p1, p2):
    """欧几里得直线距离，作为启发函数 h，保证可采纳（乐观估计）"""
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])


class Ep03(Scene):
    def construct(self):
        # ---------------- 0. 标题区 ----------------
        title = make_title("A*：给Dijkstra加上方向感知", position=UP * 3.8)
        sub_title = make_subtitle("f = g + h，启发式搜索，减少无效探索", position=UP * 3.0)
        self.play(FadeIn(title, shift=DOWN * 0.25), run_time=0.7)
        self.play(FadeIn(sub_title, shift=DOWN * 0.25), run_time=0.6)
        self.wait(2.2)

        info_box = make_info_box("Dijkstra四面八方盲搜；A*用启发函数预判终点方向", width=7.4, height=1.15,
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

        # ---------------- 2. 核心公式 f = g + h ----------------
        update_info_box(self, info_box, "A*核心公式：f = g + h", max_width=7.0)
        self.wait(2.0)

        formula = MathTex(r"f(v) = g(v) + h(v)")
        formula.scale(0.8)
        formula.move_to(RIGHT * 5.2 + UP * 1.8)
        f_title = make_table_title("A* 公式")
        f_title.move_to(formula.get_top() + UP * 0.4)

        g_text = Text("g：起点S走到v，已经付出的真实代价", font_size=SIZE_SMALL, color=TEXT_MAIN)
        g_text.scale(0.9)
        g_text.move_to(RIGHT * 5.2 + UP * 1.0)
        h_text = Text("h：v到终点T，预估剩余代价（直线距离）", font_size=SIZE_SMALL, color=TEXT_MAIN)
        h_text.scale(0.9)
        h_text.move_to(RIGHT * 5.2 + UP * 0.4)
        note_text = Text("h不能高估真实距离，这叫【可采纳性】，才能保证最短", font_size=SIZE_TINY, color=WARN)
        note_text.scale(0.9)
        note_text.move_to(RIGHT * 5.2 + DOWN * 0.2)

        self.play(FadeIn(f_title), FadeIn(formula), run_time=0.8)
        self.play(FadeIn(g_text), FadeIn(h_text), FadeIn(note_text), run_time=1.0)
        self.wait(2.6)

        # ---------------- 3. 初始化，预计算所有节点h值 ----------------
        node_names = ["S", "A", "B", "C", "D", "E", "F", "G", "H", "T"]
        pos_map = {n: get_node_pos(n) for n in node_names}
        h_map = {n: round(euclidean_dist(pos_map[n], pos_map["T"]), 2) for n in node_names}

        # 邻接表
        adj = {}
        for u, v, w in EDGE_LIST:
            if u not in adj: adj[u] = []
            adj[u].append((v, w))
            if v not in adj: adj[v] = []
            adj[v].append((u, w))

        # A* 状态
        g_map = {n: INF for n in node_names}
        f_map = {n: INF for n in node_names}
        g_map["S"] = 0
        f_map["S"] = h_map["S"]
        open_set = {"S"}
        closed_set = set()
        came_from = dict()

        # 表格：右侧下方，展示 g / h / f
        table_title = make_table_title("A* 状态表 | g + h = f")
        table_title.move_to(RIGHT * 5.2 + DOWN * 0.2)
        table_entries = VGroup()
        for idx, n in enumerate(node_names):
            line_text = Text(f"{n}: g={g_map[n]} h={h_map[n]} f={f_map[n]}", font_size=SIZE_TINY)
            line_text.move_to(RIGHT * 5.2 + DOWN * (0.6 + idx * 0.38))
            table_entries.add(line_text)
        self.play(FadeIn(table_title), FadeIn(table_entries), run_time=0.8)
        self.wait(1.4)

        def refresh_astar_table(old_entries, g_dict, h_dict, f_dict):
            new_g = VGroup()
            for idx, n in enumerate(node_names):
                s = f"{n}: g={g_dict[n]} h={h_dict[n]} f={f_dict[n]}"
                nt = Text(s, font_size=SIZE_TINY)
                nt.move_to(RIGHT * 5.2 + DOWN * (0.6 + idx * 0.38))
                new_g.add(nt)
            return new_g

        # ---------------- 4. A* 推演步骤（优先朝T方向扩展，避开D、H这类远节点） ----------------
        step_info = [
            ("S", "选中S，更新邻居 A,B,C 的g和f"),
            ("C", "C的f最小，优先扩展C：更新F、G"),
            ("F", "F的f最小，扩展F：更新G、T"),
            ("G", "G的f最小，扩展G，抵达终点T")
        ]

        for pick_node, tip_text in step_info:
            update_info_box(self, info_box, tip_text, max_width=7.0)
            self.play(node_dict[pick_node][0].animate.set_color(ACCENT), run_time=0.7)
            self.wait(1.0)

            open_set.remove(pick_node)
            closed_set.add(pick_node)

            for nb, w in adj[pick_node]:
                if nb in closed_set:
                    continue
                tentative_g = g_map[pick_node] + w
                if tentative_g < g_map[nb]:
                    came_from[nb] = pick_node
                    g_map[nb] = tentative_g
                    f_map[nb] = g_map[nb] + h_map[nb]
                    if nb not in open_set:
                        open_set.add(nb)

            new_table = refresh_astar_table(table_entries, g_map, h_map, f_map)
            self.play(ReplacementTransform(table_entries, new_table), run_time=0.7)
            table_entries = new_table
            self.wait(1.2)

        # ---------------- 5. 回溯最优路径 S→C→F→G→T ----------------
        opt_edges = [("S", "C"), ("C", "F"), ("F", "G"), ("G", "T")]
        opt_lines = VGroup()
        for u, v in opt_edges:
            k = (u, v) if u < v else (v, u)
            l = edge_line_map[k].copy()
            l.set_color(ACCENT).set_stroke_width(4.5)
            opt_lines.add(l)

        update_info_box(self, info_box, "A* 同样找到最短路径，但是探索节点更少，效率更高", max_width=7.0)
        self.play(LaggedStart(*[Create(line) for line in opt_lines], lag_ratio=0.22), run_time=2.0)
        self.wait(2.2)

        # ---------------- 6. 总结、边界、引出Floyd ----------------
        update_info_box(self, info_box, "优点：带方向，搜索更快；前提：h必须可采纳；h差会退化到贪心/盲搜", max_width=7.0)
        self.wait(2.8)

        self.play(FadeOut(info_box), run_time=0.5)
        end_panel = RoundedRectangle(width=7.6, height=1.4, corner_radius=0.25,
                                     stroke_color=PRIMARY, stroke_width=1.2, fill_color=PANEL, fill_opacity=0.9)
        end_panel.move_to(DOWN * 3.4)
        t1 = Text("前面都是单点寻路，Floyd一次性算出所有点两两最短路径", font_size=SIZE_BODY, color=TEXT_MAIN,
                  weight=BOLD)
        t1.scale_to_fit_width(7.2)
        t1.move_to(end_panel.get_center() + UP * 0.25)
        t2 = Text("下一集：Floyd-Warshall", font_size=SIZE_SMALL, color=TEXT_DIM)
        t2.move_to(end_panel.get_center() + DOWN * 0.4)
        self.play(FadeIn(end_panel), FadeIn(t1, shift=UP * 0.2), run_time=0.8)
        self.play(FadeIn(t2, shift=UP * 0.2), run_time=0.5)
        self.wait(3.0)


if __name__ == "__main__":
    print("\n---------------- start ----------------\n")

    print("Ep03 A* 渲染开始")

    print("\n----------------- end -----------------\n")
