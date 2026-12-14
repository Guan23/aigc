# _*_ coding: utf-8 _*_
# @Time     : 2026/12/14 16:03
# @Author   : GuanXK
# @File     : 03_dijkstra_idea.py.py

"""
最短路径系列 · 第一季 · Dijkstra 第 1 条：导航怎么保证不迷路？
=====================================================================
内容方向（2026-12 新框架）：
    主推组合 = 现实场景打底 + 反常识对比做钩子 + 游戏调剂；
    人生隐喻只在系列收官偶尔点睛，本条不加鸡汤。

系列定位（第一季先冲流量，主打 Dijkstra + A*）：
    01 带权图是什么？（边有权重：距离/时间/红绿灯）
    02 贪心：每次走眼前最近的路，会踩什么坑？（局部最优陷阱）
    03 Dijkstra 第 1 条：算法核心思路（本条）
    04 Dijkstra 第 2 条：一步步推演完整过程
    05 Dijkstra 第 3 条：为什么它不会走错？
    06 A* 第 1 条：Dijkstra 的问题——盲目探索
    07 A* 第 2 条：启发式，心里有目标是什么意思
    08 A* 第 3 条：完整推演 + 对比 Dijkstra
    （第二季再做 Floyd 与工程细节）

本条（Dijkstra 第 1 条）只讲一件事，30~45 秒：
    钩子：导航明明每条路都能走，为什么它给出的路线永远靠谱、不会绕远？
    对比：贪心是「走到哪算哪、拍板就不回头」，会踩坑（15 vs 12）；
    答案：Dijkstra 先记一张「到各点目前已知的最短距离」，
          谁当前离起点最近，先把谁定死，再顺手更新邻居。

布局说明（竖屏 9:16，安全区 x∈[-4,4]，y∈[-6.5,7]）：
    地图整体上移 1.6；距离表放画面右下（x≈+1.5/+2.9，y≈-2.7 起），
    与下半排 C/D/F 节点错开，不压节点。

渲染命令（在 aigc/ 目录下执行）：
    低清快速预览： manim -ql --disable_caching scenes/basic/03_dijkstra_idea.py DijkstraIdea
    高清出片：     manim -qh scenes/basic/03_dijkstra_idea.py DijkstraIdea
"""

import os
import sys

# 三级回退定位项目根目录，保证在 PyCharm / 终端、双机环境都能 import common
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from manim import *
from common.vertical import *
from common.palette import *
from common.helpers import *
# 全系列共用的同一张图
from common.graph_data import (
    NODE_POS, EDGES, START, GOAL,
    GREEDY_ROUTE, GREEDY_DIST,
    SHORTEST_PATH_TO_G, SHORTEST_DIST_TO_G,
)


class DijkstraIdea(Scene):
    def construct(self):
        # ==========================================================
        # 0. 现实钩子：导航怎么保证永远不迷路？
        # ==========================================================
        title = make_title("Dijkstra：导航怎么不迷路？",
                           font_size=40, position=UP * 6.6)
        subtitle = make_subtitle("每条路都能走，凭什么它选的不会绕远",
                                 position=UP * 5.6)
        self.play(FadeIn(title, shift=DOWN * 0.3), run_time=0.6)
        self.play(FadeIn(subtitle, shift=DOWN * 0.3), run_time=0.5)
        self.wait(1.2)

        # ==========================================================
        # 1. 把同一张图摆出来（与贪心两条同图，不重复科普概念）
        #    地图整体上移 1.6，下半区留给距离表
        # ==========================================================
        info = make_info_box("先看反例：只挑眼前最近的路，会怎样？",
                             width=8.4, position=DOWN * 5.8)
        self.play(FadeIn(info), run_time=0.5)

        MAP_SHIFT = UP * 1.6  # 地图整体上移量，腾出右下区给距离表

        nodes = {}
        for name, p in NODE_POS.items():
            color = ACCENT if name in (START, GOAL) else PRIMARY
            n = make_graph_node(name, p + MAP_SHIFT, radius=0.45, fill_color=color)
            nodes[name] = n
            self.add(n)

        edge_objs = {}
        for u, v, w in EDGES:
            e = make_edge(nodes[u], nodes[v], weight=w)
            edge_objs[(u, v)] = e
            edge_objs[(v, u)] = e
            self.add(e)
        self.wait(1.0)

        # ==========================================================
        # 2. 反常识对比：贪心翻车（红）S-A-B-E-F-G = 15
        #    观众刚看过贪心那条，这里快速回顾，点明「只挑最近会绕远」
        # ==========================================================
        greedy_edges = [("S", "A"), ("A", "B"), ("B", "E"), ("E", "F"), ("F", "G")]
        bad_edges = VGroup()
        for u, v in greedy_edges:
            e = edge_objs[(u, v)]
            self.play(e[0].animate.set_stroke_color(WARN).set_stroke_width(4),
                      run_time=0.35)
            bad_edges.add(e[0])
        self.wait(1.0)

        total_bad = Text("贪心：15", font_size=SIZE_BODY, color=WARN, weight=BOLD)
        total_bad.move_to(UP * 4.6)
        self.play(FadeIn(total_bad, shift=DOWN * 0.2), run_time=0.5)
        update_info_box(self, info, "只挑最近：S-A-B-E-F-G，合计 15", max_width=8.0)
        self.wait(1.6)

        # ==========================================================
        # 3. 真最短路（绿）S-A-B-G = 12，导航选的是这条
        # ==========================================================
        self.play(bad_edges.animate.set_stroke_opacity(0.2), run_time=0.5)
        good_edges = VGroup()
        for u, v in [("S", "A"), ("A", "B"), ("B", "G")]:
            e = edge_objs[(u, v)]
            self.play(e[0].animate.set_stroke_color(ACCENT).set_stroke_width(4),
                      run_time=0.4)
            good_edges.add(e[0])

        total_good = Text("导航选的：12", font_size=SIZE_BODY, color=ACCENT, weight=BOLD)
        total_good.move_to(UP * 4.6)
        self.play(FadeIn(total_good, shift=UP * 0.2), run_time=0.5)
        update_info_box(self, info, "导航选：S-A-B-G，合计 12，更短", max_width=8.0)
        self.wait(1.8)

        # ==========================================================
        # 4. 点出差别：贪心走到 B 就拍板，从不回头比较
        # ==========================================================
        self.play(FadeOut(total_bad), FadeOut(total_good), run_time=0.5)
        # 把红/绿路径都淡掉，腾出画面讲思路
        self.play(bad_edges.animate.set_stroke_opacity(0.0),
                  good_edges.animate.set_stroke_opacity(0.0), run_time=0.5)

        update_info_box(self, info, "差别：贪心走到 B 就拍板\n从不回头比较别的走法",
                        max_width=8.0)
        # 单独把 B 点高亮，指出「就是这里拍板错了」
        self.play(nodes["B"][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(5),
                  run_time=0.6)
        self.wait(1.8)
        self.play(nodes["B"][0].animate.set_stroke_color(PRIMARY).set_stroke_width(2),
                  run_time=0.4)

        # ==========================================================
        # 5. Dijkstra 的思路：记一张「最短距离表」，允许更新
        #    距离表放画面右下（x=+1.5 节点名 / x=+2.9 距离值），
        #    纵向 y≈-2.7 起四行，与左侧 C/D/F 节点错开，不压节点。
        #    只列 S/A/B/G 四个代表点，避免拥挤。
        # ==========================================================
        table_title = Text("节点 : 最短距离",
                           font_size=SIZE_TINY, color=TEXT_DIM)
        table_title.move_to(RIGHT * 2.0 + DOWN * 2.2)

        rows = ["S", "A", "B", "G"]
        dist_init = {"S": "0", "A": "∞", "B": "∞", "G": "∞"}
        row_groups = VGroup()
        dist_labels = {}
        # 表格放右侧，四行从 y=-2.7 往下排，每行高 0.58，整体落在右下空白区
        # 左格（节点名）在 x=+1.5，右格（距离值）在 x=+2.9，符合从左往右读
        for i, name in enumerate(rows):
            y = DOWN * (2.7 + i * 0.62)
            name_cell = make_cell(name, width=1.0, height=0.58, fill_color=PRIMARY,
                                  font_size=SIZE_CODE)
            name_cell.move_to(RIGHT * 1.5 + y)
            dist_cell = make_cell(dist_init[name], width=1.4, height=0.58,
                                  fill_color=HIGHLIGHT, font_size=SIZE_CODE)
            dist_cell.move_to(RIGHT * 2.9 + y)
            dist_labels[name] = dist_cell
            row_groups.add(name_cell, dist_cell)

        self.play(FadeIn(table_title, shift=DOWN * 0.2), run_time=0.5)
        self.play(FadeIn(row_groups), run_time=0.7)
        update_info_box(self, info, "Dijkstra：先记一张距离表\n起点 0，其余先记 ∞",
                        max_width=8.0)
        self.wait(2.0)

        # S 是已知最短（0），先把它「定死」——节点变绿、表里 S 高亮
        set_node_color(nodes[START], ACCENT, text_color=TEXT_MAIN, opacity=0.3)
        set_cell_color(dist_labels["S"], ACCENT, text_color=TEXT_MAIN, opacity=0.3)
        update_info_box(self, info, "每轮挑表里最小的点\n把它先【定死】，不再改",
                        max_width=8.0)
        self.wait(2.0)

        # ==========================================================
        # 6. 第二个动作：定死一个点后，顺手更新邻居（松弛）
        #    演示：S 定死后，邻居 A 记 2、C 记 5
        # ==========================================================
        # 高亮 S-A、S-C 边
        sa = edge_objs[("S", "A")]
        sc = edge_objs[("S", "C")]
        self.play(sa[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  sc[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  run_time=0.7)

        # 更新表里 A=2（从 ∞ 改成 2）；C 不在表里，用一句话说明即可
        set_cell_text(dist_labels["A"], "2", text_color=ACCENT)
        update_info_box(self, info, "定死 S 后，更新邻居：\nA 记 2，C 记 5",
                        max_width=8.0)
        self.wait(2.2)

        # ==========================================================
        # 7. 金句 + 下集悬念（清场后收尾）
        # ==========================================================
        self.play(FadeOut(info), FadeOut(table_title), FadeOut(row_groups), run_time=0.6)
        self.play(sa[0].animate.set_stroke_color("#2A3550").set_stroke_width(2),
                  sc[0].animate.set_stroke_color("#2A3550").set_stroke_width(2),
                  run_time=0.4)

        punch_panel = RoundedRectangle(width=8.2, height=1.7, corner_radius=0.25,
                                       stroke_color=ACCENT, stroke_width=1.5,
                                       fill_color=PANEL, fill_opacity=0.9)
        punch_panel.move_to(DOWN * 5.6)
        punch = Text("先记距离，挑最小定死，再更新邻居",
                     font_size=SIZE_BODY, color=ACCENT, weight=BOLD)
        punch.move_to(punch_panel.get_center() + UP * 0.28)
        next_tip = Text("下一条：一步步把整张表跑完",
                        font_size=SIZE_TINY, color=TEXT_DIM)
        next_tip.move_to(punch_panel.get_center() + DOWN * 0.45)
        self.play(FadeIn(punch_panel), FadeIn(punch, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(next_tip, shift=UP * 0.2), run_time=0.5)
        self.wait(3.0)


if __name__ == "__main__":
    print("\n---------------- start ----------------\n")

    print("\n----------------- end -----------------\n")
