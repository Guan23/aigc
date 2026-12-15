# _*_ coding: utf-8 _*_
# @Time     : 2026/12/14 09:26
# @Author   : GuanXK
# @File     : 02_greedy_choice.py.py

"""
最短路径系列 · 第一季 · 第 2 条：贪心算法
=====================================================================
新风格（2026-12-14）：
    主推组合 = 现实场景打底 + 反常识对比做钩子 + 游戏调剂；
    人生隐喻只在系列收官偶尔点睛，本条不加鸡汤。

钩子（反常识对比，完播率最强）：
    「每次先去最近的点，为什么最后反而最远？」
    观众直觉以为"走最近的一步最聪明"，本条用翻车现场打这个直觉。

本条只讲一件事（30~45 秒，竖屏 9:16）：
    "每一步都选当下最近的，不等于最后总路程最短。"

共用图：8 节点 11 边，全系列同一张（common/graph_data.py）。
    贪心路线：S -> A(2) -> B(4) -> E(2) -> F(3) -> G(4)，合计 15；
    真实最短路：S -> A -> B -> G，合计 12。

渲染命令（在 aigc/ 目录下执行）：
    低清快速预览： manim -ql --disable_caching scenes/basic/02_greedy_choice.py GreedyChoice
    高清出片：     manim -qh scenes/basic/02_greedy_choice.py GreedyChoice
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from manim import *
from common.vertical import *
from common.palette import *
from common.helpers import *
from common.graph_data import (
    NODE_POS, EDGES, START, GOAL,
    GREEDY_ROUTE, GREEDY_DIST,
    SHORTEST_PATH_TO_G, SHORTEST_DIST_TO_G,
)


class GreedyChoice(Scene):
    def construct(self):
        # ==========================================================
        # 0. 反常识钩子：每次先去最近的，为什么反而最远？
        # ==========================================================
        hook = VGroup(
            Text("每次先去最近的点，", font_size=SIZE_SUBTITLE,
                 color=TEXT_MAIN, weight=BOLD),
            Text("为什么最后反而更远？", font_size=SIZE_SUBTITLE,
                 color=WARN, weight=BOLD),
        ).arrange(DOWN, buff=0.25)
        hook.move_to(UP * 4.6)
        self.play(FadeIn(hook, shift=DOWN * 0.4), run_time=0.8)
        self.wait(2.7)
        self.play(FadeOut(hook), run_time=0.5)

        # ==========================================================
        # 1. 标题 + 副标题
        # ==========================================================
        title = make_title("贪心：只挑眼前最近的", font_size=44, position=UP * 6.6)
        subtitle = make_subtitle("每一步都占便宜，最后却未必最短", position=UP * 5.6)
        self.play(FadeIn(title, shift=DOWN * 0.3), run_time=0.6)
        self.play(FadeIn(subtitle, shift=DOWN * 0.3), run_time=0.5)
        self.wait(2.0)

        # ==========================================================
        # 2. 承接上一条：直接把地图重新摆出来
        # ==========================================================
        info = make_info_box("S 是起点，G 是终点，你会怎么走？",
                             width=8.4, position=DOWN * 5.8)
        self.play(FadeIn(info), run_time=0.5)

        nodes = {}
        for name, p in NODE_POS.items():
            color = ACCENT if name in (START, GOAL) else PRIMARY
            n = make_graph_node(name, p, radius=0.45, fill_color=color)
            nodes[name] = n
            self.add(n)

        edge_objs = {}
        for u, v, w in EDGES:
            e = make_edge(nodes[u], nodes[v], weight=w)
            edge_objs[(u, v)] = e
            edge_objs[(v, u)] = e
            self.add(e)
        self.wait(2.7)

        # ==========================================================
        # 3. 贪心每步挑当前邻边里权重最小的
        #    S -> A(2) -> B(4) -> E(2) -> F(3) -> G(4)
        # ==========================================================
        update_info_box(self, info, "贪心只看眼前：S 旁边\n去 A 要 2m，去 C 要 5m",
                        max_width=8.0)
        self.wait(2.8)
        update_info_box(self, info, "因此选择最近的 A",
                        max_width=8.0)

        set_node_color(nodes["A"], VISITED, text_color=TEXT_MAIN, opacity=0.3)
        ea = edge_objs[("S", "A")]
        self.play(ea[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  run_time=0.6)
        self.wait(2.0)

        # A -> B（权 4）
        update_info_box(self, info, "到 A 后，去 B 要 4m，去 D 要 7m",
                        max_width=8.0)
        self.wait(2.8)
        update_info_box(self, info, "因此选择最近的 B",
                        max_width=8.0)
        eb = edge_objs[("A", "B")]
        self.play(eb[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  run_time=0.55)
        set_node_color(nodes["B"], VISITED, text_color=TEXT_MAIN, opacity=0.3)
        self.wait(2.0)

        update_info_box(self, info, "依次类推，每次只选眼前最近的路",
                        max_width=8.0)
        self.wait(1.0)

        # B -> E（权 2，眼前最小，其实是陷阱）
        be = edge_objs[("B", "E")]
        self.play(be[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  run_time=0.55)
        set_node_color(nodes["E"], VISITED, text_color=TEXT_MAIN, opacity=0.3)
        # update_info_box(self, info, "又挑了最近的 E", max_width=8.0)
        self.wait(1.0)

        # E -> F（权 3）
        ef = edge_objs[("E", "F")]
        self.play(ef[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  run_time=0.55)
        set_node_color(nodes["F"], VISITED, text_color=TEXT_MAIN, opacity=0.3)
        # update_info_box(self, info, "到 E 后，去 F 最近，只要3m", max_width=8.0)
        self.wait(1.0)

        # F -> G（权 4）
        fg = edge_objs[("F", "G")]
        self.play(fg[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  run_time=0.55)
        # update_info_box(self, info, "再走 4m 到 G，一共 2+4+2+3+4 = 15m",
        #                 max_width=8.0)
        self.wait(1.0)

        bad_path = VGroup(ea[0], eb[0], be[0], ef[0], fg[0])
        total_bad = Text("贪心路线总代价 : 2+4+2+3+4 = 15m", font_size=SIZE_BODY,
                         color=WARN, weight=BOLD)
        total_bad.move_to(UP * 4.2)
        self.play(FadeIn(total_bad, shift=DOWN * 0.2), run_time=0.6)
        self.wait(2.0)

        # ==========================================================
        # 4. 对比：真实最短路 S -> A -> B -> G，只要 12
        # ==========================================================
        self.play(bad_path.animate.set_stroke_opacity(0.25), run_time=0.5)

        bg = edge_objs[("B", "G")]
        self.play(bg[0].animate.set_stroke_color(ACCENT).set_stroke_width(4),
                  run_time=0.6)
        update_info_box(self, info, "其实 B 直接到 G 只要 6m",
                        max_width=8.0)
        self.wait(2.0)

        total_good = Text("真正最短总代价 : 2+4+6 = 12m", font_size=SIZE_BODY,
                          color=ACCENT, weight=BOLD)
        total_good.move_to(DOWN * 3.6)
        self.play(FadeIn(total_good, shift=UP * 0.2), run_time=0.6)
        self.wait(2.5)

        # ==========================================================
        # 5. 金句收尾 + 下集悬念
        # ==========================================================
        self.play(FadeOut(total_bad), FadeOut(total_good),
                  FadeOut(info), run_time=0.6)
        punch_panel = RoundedRectangle(width=8.2, height=1.6, corner_radius=0.25,
                                       stroke_color=ACCENT, stroke_width=1.5,
                                       fill_color=PANEL, fill_opacity=0.9)
        punch_panel.move_to(DOWN * 5.6)
        punch = Text("局部最优，不等于全局最优",
                     font_size=SIZE_BODY, color=ACCENT, weight=BOLD)
        punch.move_to(punch_panel.get_center() + UP * 0.25)
        next_tip = Text("下一条：导航是怎么保证不迷路的？",
                        font_size=SIZE_TINY, color=TEXT_DIM)
        next_tip.move_to(punch_panel.get_center() + DOWN * 0.45)
        self.play(FadeIn(punch_panel), FadeIn(punch, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(next_tip, shift=UP * 0.2), run_time=0.5)
        self.wait(3.0)


if __name__ == "__main__":
    print("\n---------------- start ----------------\n")

    print("\n----------------- end -----------------\n")
