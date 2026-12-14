# _*_ coding: utf-8 _*_
# @Time     : 2026/12/14 17:22
# @Author   : GuanXK
# @File     : 04_dijkstra_walkthrough.py.py

"""
最短路径系列 · 第一季 · Dijkstra 第 2 条：一步步把整张表跑完
=====================================================================
内容方向（2026-12 新框架）：
    主推组合 = 现实场景打底 + 反常识对比做钩子 + 游戏调剂；
    人生隐喻只在系列收官偶尔点睛，本条不加鸡汤。

系列定位（第一季先冲流量，主打 Dijkstra + A*）：
    01 带权图是什么？（边有权重：距离/时间/红绿灯）
    02 贪心：每次走眼前最近的路，会踩什么坑？（局部最优陷阱）
    03 Dijkstra 第 1 条：算法核心思路（先记距离表、挑最小定死、更新邻居）
    04 Dijkstra 第 2 条：一步步推演完整过程（本条）
    05 Dijkstra 第 3 条：为什么它不会走错？
    06 A* 第 1 条：Dijkstra 的问题——盲目探索
    07 A* 第 2 条：启发式，心里有目标是什么意思
    08 A* 第 3 条：完整推演 + 对比 Dijkstra
    （第二季再做 Floyd 与工程细节）

本条（Dijkstra 第 2 条）只讲一件事，30~50 秒：
    上一条讲了「思路」，本条把同一张图从头跑到尾，演示完整 6 轮：
        每一轮 = 在距离表里挑当前最小的点 → 把它定死（不再改）→
                 顺手看它的邻居，能更短就更新（松弛）。
    最后 G 定死，读出 S-A-B-G = 12。

距离表（S 到各点，∞ 表示暂时不知道）：
    轮次        S   A   B   C   D   E   F   G
    初始        0   ∞   ∞   ∞   ∞   ∞   ∞   ∞
    定死 S →    0   2   ∞   5   ∞   ∞   ∞   ∞
    定死 A →    0   2   6   5   9   ∞   ∞   ∞
    定死 C →    0   2   6   5   8   ∞   ∞   ∞
    定死 B →    0   2   6   5   8   8   ∞  12
    定死 D →    0   2   6   5   8   8  14  12
    定死 E →    0   2   6   5   8   8  11  12
    （F、G 已被前面的更新覆盖，最后 G=12 定死）

布局说明（竖屏 9:16，安全区 x∈[-4,4]，y∈[-6.5,7]）：
    地图整体左移 2.4、上移 1.5；距离表放画面右侧（x≈+2.25 节点名 /
    x≈+3.75 距离值），纵向从 y=+2.2 起往下排 8 行，与地图右侧 E/F/G
    节点错开，不压节点。

渲染命令（在 aigc/ 目录下执行）：
    低清快速预览： manim -ql --disable_caching scenes/basic/04_dijkstra_walkthrough.py DijkstraWalkthrough
    高清出片：     manim -qh scenes/basic/04_dijkstra_walkthrough.py DijkstraWalkthrough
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
    SHORTEST_PATH_TO_G, SHORTEST_DIST_TO_G,
)

# 距离表节点顺序（与表格行一一对应）
TABLE_ROWS = ["S", "A", "B", "C", "D", "E", "F", "G"]


class DijkstraWalkthrough(Scene):
    # ------------------------------------------------------------------
    # 小工具：把某个节点当前的距离值写进右侧表格格子
    # ------------------------------------------------------------------
    def set_dist(self, dist_cells, name, value, color=TEXT_MAIN):
        """更新表格里某节点的距离数字；value 为字符串（含 ∞）。"""
        set_cell_text(dist_cells[name], str(value), text_color=color)

    def mark_settled(self, dist_cells, nodes, name):
        """把一个点标记为【定死】：节点变绿、表格距离格变绿。"""
        set_node_color(nodes[name], ACCENT, text_color=TEXT_MAIN, opacity=0.3)
        set_cell_color(dist_cells[name], ACCENT, text_color=TEXT_MAIN, opacity=0.3)

    def construct(self):
        # ==========================================================
        # 0. 标题 + 副标题（承接第 1 条：思路讲完，现在跑一遍）
        # ==========================================================
        title = make_title("Dijkstra：一步步跑完",
                           font_size=40, position=UP * 6.6)
        subtitle = make_subtitle("每轮挑最小的定死，再顺手更新邻居",
                                 position=UP * 5.6)
        self.play(FadeIn(title, shift=DOWN * 0.3), run_time=0.6)
        self.play(FadeIn(subtitle, shift=DOWN * 0.3), run_time=0.5)
        self.wait(1.0)

        # ==========================================================
        # 1. 摆同一张图（地图左移 2.4、上移 1.5，右侧留给距离表）
        # ==========================================================
        info = make_info_box("起点 S 记 0，其余先记 ∞",
                             width=8.4, position=DOWN * 5.8)
        self.play(FadeIn(info), run_time=0.5)

        # 地图整体左移 2.4、上移 1.5，把右侧 x>0.2 的空白让给距离表，
        # 避免表格压到 E(2.0)、F(2.0)、G(3.6) 节点。
        MAP_SHIFT = LEFT * 2.4 + UP * 1.5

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
        self.wait(0.8)

        # ==========================================================
        # 2. 右侧距离表：8 行，左格节点名、右格距离值
        #    节点名列 x=+2.25，距离值列 x=+3.75，首行 y=+2.2，行距 0.62
        # ==========================================================
        # 表格放右侧独立空白列（地图已左移，x≈+2.2/+3.7 处无节点），
        # 首行 y=+2.2，行距 0.62，8 行向下排，不压节点。
        table_title = Text("节点 : 最短距离",
                           font_size=SIZE_TINY, color=TEXT_DIM)
        table_title.move_to(RIGHT * 2.95 + UP * 2.75)

        dist_cells = {}
        row_groups = VGroup()
        for i, name in enumerate(TABLE_ROWS):
            y = UP * (2.2 - i * 0.62)
            name_cell = make_cell(name, width=0.95, height=0.56,
                                  fill_color=PRIMARY, font_size=SIZE_CODE)
            name_cell.move_to(RIGHT * 2.25 + y)
            init_val = "0" if name == START else "∞"
            dist_cell = make_cell(init_val, width=1.45, height=0.56,
                                  fill_color=HIGHLIGHT, font_size=SIZE_CODE)
            dist_cell.move_to(RIGHT * 3.75 + y)
            dist_cells[name] = dist_cell
            row_groups.add(name_cell, dist_cell)

        self.play(FadeIn(table_title, shift=DOWN * 0.2), run_time=0.5)
        self.play(FadeIn(row_groups), run_time=0.7)
        self.wait(1.4)

        # ==========================================================
        # 3. 第 1 轮：挑最小 S(0)，定死；松弛邻居 A=2、C=5
        # ==========================================================
        # 高亮当前要挑的 S（表里 + 节点）
        self.play(
            dist_cells[START][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
            nodes[START][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(5),
            run_time=0.6,
        )
        update_info_box(self, info, "第1轮：挑最小的 S(0)，先定死", max_width=8.0)
        self.wait(1.4)

        self.mark_settled(dist_cells, nodes, START)

        # 松弛 S 的邻居：A=2，C=5
        sa = edge_objs[("S", "A")]
        sc = edge_objs[("S", "C")]
        self.play(sa[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  sc[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  run_time=0.7)
        self.set_dist(dist_cells, "A", "2", color=ACCENT)
        self.set_dist(dist_cells, "C", "5", color=ACCENT)
        update_info_box(self, info, "看邻居：A 记 2，C 记 5", max_width=8.0)
        self.wait(1.8)
        self.play(sa[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                  sc[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                  run_time=0.4)

        # ==========================================================
        # 4. 第 2 轮：挑最小 A(2)，定死；松弛邻居 B=6、D=9
        # ==========================================================
        self.play(
            dist_cells["A"][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
            nodes["A"][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(5),
            run_time=0.6,
        )
        update_info_box(self, info, "第2轮：表里最小是 A(2)，定死", max_width=8.0)
        self.wait(1.4)
        self.mark_settled(dist_cells, nodes, "A")

        ab = edge_objs[("A", "B")]
        ad = edge_objs[("A", "D")]
        self.play(ab[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  ad[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  run_time=0.7)
        self.set_dist(dist_cells, "B", "6", color=ACCENT)
        self.set_dist(dist_cells, "D", "9", color=ACCENT)
        update_info_box(self, info, "看邻居：B 记 6，D 记 9", max_width=8.0)
        self.wait(1.8)
        self.play(ab[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                  ad[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                  run_time=0.4)

        # ==========================================================
        # 5. 第 3 轮：挑最小 C(5)，定死；松弛邻居 D，9 → 8（更短）
        # ==========================================================
        self.play(
            dist_cells["C"][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
            nodes["C"][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(5),
            run_time=0.6,
        )
        update_info_box(self, info, "第3轮：表里最小是 C(5)，定死", max_width=8.0)
        self.wait(1.4)
        self.mark_settled(dist_cells, nodes, "C")

        cd = edge_objs[("C", "D")]
        self.play(cd[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  run_time=0.6)
        self.set_dist(dist_cells, "D", "8", color=ACCENT)
        update_info_box(self, info, "C-D 只要 3，D 从 9 更新成 8", max_width=8.0)
        self.wait(1.8)
        self.play(cd[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                  run_time=0.4)

        # ==========================================================
        # 6. 第 4 轮：挑最小 B(6)，定死；松弛 E=8、G=12
        # ==========================================================
        self.play(
            dist_cells["B"][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
            nodes["B"][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(5),
            run_time=0.6,
        )
        update_info_box(self, info, "第4轮：表里最小是 B(6)，定死", max_width=8.0)
        self.wait(1.4)
        self.mark_settled(dist_cells, nodes, "B")

        be = edge_objs[("B", "E")]
        bg = edge_objs[("B", "G")]
        self.play(be[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  bg[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  run_time=0.7)
        self.set_dist(dist_cells, "E", "8", color=ACCENT)
        self.set_dist(dist_cells, "G", "12", color=ACCENT)
        update_info_box(self, info, "看邻居：E 记 8，G 记 12", max_width=8.0)
        self.wait(1.8)
        self.play(be[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                  bg[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                  run_time=0.4)

        # ==========================================================
        # 7. 第 5、6 轮：D(8)、E(8) 依次定死，E 把 F 更新成 11
        #    （这两轮是「继续补全」，讲清楚但不逐格停留太久）
        # ==========================================================
        for pick, settle_note in [
            ("D", "第5轮：D(8) 定死，D-F=14 不如现在，不改"),
            ("E", "第6轮：E(8) 定死，E-F=3，F 更新成 11"),
        ]:
            self.play(
                dist_cells[pick][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                nodes[pick][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(5),
                run_time=0.5,
            )
            update_info_box(self, info, settle_note, max_width=8.0)
            self.wait(1.3)
            self.mark_settled(dist_cells, nodes, pick)
            if pick == "E":
                ef = edge_objs[("E", "F")]
                self.play(ef[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                          run_time=0.5)
                self.set_dist(dist_cells, "F", "11", color=ACCENT)
                self.wait(1.5)
                self.play(ef[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                          run_time=0.4)

        # ==========================================================
        # 8. G 已记 12，定死；亮出最短路 S-A-B-G = 12
        # ==========================================================
        self.play(
            dist_cells[GOAL][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
            nodes[GOAL][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(5),
            run_time=0.6,
        )
        update_info_box(self, info, "G 记 12，定死，答案出来了", max_width=8.0)
        self.wait(1.6)
        self.mark_settled(dist_cells, nodes, GOAL)

        # 沿最短路把边点亮（绿）
        good_edges = VGroup()
        for u, v in [("S", "A"), ("A", "B"), ("B", "G")]:
            e = edge_objs[(u, v)]
            self.play(e[0].animate.set_stroke_color(ACCENT).set_stroke_width(5),
                      run_time=0.45)
            good_edges.add(e[0])

        result = Text("S-A-B-G = 12", font_size=SIZE_BODY,
                      color=ACCENT, weight=BOLD)
        result.move_to(UP * 4.6)
        self.play(FadeIn(result, shift=DOWN * 0.2), run_time=0.6)
        update_info_box(self, info, "每一步都允许回头比较，所以不会绕远", max_width=8.0)
        self.wait(2.2)

        # ==========================================================
        # 9. 金句 + 下集悬念（清场后收尾）
        # ==========================================================
        self.play(FadeOut(info), FadeOut(table_title), FadeOut(row_groups),
                  FadeOut(result), run_time=0.6)
        self.play(good_edges.animate.set_stroke_opacity(0.0), run_time=0.5)

        punch_panel = RoundedRectangle(width=8.2, height=1.7, corner_radius=0.25,
                                       stroke_color=ACCENT, stroke_width=1.5,
                                       fill_color=PANEL, fill_opacity=0.9)
        punch_panel.move_to(DOWN * 5.6)
        punch = Text("记距离、挑最小、定死、再更新",
                     font_size=SIZE_BODY, color=ACCENT, weight=BOLD)
        punch.move_to(punch_panel.get_center() + UP * 0.28)
        next_tip = Text("下一条：它为什么永远不会走错？",
                        font_size=SIZE_TINY, color=TEXT_DIM)
        next_tip.move_to(punch_panel.get_center() + DOWN * 0.45)
        self.play(FadeIn(punch_panel), FadeIn(punch, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(next_tip, shift=UP * 0.2), run_time=0.5)
        self.wait(3.0)


if __name__ == "__main__":
    print("\n---------------- start ----------------\n")

    print("\n----------------- end -----------------\n")
