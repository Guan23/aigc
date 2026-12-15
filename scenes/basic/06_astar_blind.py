# _*_ encoding: utf-8 _*_
# 文件: 06_astar_blind.py
# 时间: 2026/12/14_19:03
# 作者: GuanXK

"""
最短路径系列 · 第一季 · A* 第 1 条：Dijkstra 的毛病——盲目探索
=====================================================================
内容方向（2026-12 新框架）：
    主推组合 = 现实场景打底 + 反常识对比做钩子 + 游戏调剂；
    人生隐喻只在系列收官偶尔点睛，本条不加鸡汤。

系列定位（第一季先冲流量，主打 Dijkstra + A*）：
    01 带权图是什么？（边有权重：距离/时间/红绿灯）
    02 贪心：每次走眼前最近的路，会踩什么坑？（局部最优陷阱）
    03 Dijkstra 第 1 条：算法核心思路（先记距离表、挑最小定死、更新邻居）
    04 Dijkstra 第 2 条：一步步推演完整过程
    05 Dijkstra 第 3 条：为什么它不会走错？
    06 A* 第 1 条：Dijkstra 的问题——盲目探索（本条）
    07 A* 第 2 条：启发式，心里有目标是什么意思
    08 A* 第 3 条：完整推演 + 对比 Dijkstra
    （第二季再做 Floyd 与工程细节）

本条（A* 第 1 条）只讲一件事，30~50 秒：
    钩子：Dijkstra 算得又对又稳，可它有个毛病——它根本不知道终点在哪。
          它只顾着「离起点最近」，四面八方到处探，哪怕方向完全反了也照查。
    游戏调剂：老游戏里的怪物就是这样，满地图瞎逛才摸过来；
              新游戏怪物会直奔你，因为它心里惦记着目标。
    可视化：在同一张 8 节点图上，Dijkstra 从 S 出发，按 g(到起点距离)
            从小到大一圈圈铺开，连和 G 反方向的下半区 C/D/F 也一路探过去，
            探索范围一大片；而它明明只需要往右上方走到 G。
    核心矛盾：Dijkstra 的选择依据只有「到起点多远」，完全不看「离终点还多远」，
              所以会浪费大量探索在无关方向。这就是 A* 要解决的问题。
    结尾留钩：怎么让它「心里有目标」？下一条讲启发式 h。

布局（竖屏 9:16，安全区 x∈[-4,4]，y∈[-6.5,7]）：
    本条不摆距离表，整幅地图居中放大（MAP_SHIFT 不上移太多），
    重点用节点点亮颜色表现「探索一圈圈铺开」；
    信息框固定在底部 DOWN*5.8，标题在顶部 UP*6.6。

渲染命令（在 aigc/ 目录下执行）：
    低清快速预览： manim -ql --disable_caching scenes/basic/06_astar_blind.py AStarBlind
    高清出片：     manim -qh scenes/basic/06_astar_blind.py AStarBlind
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


class AStarBlind(Scene):
    # ------------------------------------------------------------------
    # 探索批次：Dijkstra 按 g(到起点距离) 从小到大依次处理的节点顺序
    # （依据 graph_data.py 中 S 到各点最短距离：S=0, A=2, C=5, B=6, D=8, E=8, F=11, G=12）
    # 分三波点亮，表现「一圈圈往外铺」，让观众看见下半区被白白探索。
    # ------------------------------------------------------------------
    # 第 1 波：S 起步，先探 A(上) 和 C(下)，上下一起走
    WAVE1 = ["S", "A", "C"]
    # 第 2 波：从 A 摸到 B、从 C 摸到 D，下半区 D 也被点亮
    WAVE2 = ["B", "D"]
    # 第 3 波：E、F、G；F 在下方，纯粹是为了铺到 G 而被顺带探索
    WAVE3 = ["E", "F", "G"]

    def construct(self):
        # ==========================================================
        # 0. 钩子：Dijkstra 又对又稳，可它不知道终点在哪
        # ==========================================================
        title = make_title("Dijkstra 的毛病：盲目探索",
                           font_size=40, position=UP * 6.6)
        subtitle = make_subtitle("算得对，但它根本不知道终点在哪",
                                 position=UP * 5.6)
        self.play(FadeIn(title, shift=DOWN * 0.3), run_time=0.6)
        self.play(FadeIn(subtitle, shift=DOWN * 0.3), run_time=0.5)
        self.wait(1.2)

        info = make_info_box("它只看「离起点多远」，不看「离终点多远」",
                             width=8.6, position=DOWN * 5.8)
        self.play(FadeIn(info), run_time=0.5)

        # ==========================================================
        # 1. 摆同一张图（整幅居中，不右侧让表，方便看探索铺开）
        # ==========================================================
        MAP_SHIFT = UP * 0.6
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

        # 给 G 加一个「终点」小标记，让观众盯着它看
        goal_tag = Text("终点", font_size=SIZE_TINY, color=ACCENT)
        goal_tag.next_to(nodes[GOAL], UP * 0.9, buff=0.1)
        self.play(FadeIn(goal_tag), run_time=0.4)

        # ==========================================================
        # 2. 第 1 波：S 起步，上下一起探（A 在上、C 在下）
        #    关键视觉：C 在下方，和 G 反方向，却被同步点亮
        # ==========================================================
        # 先高亮起点 S
        self.play(
            nodes[START][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(5),
            run_time=0.6,
        )
        update_info_box(self, info, "从 S 出发，谁离起点近就先查谁", max_width=8.2)
        self.wait(1.5)

        # S-A、S-C 两条边同时点亮，表现「上下一起铺开」
        sa = edge_objs[("S", "A")]
        sc = edge_objs[("S", "C")]
        self.play(
            sa[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
            sc[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
            run_time=0.8,
        )
        # 点亮 A、C（已访问=VISITED 蓝灰）
        for nm in ["A", "C"]:
            set_node_color(nodes[nm], VISITED, text_color=TEXT_MAIN, opacity=0.4)
            self.play(nodes[nm][0].animate.set_stroke_color(VISITED).set_stroke_width(3),
                      run_time=0.35)
        update_info_box(self, info, "A 在右上，C 在下方——它不挑方向，一起查", max_width=8.2)
        self.wait(2.0)
        self.play(sa[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                  sc[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                  run_time=0.4)

        # ==========================================================
        # 3. 第 2 波：从 A 摸到 B，从 C 摸到 D
        #    D 在下方，纯属被「离起点近」带过去，离 G 越来越偏
        # ==========================================================
        ab = edge_objs[("A", "B")]
        cd = edge_objs[("C", "D")]
        self.play(
            ab[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
            cd[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
            run_time=0.8,
        )
        for nm in ["B", "D"]:
            set_node_color(nodes[nm], VISITED, text_color=TEXT_MAIN, opacity=0.4)
            self.play(nodes[nm][0].animate.set_stroke_color(VISITED).set_stroke_width(3),
                      run_time=0.35)
        update_info_box(self, info, "下半区的 D 也被查了，其实离终点更远", max_width=8.2)
        self.wait(2.0)
        self.play(ab[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                  cd[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                  run_time=0.4)

        # ==========================================================
        # 4. 第 3 波：E、F、G；F 在下方又被绕一道才到 G
        # ==========================================================
        de = edge_objs[("D", "E")]
        df = edge_objs[("D", "F")]
        ef = edge_objs[("E", "F")]
        bg = edge_objs[("B", "G")]
        self.play(
            de[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
            df[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
            run_time=0.8,
        )
        for nm in ["E", "F"]:
            set_node_color(nodes[nm], VISITED, text_color=TEXT_MAIN, opacity=0.4)
            self.play(nodes[nm][0].animate.set_stroke_color(VISITED).set_stroke_width(3),
                      run_time=0.35)
        update_info_box(self, info, "为了找 G，下半区 F 也被翻了一遍", max_width=8.2)
        self.wait(1.8)
        self.play(de[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                  df[0].animate.set_stroke_color(GRID).set_stroke_width(2),
                  ef[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                  run_time=0.6)
        self.play(bg[0].animate.set_stroke_color(ACCENT).set_stroke_width(5),
                  run_time=0.7)
        set_node_color(nodes[GOAL], ACCENT, text_color=TEXT_MAIN, opacity=0.3)
        self.wait(1.6)

        # ==========================================================
        # 5. 点破问题：探索范围一大片，很多是无用功
        # ==========================================================
        # 把所有被盲目访问过的下半区节点用虚线圈一下，突出「白探」
        waste = VGroup(nodes["C"][0], nodes["D"][0], nodes["F"][0])
        waste_circle = SurroundingRectangle(waste, color=WARN, buff=0.35,
                                            corner_radius=0.2, stroke_width=2)
        waste_label = Text("这一片：跟终点反方向，白查",
                           font_size=SIZE_TINY, color=WARN)
        waste_label.next_to(waste_circle, DOWN, buff=0.2)
        self.play(Create(waste_circle), FadeIn(waste_label, shift=UP * 0.2),
                  run_time=0.8)
        update_info_box(self, info, "问题：它不知道终点在右上，盲目铺满整片", max_width=8.2)
        self.wait(2.4)

        # ==========================================================
        # 6. 游戏类比 + 下一条钩子
        # ==========================================================
        self.play(FadeOut(waste_circle), FadeOut(waste_label), run_time=0.5)
        update_info_box(self, info, "老游戏怪物满地图瞎逛；新怪物会直奔你", max_width=8.2)
        self.wait(2.2)

        punch_panel = RoundedRectangle(width=8.2, height=1.7, corner_radius=0.25,
                                       stroke_color=ACCENT, stroke_width=1.5,
                                       fill_color=PANEL, fill_opacity=0.9)
        punch_panel.move_to(DOWN * 5.6)
        punch = Text("缺的就是一句：终点在哪？",
                     font_size=SIZE_BODY, color=ACCENT, weight=BOLD)
        punch.move_to(punch_panel.get_center() + UP * 0.28)
        next_tip = Text("下一条：给算法装上「方向感」——启发式 h",
                        font_size=SIZE_TINY, color=TEXT_DIM)
        next_tip.move_to(punch_panel.get_center() + DOWN * 0.45)
        self.play(FadeIn(punch_panel), FadeIn(punch, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(next_tip, shift=UP * 0.2), run_time=0.5)
        self.wait(3.0)


if __name__ == "__main__":
    print("\n-------------- start --------------\n")

    print("\n--------------- end ---------------\n")
