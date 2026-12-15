# _*_ coding: utf-8 _*_
# @Time     : 2026/12/15 17:21
# @Author   : GuanXK
# @File     : ep01_greedy_weighted.py.py

"""
scenes/basic/ep01_greedy_weighted.py
EP01：带权图 + 贪心算法｜16:9横屏
共用图数据抽离至 common/graph_data.py
旁白脚本对应：带权图概念、贪心推演、暴露局部最优陷阱
ManimCE 0.19.1
渲染命令：
manim -ql --disable_caching scenes/basic/ep01_greedy_weighted.py Ep01
manim -qh scenes/basic/ep01_greedy_weighted.py Ep01
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from manim import *
from common.horizontal import *
from common.palette import *
from common.helpers import *
from common.graph_data import NODE_POS, EDGE_LIST, EDGE_DICT, GREEDY_PATH, OPTIMAL_PATH, GREEDY_COST, OPTIMAL_COST, \
    get_node_pos


class Ep01(Scene):
    def construct(self):
        # ---------------- 0. 标题区 ----------------
        title = make_title("带权图与贪心：最短路径的起点", position=UP * 3.8)
        sub_title = make_subtitle("为什么每次选最近的路，最后反而绕远？", position=UP * 3.0)
        self.play(FadeIn(title, shift=DOWN * 0.25), run_time=0.7)
        self.play(FadeIn(sub_title, shift=DOWN * 0.25), run_time=0.6)
        self.wait(2.2)

        info_box = make_info_box("导航里的代价，不等于物理距离", width=7.4, height=1.15, position=DOWN * 3.6)
        self.play(FadeIn(info_box), run_time=0.6)
        self.wait(2.0)

        # ---------------- 1. 绘制节点 ----------------
        node_group = VGroup()
        node_dict = {}
        for name, (x, y) in NODE_POS.items():
            nc = get_node_pos(name)
            node = make_graph_node(name, nc)
            node_dict[name] = node
            node_group.add(node)

        update_info_box(self, info_box, "这是节点：代表城市路口", max_width=7.0)
        self.play(LaggedStart(*[FadeIn(n) for n in node_group], lag_ratio=0.15), run_time=1.8)
        self.wait(1.6)

        # ---------------- 2. 绘制边 + 权重标签 ----------------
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

        update_info_box(self, info_box, "这是边，数字是通行代价（分钟）", max_width=7.0)
        self.play(LaggedStart(*[Create(e) for e in edge_group], lag_ratio=0.08), run_time=2.2)
        self.play(FadeIn(label_group), run_time=1.2)
        self.wait(2.4)

        # ---------------- 3. 解释贪心规则 ----------------
        update_info_box(self, info_box, "贪心规则：站在当前点，永远选相邻代价最小的路", max_width=7.0)
        self.wait(2.8)

        self.play(node_dict["S"][0].animate.set_color(ACCENT), run_time=0.8)
        self.wait(1.2)

        update_info_box(self, info_box, "S的邻居：B(2), A(4), C(7)，贪心选最小的B", max_width=7.0)
        self.wait(2.6)

        # ---------------- 4. 贪心推演路径 ----------------
        greedy_edges = list(zip(GREEDY_PATH[:-1], GREEDY_PATH[1:]))
        greedy_path_lines = VGroup()
        for u, v in greedy_edges:
            k = (u, v) if u < v else (v, u)
            l = edge_line_map[k].copy()
            l.set_color(WARN).set_stroke_width(4.5)
            greedy_path_lines.add(l)

        update_info_box(self, info_box, "开始贪心往前走：S → B", max_width=7.0)
        self.play(Create(greedy_path_lines[0]), run_time=1.0)
        self.play(node_dict["B"][0].animate.set_color(WARN), run_time=0.6)
        self.wait(1.4)

        update_info_box(self, info_box, "到B，邻居最小是E(3)：B → E", max_width=7.0)
        self.play(Create(greedy_path_lines[1]), run_time=1.0)
        self.play(node_dict["E"][0].animate.set_color(WARN), run_time=0.6)
        self.wait(1.4)

        update_info_box(self, info_box, "到E，邻居最小是H(2)：E → H", max_width=7.0)
        self.play(Create(greedy_path_lines[2]), run_time=1.0)
        self.play(node_dict["H"][0].animate.set_color(WARN), run_time=0.6)
        self.wait(1.4)

        update_info_box(self, info_box, "到H，只能走H→T(12)，贪心抵达终点", max_width=7.0)
        self.play(Create(greedy_path_lines[3]), run_time=1.0)
        self.play(node_dict["T"][0].animate.set_color(WARN), run_time=0.6)
        self.wait(2.2)

        update_info_box(self, info_box, f"贪心路线总代价：{GREEDY_COST}", max_width=7.0)
        self.wait(2.0)

        # ---------------- 5. 画出真正最优路径 ----------------
        opt_edges = list(zip(OPTIMAL_PATH[:-1], OPTIMAL_PATH[1:]))
        opt_lines = VGroup()
        for u, v in opt_edges:
            k = (u, v) if u < v else (v, u)
            l = edge_line_map[k].copy()
            l.set_color(ACCENT).set_stroke_width(4.5)
            opt_lines.add(l)

        update_info_box(self, info_box, "但全局最优路线：S → C → F → G → T", max_width=7.0)
        self.wait(2.0)
        self.play(LaggedStart(*[Create(line) for line in opt_lines], lag_ratio=0.22), run_time=2.2)

        update_info_box(self, info_box, f"最优路线总代价：{OPTIMAL_COST}", max_width=7.0)
        self.wait(2.2)

        # ---------------- 6. 总结，引出Dijkstra ----------------
        update_info_box(self, info_box, "贪心：简单快，但【不保证全局最短】，只看眼前，掉入局部最优陷阱", max_width=7.0)
        self.wait(2.8)

        # 收尾提示面板
        self.play(FadeOut(info_box), run_time=0.5)
        end_panel = RoundedRectangle(width=7.6, height=1.4, corner_radius=0.25,
                                     stroke_color=PRIMARY, stroke_width=1.2, fill_color=PANEL, fill_opacity=0.9)
        end_panel.move_to(DOWN * 3.4)
        t1 = Text("贪心有局部最优陷阱，想要保证最短，我们需要 Dijkstra", font_size=SIZE_BODY, color=TEXT_MAIN,
                  weight=BOLD)
        t1.scale_to_fit_width(7.2)
        t1.move_to(end_panel.get_center() + UP * 0.25)
        t2 = Text("下一集：Dijkstra 算法", font_size=SIZE_SMALL, color=TEXT_DIM)
        t2.move_to(end_panel.get_center() + DOWN * 0.4)
        self.play(FadeIn(end_panel), FadeIn(t1, shift=UP * 0.2), run_time=0.8)
        self.play(FadeIn(t2, shift=UP * 0.2), run_time=0.5)
        self.wait(3.0)


if __name__ == "__main__":
    print("\n---------------- start ----------------\n")

    print("Ep01 渲染开始")

    print("\n----------------- end -----------------\n")
