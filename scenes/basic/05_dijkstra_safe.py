# _*_ encoding: utf-8 _*_
# 文件: 05_dijkstra_safe.py
# 时间: 2026/12/14_18:50
# 作者: GuanXK

"""
最短路径系列 · 第一季 · Dijkstra 第 3 条：为什么它永远不会走错？
=====================================================================
内容方向（2026-12 新框架）：
    主推组合 = 现实场景打底 + 反常识对比做钩子 + 游戏调剂；
    人生隐喻只在系列收官偶尔点睛，本条不加鸡汤。

系列定位（第一季先冲流量，主打 Dijkstra + A*）：
    01 带权图是什么？（边有权重：距离/时间/红绿灯）
    02 贪心：每次走眼前最近的路，会踩什么坑？（局部最优陷阱）
    03 Dijkstra 第 1 条：算法核心思路（先记距离表、挑最小定死、更新邻居）
    04 Dijkstra 第 2 条：一步步推演完整过程
    05 Dijkstra 第 3 条：为什么它不会走错？（本条）
    06 A* 第 1 条：Dijkstra 的问题——盲目探索
    07 A* 第 2 条：启发式，心里有目标是什么意思
    08 A* 第 3 条：完整推演 + 对比 Dijkstra
    （第二季再做 Floyd 与工程细节）

本条（Dijkstra 第 3 条）只讲一件事，30~50 秒：
    钩子：导航算出来的路线，凭什么敢说「这就是最短」？它怎么知道自己没算错？
    核心不变式：每一轮挑表里【最小】的那个点定死，它的距离就再也不会变短。
    为什么？因为所有边权都是正数。假设它还能更短，那必须经过一个
    「还没定死、距离比它更小」的点绕过来；可它已经是表里最小的，
    根本不存在这样的点。矛盾，所以它不可能更短 → 可以放心定死。
    用 S→A→B 三步演示：
        1) S=0 最小，定死；邻居 A=2、C=5 记下来。
        2) 现在表里最小是 A=2。有人担心：会不会绕 C 那边更短到 A？
           但 C 已经记 5，比 2 大；边权又都是正的，从 C 再绕只会更大，
           不可能小于 2。所以 A=2 就是最终答案，放心定死。
        3) 同理 B=6 定死。一路定死到 G，每个数都不会被推翻。
    收尾：正权是前提——一旦有负权边，这个「最小不可能更短」就不成立，
          Dijkstra 会失效（留到第二季负权专题）。

布局说明（竖屏 9:16，安全区 x∈[-4,4]，y∈[-6.5,7]）：
    地图整体左移 2.4、上移 1.5（与第 2 条一致），距离表放右侧
    x≈+2.25 节点名 / x≈+3.75 距离值，首行 y=+2.2，行距 0.62，
    与地图右侧 E/F/G 节点错开，不压节点。

渲染命令（在 aigc/ 目录下执行）：
    低清快速预览： manim -ql --disable_caching scenes/basic/05_dijkstra_safe.py DijkstraSafe
    高清出片：     manim -qh scenes/basic/05_dijkstra_safe.py DijkstraSafe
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


class DijkstraSafe(Scene):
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
        # 0. 钩子：导航凭什么敢说这就是最短？
        # ==========================================================
        title = make_title("Dijkstra：凭什么不会走错？",
                           font_size=40, position=UP * 6.6)
        subtitle = make_subtitle("它怎么知道自己没算错？",
                                 position=UP * 5.6)
        self.play(FadeIn(title, shift=DOWN * 0.3), run_time=0.6)
        self.play(FadeIn(subtitle, shift=DOWN * 0.3), run_time=0.5)
        self.wait(1.2)

        # ==========================================================
        # 1. 摆同一张图（左移 2.4、上移 1.5，右侧留给距离表）
        # ==========================================================
        info = make_info_box("关键就一句话：每次挑表里最小的定死",
                             width=8.4, position=DOWN * 5.8)
        self.play(FadeIn(info), run_time=0.5)

        # 地图整体左移 2.4、上移 1.5，与第 2 条布局一致，
        # 把右侧空白让给距离表，避免压到 E/F/G 节点。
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
        # ==========================================================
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
        # 3. 第 1 步：S=0 最小，定死；记 A=2、C=5
        # ==========================================================
        self.play(
            dist_cells[START][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
            nodes[START][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(5),
            run_time=0.6,
        )
        update_info_box(self, info, "S=0 是表里最小，先定死", max_width=8.0)
        self.wait(1.4)
        self.mark_settled(dist_cells, nodes, START)

        sa = edge_objs[("S", "A")]
        sc = edge_objs[("S", "C")]
        self.play(sa[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  sc[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  run_time=0.7)
        self.set_dist(dist_cells, "A", "2", color=ACCENT)
        self.set_dist(dist_cells, "C", "5", color=ACCENT)
        update_info_box(self, info, "邻居记下来：A=2，C=5", max_width=8.0)
        self.wait(1.6)
        self.play(sa[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                  sc[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                  run_time=0.4)

        # ==========================================================
        # 4. 第 2 步（重点）：A=2 最小，凭什么它不可能更短？
        #    假设能更短，就得经过一个「还没定死、比 2 更小」的点绕过来；
        #    可现在表里没定死的最小是 C=5，比 2 大；边权又是正数，
        #    从 C 再绕只会更大，不可能小于 2。矛盾 → A=2 就是最终值。
        # ==========================================================
        self.play(
            dist_cells["A"][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
            nodes["A"][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(5),
            run_time=0.6,
        )
        update_info_box(self, info, "现在表里最小是 A=2，能放心定死吗？", max_width=8.0)
        self.wait(1.8)

        # 把候选绕行点 C 单独圈出来，展示「它已经 5，比 2 大」
        self.play(nodes["C"][0].animate.set_stroke_color(WARN).set_stroke_width(5),
                  run_time=0.6)
        update_info_box(self, info, "想更短，得经过比 2 更小的点\n可候选里最小的 C 已经是 5",
                        max_width=8.0)
        self.wait(2.2)

        # 边权为正：从 C 再走只会更大，不可能小于 2
        cd = edge_objs[("C", "D")]
        self.play(cd[0].animate.set_stroke_color(WARN).set_stroke_width(4),
                  run_time=0.6)
        update_info_box(self, info, "边权都是正数，从 5 再绕只会更大", max_width=8.0)
        self.wait(2.0)
        self.play(cd[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                  nodes["C"][0].animate.set_stroke_color(PRIMARY).set_stroke_width(2),
                  run_time=0.4)

        # 矛盾成立，A=2 定死
        self.mark_settled(dist_cells, nodes, "A")
        ab = edge_objs[("A", "B")]
        ad = edge_objs[("A", "D")]
        self.play(ab[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  ad[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  run_time=0.7)
        self.set_dist(dist_cells, "B", "6", color=ACCENT)
        self.set_dist(dist_cells, "D", "9", color=ACCENT)
        update_info_box(self, info, "A=2 定死！再记邻居 B=6，D=9", max_width=8.0)
        self.wait(1.8)
        self.play(ab[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                  ad[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                  run_time=0.4)

        # ==========================================================
        # 5. 第 3 步：同理 B=6 最小，定死；一路推到 G=12
        #    （不逐格停留，快速带过，强调「同一个道理反复成立」）
        # ==========================================================
        self.play(
            dist_cells["B"][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
            nodes["B"][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(5),
            run_time=0.6,
        )
        update_info_box(self, info, "B=6 最小，同一个道理，放心定死", max_width=8.0)
        self.wait(1.6)
        self.mark_settled(dist_cells, nodes, "B")

        bg = edge_objs[("B", "G")]
        be = edge_objs[("B", "E")]
        self.play(bg[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  be[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  run_time=0.7)
        self.set_dist(dist_cells, "G", "12", color=ACCENT)
        self.set_dist(dist_cells, "E", "8", color=ACCENT)
        update_info_box(self, info, "记 G=12，E=8；后面每轮同理", max_width=8.0)
        self.wait(1.8)
        self.play(bg[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                  be[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                  run_time=0.4)

        # 快速把其余点依次定死（D=8、E=8、F=11、G=12），不再展开推理
        for pick, val in [("C", "5"), ("D", "8"), ("E", "8"), ("F", "11"), ("G", "12")]:
            self.mark_settled(dist_cells, nodes, pick)
            self.set_dist(dist_cells, pick, val, color=ACCENT)
            self.wait(0.5)

        # 亮出最短路 S-A-B-G = 12
        good_edges = VGroup()
        for u, v in [("S", "A"), ("A", "B"), ("B", "G")]:
            e = edge_objs[(u, v)]
            self.play(e[0].animate.set_stroke_color(ACCENT).set_stroke_width(5),
                      run_time=0.4)
            good_edges.add(e[0])

        result = Text("S-A-B-G = 12，谁都推翻不了",
                      font_size=SIZE_BODY, color=ACCENT, weight=BOLD)
        result.move_to(UP * 4.6)
        self.play(FadeIn(result, shift=DOWN * 0.2), run_time=0.6)
        update_info_box(self, info, "每个定死的数都不会被推翻，所以答案可靠", max_width=8.0)
        self.wait(2.0)

        # ==========================================================
        # 6. 前提提醒：边权必须为正；有负权就失效（留钩子）
        # ==========================================================
        self.play(FadeOut(result), run_time=0.4)
        update_info_box(self, info, "前提：边权必须是正数", max_width=8.0)
        self.wait(1.6)
        update_info_box(self, info, "一旦出现负权边，这个推理就不成立", max_width=8.0)
        self.wait(1.8)

        # ==========================================================
        # 7. 金句 + 下集悬念（清场后收尾）
        # ==========================================================
        self.play(FadeOut(info), FadeOut(table_title), FadeOut(row_groups), run_time=0.6)
        self.play(good_edges.animate.set_stroke_opacity(0.0), run_time=0.5)

        punch_panel = RoundedRectangle(width=8.2, height=1.7, corner_radius=0.25,
                                       stroke_color=ACCENT, stroke_width=1.5,
                                       fill_color=PANEL, fill_opacity=0.9)
        punch_panel.move_to(DOWN * 5.6)
        punch = Text("最小的先定死，就永远不会错",
                     font_size=SIZE_BODY, color=ACCENT, weight=BOLD)
        punch.move_to(punch_panel.get_center() + UP * 0.28)
        next_tip = Text("下一条：它有个毛病——会到处瞎探索",
                        font_size=SIZE_TINY, color=TEXT_DIM)
        next_tip.move_to(punch_panel.get_center() + DOWN * 0.45)
        self.play(FadeIn(punch_panel), FadeIn(punch, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(next_tip, shift=UP * 0.2), run_time=0.5)
        self.wait(3.0)


if __name__ == "__main__":
    print("\n-------------- start --------------\n")

    print("\n--------------- end ---------------\n")
