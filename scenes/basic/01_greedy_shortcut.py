# _*_ encoding: utf-8 _*_
# 文件: 01_greedy_shortcut.py
# 时间: 2026/12/13_17:03
# 作者: GuanXK

"""
最短路径系列 · 第一季 · 第 1 条：带权图是什么？
=====================================================================
新风格（2026-12-14）：
    主推组合 = 现实场景打底 + 反常识对比做钩子 + 游戏调剂；
    人生隐喻只在系列收官偶尔点睛，本条不加鸡汤。

钩子（现实场景）：
    「为什么地图上的路不能只看长度，还要看红绿灯和限速？」
    观众每天用导航，门槛最低，不需要任何编程基础。

本条只讲一件事（30~45 秒，竖屏 9:16）：
    不讲任何算法。先把图论三个基本概念讲明白——节点、边、权重，
    并用「路程 / 红绿灯 / 限速」把权重翻译成观众懂的现实代价，
    最后抛出问题：从 S 到 G，怎么走总代价最小？留悬念给第 2 条。

共用图：8 节点 11 边，全系列（贪心 / Dijkstra / Floyd / A*）同一张，
        数据统一从 common/graph_data.py 读。

渲染命令（在 aigc/ 目录下执行）：
    低清快速预览： manim -ql --disable_caching scenes/basic/01_greedy_shortcut.py GreedyGraph
    高清出片：     manim -qh scenes/basic/01_greedy_shortcut.py GreedyGraph
"""

import os
import sys

# 三级回退定位项目根目录，保证在 PyCharm / 终端、双机环境都能 import common
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from manim import *
from common.vertical import *
from common.palette import *
from common.helpers import *
# 全系列共用的同一张图：节点坐标、边表、起终点都从这里读
from common.graph_data import NODE_POS, EDGES, START, GOAL, NODE_DRAW_ORDER


class GreedyGraph(Scene):
    def construct(self):
        # ==========================================================
        # 0. 现实钩子：为什么地图上的路不能只看长度？
        #    不提算法，用观众每天遇到的「红绿灯、限速」切入
        # ==========================================================
        hook = VGroup(
            Text("为什么导航选的路，", font_size=SIZE_SUBTITLE,
                 color=TEXT_MAIN, weight=BOLD),
            Text("往往不是最短的那条？", font_size=SIZE_SUBTITLE,
                 color=TEXT_MAIN, weight=BOLD),
        ).arrange(DOWN, buff=0.25)
        hook.move_to(UP * 4.6)
        self.play(FadeIn(hook, shift=DOWN * 0.4), run_time=0.8)
        self.wait(1.8)
        self.play(FadeOut(hook), run_time=0.5)

        # ==========================================================
        # 1. 标题 + 副标题（新风格标题：带权图是什么）
        # ==========================================================
        title = make_title("带权图：导航的一张地图", font_size=40, position=UP * 6.6)
        subtitle = make_subtitle("路不能只看长度，还要看好不好走", position=UP * 5.6)
        self.play(FadeIn(title, shift=DOWN * 0.3), run_time=0.6)
        self.play(FadeIn(subtitle, shift=DOWN * 0.3), run_time=0.5)
        self.wait(1.2)

        # ==========================================================
        # 2. 建图（数据来自 common/graph_data.py，全系列同一张图）
        # ==========================================================
        info = make_info_box("先看懂这张地图：圆圈是路口，连线是路",
                             width=8.4, position=DOWN * 5.8)
        self.play(FadeIn(info), run_time=0.5)
        self.wait(1.4)

        # 2.1 建节点：圆圈 = 节点 = 一个地点 / 路口
        update_info_box(self, info, "圆圈叫【节点】：一个地点\n比如一个路口、一个小区",
                        max_width=8.0)

        nodes = {}
        for name, p in NODE_POS.items():
            color = ACCENT if name in (START, GOAL) else PRIMARY
            n = make_graph_node(name, p, radius=0.45, fill_color=color)
            nodes[name] = n

        for name in NODE_DRAW_ORDER:
            self.play(FadeIn(nodes[name], scale=0.6), run_time=0.3)
        self.wait(2.0)

        # 2.2 建边：连线 = 边 = 一条路，数字 = 权重 = 代价
        update_info_box(self, info, "连线叫【边】：两点之间的一条路\n数字是代价，叫【权重】",
                        max_width=8.0)

        edge_objs = {}
        for u, v, w in EDGES:
            e = make_edge(nodes[u], nodes[v], weight=w)
            edge_objs[(u, v)] = e
            edge_objs[(v, u)] = e
            self.play(FadeIn(e), run_time=0.35)
        self.wait(1.2)

        # 用一句现实话点透权重：数字 = 好不好走，不是单纯的长短
        update_info_box(self, info, "权重就是代价：路程、红绿灯、限速\n数字越大，越难走、越费时间",
                        max_width=8.0)
        self.wait(2.4)

        # 2.3 标出起点 S、终点 G，抛出问题
        update_info_box(self, info, "S 是起点，G 是终点\n走哪条路，总代价最小？",
                        max_width=8.0)
        self.play(
            nodes[START][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(5),
            nodes[GOAL][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(5),
            run_time=0.8,
        )
        self.wait(2.8)

        # ==========================================================
        # 3. 收尾：清场，抛出问题 + 下集悬念（不讲任何算法结论）
        # ==========================================================
        self.play(FadeOut(info), run_time=0.6)
        question_panel = RoundedRectangle(width=8.4, height=1.9, corner_radius=0.25,
                                          stroke_color=HIGHLIGHT, stroke_width=1.5,
                                          fill_color=PANEL, fill_opacity=0.9)
        question_panel.move_to(DOWN * 5.4)
        q1 = Text("从 S 走到 G，哪条路总代价最小？",
                  font_size=SIZE_BODY, color=HIGHLIGHT, weight=BOLD)
        q1.move_to(question_panel.get_center() + UP * 0.35)
        q2 = Text("下一条：有人只挑眼前最近的，结果会怎样？",
                  font_size=SIZE_TINY, color=TEXT_DIM)
        q2.move_to(question_panel.get_center() + DOWN * 0.5)
        self.play(FadeIn(question_panel), FadeIn(q1, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(q2, shift=UP * 0.2), run_time=0.5)
        self.wait(5.0)


if __name__ == "__main__":
    print("\n-------------- start --------------\n")

    print("\n--------------- end ---------------\n")
