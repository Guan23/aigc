# _*_ encoding: utf-8 _*_
# 文件: 07_astar_heuristic.py
# 时间: 2026/12/14_19:22
# 作者: GuanXK

"""
最短路径系列 · 第一季 · A* 第 2 条：启发式 h——心里有目标是什么意思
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
    07 A* 第 2 条：启发式，心里有目标是什么意思（本条）
    08 A* 第 3 条：完整推演 + 对比 Dijkstra
    （第二季再做 Floyd 与工程细节）

本条（A* 第 2 条）只讲一件事，30~50 秒：
    钩子：上一条说 Dijkstra 不知道终点在哪。那怎么给它装个「方向感」？
          答案是给每个点估一个 h：从这里到终点 G 大概还有多远。
    核心公式：f = g + h
        g = 已经走了多远（到起点的真实距离，Dijkstra 一直在算的那个）
        h = 离终点还有多远（一个估计值，不需要精确，只要「往终点方向偏小」）
        f = 综合评分：既别白跑路，又别背道而驰
    现实类比：你出门找路，g 是已经走的里程，h 是看地图估的「到目的地还有多远」；
              你会优先走「已走不多 + 离目标不远」的方向，而不是只看脚下一步。
    可视化：在同一张图上给每个点挂 g / h / f 三个小标签；
            重点对比 C（g=5 但 h 大、f 高）和 A（g=2、h 小、f 低），
            说明 A* 会先挑 f 最小的，于是优先往 G 的方向走，不再瞎探下半区。
    注意：本条只讲 h 是什么、f=g+h 怎么来，不跑完整推演（留给第 3 条）。

布局（竖屏 9:16，安全区 x∈[-4,4]，y∈[-6.5,7]）：
    地图居中略上移，节点下方挂 g/h/f 小标签；
    公式 f = g + h 单独放一块面板在地图下方；
    信息框固定底部 DOWN*5.8，标题顶部 UP*6.6。

渲染命令（在 aigc/ 目录下执行）：
    低清快速预览： manim -ql --disable_caching scenes/basic/07_astar_heuristic.py AStarHeuristic
    高清出片：     manim -qh scenes/basic/07_astar_heuristic.py AStarHeuristic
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
from common.graph_data import NODE_POS, EDGES, START, GOAL

# ----------------------------------------------------------------------
# 每个点的 g（到 S 的真实最短距离，来自 graph_data）与 h（到 G 的直线估计）
# h 用「横向格数 × 2 + 纵向差距」粗估，只要朝 G 方向偏小、不高估即可，
# 这里只做演示观感，不要求严格可采纳性证明。
#   g: S=0 A=2 C=5 B=6 D=8 E=8 F=11 G=12
#   h: 离 G 的粗略距离估计（越靠近 G 越小，G 自己 = 0）
# f = g + h
# ----------------------------------------------------------------------
G_VAL = {"S": 0, "A": 2, "C": 5, "B": 6, "D": 8, "E": 8, "F": 11, "G": 12}
H_VAL = {"S": 9, "A": 7, "C": 8, "B": 4, "D": 6, "E": 3, "F": 4, "G": 0}
F_VAL = {k: G_VAL[k] + H_VAL[k] for k in G_VAL}


class AStarHeuristic(Scene):
    def construct(self):
        # ==========================================================
        # 0. 钩子：怎么给算法装个方向感
        # ==========================================================
        title = make_title("启发式 h：心里有目标",
                           font_size=40, position=UP * 6.6)
        subtitle = make_subtitle("给每个点估一句：离终点还有多远",
                                 position=UP * 5.6)
        self.play(FadeIn(title, shift=DOWN * 0.3), run_time=0.6)
        self.play(FadeIn(subtitle, shift=DOWN * 0.3), run_time=0.5)
        self.wait(1.2)

        info = make_info_box("Dijkstra 只看 g；A* 再加一个 h",
                             width=8.6, position=DOWN * 5.8)
        self.play(FadeIn(info), run_time=0.5)

        # ==========================================================
        # 1. 摆同一张图（居中略上移，下方留位置挂标签和公式）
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
        # 2. 公式面板：f = g + h
        # ==========================================================
        # 公式面板下移到更靠下，避免和下半区 C/D/F 的 g/h/f 标签重叠
        formula_panel = RoundedRectangle(width=7.6, height=1.5, corner_radius=0.2,
                                         stroke_color=PRIMARY, stroke_width=1.5,
                                         fill_color=PANEL, fill_opacity=0.9)
        formula_panel.move_to(DOWN * 4.2)
        f_formula = Text("f = g + h", font_size=40, color=TEXT_FORMULA, weight=BOLD)
        f_formula.move_to(formula_panel.get_center() + UP * 0.32)
        g_note = Text("g 已走多远  +  h 离终点多远(估)",
                      font_size=SIZE_TINY, color=TEXT_DIM)
        g_note.move_to(formula_panel.get_center() + DOWN * 0.38)
        self.play(FadeIn(formula_panel), FadeIn(f_formula, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(g_note, shift=UP * 0.2), run_time=0.5)
        self.wait(1.6)

        # ==========================================================
        # 3. 给每个点挂 g / h / f 小标签（三行小字，挂在节点下方）
        # ==========================================================
        badges = {}
        # 先只给 S、A、C 三个点挂，作为对比主角，其余点后面再补
        for nm in ["S", "A", "C"]:
            b = VGroup(
                Text(f"g={G_VAL[nm]}", font_size=SIZE_TINY, color=TEXT_MAIN),
                Text(f"h={H_VAL[nm]}", font_size=SIZE_TINY, color=HIGHLIGHT),
                Text(f"f={F_VAL[nm]}", font_size=SIZE_TINY, color=ACCENT, weight=BOLD),
            ).arrange(DOWN, buff=0.05)
            b.next_to(nodes[nm], DOWN * 1.15, buff=0.1)
            badges[nm] = b
            self.play(FadeIn(b, shift=UP * 0.1), run_time=0.4)
        self.wait(1.0)

        # ==========================================================
        # 4. 对比 A 和 C：g 都不算大，但 h 决定 f
        #    A：g=2, h=7, f=9（朝终点方向）
        #    C：g=5, h=8, f=13（背向终点，f 更高）
        # ==========================================================
        update_info_box(self, info, "g 是真实走过的，h 是看终点估的", max_width=8.2)
        self.wait(1.8)

        # 高亮 A：f=9 低，优先走它
        self.play(
            nodes["A"][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(5),
            badges["A"].animate.set_opacity(1),
            run_time=0.7,
        )
        update_info_box(self, info, "A：g=2 已走不多，h=7 离终点不远，f=9", max_width=8.2)
        self.wait(2.0)

        # 高亮 C：f=13 高，先放一放
        self.play(
            nodes["A"][0].animate.set_stroke_color(PRIMARY).set_stroke_width(2),
            nodes["C"][0].animate.set_stroke_color(WARN).set_stroke_width(5),
            run_time=0.7,
        )
        update_info_box(self, info, "C：g=5 还行，但 h=8 离终点远，f=13", max_width=8.2)
        self.wait(2.0)

        # 画一条从 A 指向 G 方向的虚线箭头，表现「心里朝着终点」
        aim_arrow = DashedLine(
            nodes["A"].get_center(),
            nodes["G"].get_center(),
            color=ACCENT, stroke_width=2, dash_length=0.18,
        )
        self.play(Create(aim_arrow), run_time=0.8)
        update_info_box(self, info, "h 就是这股「朝终点看」的方向感", max_width=8.2)
        self.wait(2.2)

        # ==========================================================
        # 5. 补挂其余点的标签，让观众看到整张图都有 f 评分
        # ==========================================================
        self.play(FadeOut(aim_arrow), run_time=0.4)
        self.play(
            nodes["C"][0].animate.set_stroke_color(PRIMARY).set_stroke_width(2),
            run_time=0.4,
        )
        for nm in ["B", "D", "E", "F", "G"]:
            b = VGroup(
                Text(f"g={G_VAL[nm]}", font_size=SIZE_TINY, color=TEXT_MAIN),
                Text(f"h={H_VAL[nm]}", font_size=SIZE_TINY, color=HIGHLIGHT),
                Text(f"f={F_VAL[nm]}", font_size=SIZE_TINY, color=ACCENT, weight=BOLD),
            ).arrange(DOWN, buff=0.05)
            b.next_to(nodes[nm], DOWN * 1.15, buff=0.1)
            badges[nm] = b
            self.play(FadeIn(b, shift=UP * 0.1), run_time=0.3)
        update_info_box(self, info, "每个点都有 f，每次挑 f 最小的先走", max_width=8.2)
        self.wait(2.2)

        # ==========================================================
        # 6. 金句 + 下一条钩子
        # ==========================================================
        # 先把底部信息框整体淡出，避免金句面板盖上时旧文字叠字
        self.play(FadeOut(info), run_time=0.5)
        self.play(FadeOut(formula_panel), FadeOut(f_formula), FadeOut(g_note), run_time=0.5)

        punch_panel = RoundedRectangle(width=8.2, height=1.7, corner_radius=0.25,
                                       stroke_color=ACCENT, stroke_width=1.5,
                                       fill_color=PANEL, fill_opacity=0.9)
        punch_panel.move_to(DOWN * 5.6)
        punch = Text("不只看走了多远，还看离目标多远",
                     font_size=SIZE_BODY, color=ACCENT, weight=BOLD)
        punch.move_to(punch_panel.get_center() + UP * 0.28)
        next_tip = Text("下一条：用 f=g+h 完整跑一遍，对比 Dijkstra",
                        font_size=SIZE_TINY, color=TEXT_DIM)
        next_tip.move_to(punch_panel.get_center() + DOWN * 0.45)
        self.play(FadeIn(punch_panel), FadeIn(punch, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(next_tip, shift=UP * 0.2), run_time=0.5)
        self.wait(3.0)


if __name__ == "__main__":
    print("\n-------------- start --------------\n")

    print("\n--------------- end ---------------\n")
