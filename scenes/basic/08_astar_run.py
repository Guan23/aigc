# _*_ encoding: utf-8 _*_
# 文件: 08_astar_run
# 时间: 2026/12/14_19:30
# 作者: GuanXK

"""
最短路径系列 · 第一季 · A* 第 3 条：完整跑一遍 + 对比 Dijkstra
=====================================================================
内容方向（2026-12 新框架）：
    主推组合 = 现实场景打底 + 反常识对比做钩子 + 游戏调剂；
    人生隐喻只在系列收官偶尔点睛，本条不加鸡汤。

系列定位（第一季先冲流量，主打 Dijkstra + A*）：
    01 带权图是什么？（边有权重：距离/时间/红绿灯）
    02 贪心：每次走眼前最近的路，会踩什么坑？（局部最优陷阱）
    03 Dijkstra 第 1 条：算法核心思路
    04 Dijkstra 第 2 条：一步步推演完整过程
    05 Dijkstra 第 3 条：为什么它不会走错？
    06 A* 第 1 条：Dijkstra 的问题——盲目探索
    07 A* 第 2 条：启发式，心里有目标是什么意思
    08 A* 第 3 条：完整推演 + 对比 Dijkstra（本条，第一季收官）

本条（A* 第 3 条）只讲一件事，30~50 秒：
    钩子：上一条给了 f=g+h。那它真的会比 Dijkstra 少绕路吗？跑一遍看。
    推演：A* 每次挑 f 最小的点先处理，顺序是 S → A → B → G，
          根本不去碰下半区的 C / D / F（它们 f 高，一直排在后面）。
    对比：Dijkstra 为了找 G 把下半区 C、D、F 也翻了一遍；
          A* 心里盯着 G，直奔右上，探索范围小一大圈。
    现实类比：导航就是这样——它不是满地图试，而是优先朝目的地方向探。
    游戏调剂：新游戏怪物直奔你，老怪物满地图瞎逛，差别就在这个 h。
    结尾：第一季收官小结，留第二季钩子（Floyd：一次性算全城）。

布局（竖屏 9:16，安全区 x∈[-4,4]，y∈[-6.5,7]）：
    地图居中略上移（MAP_SHIFT=UP*0.9），节点下方挂 f 小标签；
    信息框固定底部 DOWN*5.8，标题顶部 UP*6.6；
    结尾金句面板盖住前先把 info 框整体淡出，避免叠字。

渲染命令（在 aigc/ 目录下执行）：
    低清快速预览： manim -ql --disable_caching scenes/basic/08_astar_run.py AStarRun
    高清出片：     manim -qh scenes/basic/08_astar_run.py AStarRun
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
from common.graph_data import NODE_POS, EDGES, START, GOAL, SHORTEST_PATH_TO_G

# ----------------------------------------------------------------------
# A* 演示用的 g（到 S 真实距离）/ h（到 G 估计）/ f=g+h
# h 只做观感演示，朝 G 方向偏小即可，不要求严格可采纳性证明。
# 处理顺序（每次挑 f 最小）：S(f=9) → A(f=9) → B(f=10) → G(f=12)
# C(f=13)、D(f=14)、F(f=15) f 太高，全程不被选中。
# ----------------------------------------------------------------------
G_VAL = {"S": 0, "A": 2, "C": 5, "B": 6, "D": 8, "E": 8, "F": 11, "G": 12}
H_VAL = {"S": 9, "A": 7, "C": 8, "B": 4, "D": 6, "E": 3, "F": 4, "G": 0}
F_VAL = {k: G_VAL[k] + H_VAL[k] for k in G_VAL}


class AStarRun(Scene):
    def construct(self):
        # ==========================================================
        # 0. 钩子：f=g+h 真能少绕路吗？跑一遍看
        # ==========================================================
        title = make_title("A* 完整跑一遍",
                           font_size=40, position=UP * 6.6)
        subtitle = make_subtitle("每次挑 f 最小的先走，直奔终点",
                                 position=UP * 5.6)
        self.play(FadeIn(title, shift=DOWN * 0.3), run_time=0.6)
        self.play(FadeIn(subtitle, shift=DOWN * 0.3), run_time=0.5)
        self.wait(1.2)

        info = make_info_box("f = g + h，挑 f 最小的先处理",
                             width=8.6, position=DOWN * 5.8)
        self.play(FadeIn(info), run_time=0.5)

        # ==========================================================
        # 1. 摆同一张图（居中略上移，下方留位置挂 f 标签）
        # ==========================================================
        MAP_SHIFT = UP * 0.9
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

        goal_tag = Text("终点", font_size=SIZE_TINY, color=ACCENT)
        goal_tag.next_to(nodes[GOAL], UP * 0.9, buff=0.1)
        self.play(FadeIn(goal_tag), run_time=0.4)

        # ==========================================================
        # 2. 给每个点挂 f 小标签（三行 g/h/f，挂在节点下方）
        # ==========================================================
        badges = {}
        for nm in NODE_POS:
            b = VGroup(
                Text(f"g={G_VAL[nm]}", font_size=SIZE_TINY, color=TEXT_MAIN),
                Text(f"h={H_VAL[nm]}", font_size=SIZE_TINY, color=HIGHLIGHT),
                Text(f"f={F_VAL[nm]}", font_size=SIZE_TINY, color=ACCENT, weight=BOLD),
            ).arrange(DOWN, buff=0.05)
            b.next_to(nodes[nm], DOWN * 1.15, buff=0.1)
            badges[nm] = b
            self.add(b)
        self.play(FadeIn(VGroup(*badges.values()), shift=UP * 0.2), run_time=0.8)
        self.wait(1.0)

        # ==========================================================
        # 3. A* 推演：S → A → B → G，挑 f 最小的处理
        # ==========================================================
        # 3.1 起点 S：f=9，第一个被选中
        self.play(
            nodes[START][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(5),
            run_time=0.7,
        )
        update_info_box(self, info, "S：f=9，第一个被选中，从这里出发", max_width=8.2)
        self.wait(1.8)

        # S-A 边走亮，走到 A
        sa = edge_objs[("S", "A")]
        self.play(sa[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  run_time=0.7)
        set_node_color(nodes["A"], VISITED, text_color=TEXT_MAIN, opacity=0.4)
        self.play(
            nodes["A"][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(5),
            run_time=0.6,
        )
        update_info_box(self, info, "A：f=9，和 S 并列最小，下一个走它", max_width=8.2)
        self.wait(1.8)

        # 3.2 对比：C 虽然 g=5 不远，但 h=8、f=13，先放一放
        self.play(
            nodes["C"][0].animate.set_stroke_color(WARN).set_stroke_width(4),
            run_time=0.6,
        )
        update_info_box(self, info, "C：f=13 太高，排在后面，先不碰", max_width=8.2)
        self.wait(1.8)
        self.play(
            nodes["C"][0].animate.set_stroke_color(PRIMARY).set_stroke_width(2),
            run_time=0.4,
        )

        # A-B 边走亮，走到 B
        ab = edge_objs[("A", "B")]
        self.play(ab[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  run_time=0.7)
        set_node_color(nodes["B"], VISITED, text_color=TEXT_MAIN, opacity=0.4)
        self.play(
            nodes["B"][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(5),
            run_time=0.6,
        )
        update_info_box(self, info, "B：f=10，朝终点方向，继续走", max_width=8.2)
        self.wait(1.8)

        # 3.3 B-G 直达，走到终点 G
        bg = edge_objs[("B", "G")]
        self.play(bg[0].animate.set_stroke_color(ACCENT).set_stroke_width(5),
                  run_time=0.8)
        set_node_color(nodes[GOAL], ACCENT, text_color=TEXT_MAIN, opacity=0.3)
        self.play(
            nodes[GOAL][0].animate.set_stroke_color(ACCENT).set_stroke_width(5),
            run_time=0.6,
        )
        update_info_box(self, info, "G：f=12，到达终点，路径 S-A-B-G = 12", max_width=8.2)
        self.wait(2.0)

        # 把最终最短路径整条描绿
        path_edges = [("S", "A"), ("A", "B"), ("B", "G")]
        for u, v in path_edges:
            self.play(edge_objs[(u, v)][0].animate
                      .set_stroke_color(ACCENT).set_stroke_width(6),
                      run_time=0.4)
        self.wait(1.2)

        # ==========================================================
        # 4. 对比：Dijkstra 白探的下半区，A* 根本没去
        # ==========================================================
        # 把没被选中的下半区 C / D / F 用虚线圈出，标注「没碰」
        waste = VGroup(nodes["C"][0], nodes["D"][0], nodes["F"][0])
        waste_circle = SurroundingRectangle(waste, color=WARN, buff=0.35,
                                            corner_radius=0.2, stroke_width=2)
        waste_label = Text("C / D / F：f 太高，A* 压根没去",
                           font_size=SIZE_TINY, color=WARN)
        waste_label.next_to(waste_circle, DOWN, buff=0.2)
        self.play(Create(waste_circle), FadeIn(waste_label, shift=UP * 0.2),
                  run_time=0.8)
        update_info_box(self, info, "Dijkstra 翻了下半区；A* 直奔右上", max_width=8.2)
        self.wait(2.4)

        # ==========================================================
        # 5. 游戏类比 + 第一季收官金句 + 第二季钩子
        # ==========================================================
        self.play(FadeOut(waste_circle), FadeOut(waste_label), run_time=0.5)
        update_info_box(self, info, "新怪物直奔你，老怪物满地图瞎逛，差别就在 h",
                        max_width=8.2)
        self.wait(2.0)

        # 结尾金句面板：先把 info 框整体淡出，避免叠字
        self.play(FadeOut(info), run_time=0.5)

        punch_panel = RoundedRectangle(width=8.2, height=1.7, corner_radius=0.25,
                                       stroke_color=ACCENT, stroke_width=1.5,
                                       fill_color=PANEL, fill_opacity=0.9)
        punch_panel.move_to(DOWN * 5.6)
        punch = Text("心里有目标，才不在无关的路上绕",
                     font_size=SIZE_BODY, color=ACCENT, weight=BOLD)
        punch.move_to(punch_panel.get_center() + UP * 0.28)
        next_tip = Text("下一季：Floyd，一次性算出全城所有点的距离",
                        font_size=SIZE_TINY, color=TEXT_DIM)
        next_tip.move_to(punch_panel.get_center() + DOWN * 0.45)
        self.play(FadeIn(punch_panel), FadeIn(punch, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(next_tip, shift=UP * 0.2), run_time=0.5)
        self.wait(3.0)


if __name__ == "__main__":
    print("\n-------------- start --------------\n")

    print("\n--------------- end ---------------\n")
