# _*_ encoding: utf-8 _*_
# 文件: 01_greedy_shortcut.py
# 时间: 2026/12/13_17:03
# 作者: GuanXK

"""
最短路径系列 · 第 1 条（上）：先认识这张图【节点 / 边 / 权重】
=====================================================================
拆分说明：原"贪心"一条讲太长，拆成两条：
    01（本文件）：只建图，科普 节点 / 边 / 权重，抛出"怎么找最短路径"的问题，留悬念。
    02（02_greedy_choice.py）：贪心每次挑眼前最近，结果却绕了远路，局部最优≠全局最优。

本条目标：30~40 秒（竖屏 9:16），不讲任何算法，先把图论的三个基本概念讲明白，
让小白先看懂"一张地图长什么样"，再进入后面的算法。

剧情：
    钩子（生活话）→ 标题 → 逐个建节点（圆圈=节点）→ 逐条建边（连线=边，数字=权重）
    → 标出起点 S、终点 G → 抛出问题：从 S 到 G，哪条路总代价最小？留悬念。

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


class GreedyGraph(Scene):
    def construct(self):
        # ==========================================================
        # 0. 钩子：一句生活话，不提算法，引出"找路"这件事
        # ==========================================================
        hook = VGroup(
            Text("从一个地方到另一个地方，", font_size=SIZE_SUBTITLE,
                 color=TEXT_MAIN, weight=BOLD),
            Text("哪条路最近？这就是最短路径问题", font_size=SIZE_SUBTITLE,
                 color=TEXT_MAIN, weight=BOLD),
        ).arrange(DOWN, buff=0.25)
        hook.move_to(UP * 4.6)
        self.play(FadeIn(hook, shift=DOWN * 0.4), run_time=0.8)
        self.wait(1.8)
        self.play(FadeOut(hook), run_time=0.5)

        # ==========================================================
        # 1. 标题 + 副标题
        # ==========================================================
        title = make_title("认识这张图：找最短路径的地图", font_size=42, position=UP * 6.6)
        subtitle = make_subtitle("先看懂节点、边和权重，再谈怎么找路", position=UP * 5.6)
        self.play(FadeIn(title, shift=DOWN * 0.3), run_time=0.6)
        self.play(FadeIn(subtitle, shift=DOWN * 0.3), run_time=0.5)
        self.wait(1.6)

        # ==========================================================
        # 2. 建图：S 在左，G 在右，两条岔路
        #    竖屏空间窄，用上下两条支路，中间是起点/终点
        #    S(-3.2, 0)  G(3.2, 0)
        #    上路：S -> A(-1.2, 2.6) -> B(1.2, 2.6) -> G，权 1/4/5
        #    下路：S -> C(-1.2, -2.6) -> G，权 3/2
        # ==========================================================
        pos = {
            "S": np.array([-3.2, 0.0, 0]),
            "A": np.array([-1.2, 2.6, 0]),
            "B": np.array([1.2, 2.6, 0]),
            "C": np.array([-1.2, -2.6, 0]),
            "G": np.array([3.2, 0.0, 0]),
        }
        # 边：(u, v, 权)
        edges = [
            ("S", "A", 1),
            ("A", "B", 4),
            ("B", "G", 5),
            ("S", "C", 3),
            ("C", "G", 2),
        ]

        # 底部信息框（贯穿全片的说明条）
        info = make_info_box("先认识这张图：圆圈是节点，连线是边",
                             width=8.4, position=DOWN * 5.8)
        self.play(FadeIn(info), run_time=0.5)
        self.wait(2.6)

        # ==========================================================
        # 2.1 建节点：说明"圆圈 = 节点"
        #     节点代表一个地点（城市 / 路口 / 房间），是路线上的一个个落脚点
        # ==========================================================
        # 注意：中文无空格，update_info_box 不会按词折行，长句必须自己用 \n 拆两行
        update_info_box(self, info, "圆圈叫【节点】：一个地点\n比如一座城市、一个路口",
                        max_width=8.0)

        nodes = {}
        # 先创建全部节点对象，再逐个淡入，便于统一控制节奏
        for name, p in pos.items():
            color = ACCENT if name in ("S", "G") else PRIMARY
            n = make_graph_node(name, p, radius=0.5, fill_color=color)
            nodes[name] = n

        # 逐个节点出现，让观众看清"每个圆圈都是一个点"
        for name, n in nodes.items():
            self.play(FadeIn(n, scale=0.6), run_time=0.35)
        self.wait(2.0)

        # ==========================================================
        # 2.2 建边：说明"连线 = 边，边上的数字 = 权重 = 路径代价"
        #     边代表两个点之间的一条路，数字表示走这条路要花的代价
        #     （路程 / 时间 / 花费），权重越大越难走
        # ==========================================================
        update_info_box(self, info, "连线叫【边】：两点之间的一条路\n边上数字是代价，叫【权重】",
                        max_width=8.0)

        edge_objs = {}
        for u, v, w in edges:
            e = make_edge(nodes[u], nodes[v], weight=w)
            edge_objs[(u, v)] = e
            edge_objs[(v, u)] = e
            # 逐条边淡入，边的数字（权重）随边一起出现
            self.play(FadeIn(e), run_time=0.45)
        self.wait(2.6)

        # ==========================================================
        # 2.3 标出起点 S、终点 G，抛出问题
        # ==========================================================
        update_info_box(self, info, "S 是起点，G 是终点\n问：走哪条路，总代价最小？",
                        max_width=8.0)
        # 给 S、G 加一圈高亮，提醒这是起终点
        self.play(
            nodes["S"][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(5),
            nodes["G"][0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(5),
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
        self.wait(1.4)
        self.play(FadeIn(q2, shift=UP * 0.2), run_time=0.5)
        self.wait(3.0)


if __name__ == "__main__":
    print("\n-------------- start --------------\n")

    print("\n--------------- end ---------------\n")
