# _*_ coding: utf-8 _*_
# @Time     : 2026/12/15 17:21
# @Author   : GuanXK
# @File     : ep01_greedy_weighted.py.py

"""
scenes/basic/ep01_greedy.py
EP01：带权图 + 贪心算法【横屏中长视频 16:9】
主题：外卖骑手贪心派单陷阱
钩子：外卖骑手每次优先接离自己最近的点位，一定总耗时最短吗？
说明：权重 = 通行耗时，单位【分钟】；节奏放缓、留白充足，面向小白
复用：graph_data.py、horizontal.py、palette.py
ManimCE 0.19.1
渲染命令：
manim -ql --disable_caching scenes/basic/ep01_greedy.py Ep01Greedy
manim -qh scenes/basic/ep01_greedy.py Ep01Greedy
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from manim import *
from common.horizontal import *
from common.graph_data import NODE_POS, EDGE_LIST, get_node_pos, GREEDY_PATH, OPTIMAL_PATH, GREEDY_COST, OPTIMAL_COST
from common.palette import *


class Ep01Greedy(Scene):
    def construct(self):
        # ========= 标题与开场钩子 =========
        title = make_title("最短路径 EP01：贪心算法｜骑手派单陷阱", position=UP * 3.6)
        subtitle = make_subtitle("每次挑眼前最近的，不一定总耗时最短", position=UP * 3.0)
        self.play(FadeIn(title, shift=DOWN * 0.2), run_time=0.7)
        self.play(FadeIn(subtitle, shift=DOWN * 0.2), run_time=0.6)
        self.wait(2.0)

        info_box = make_info_box("外卖员每次优先去最近的点位，最后跑的总时间一定最短吗？", width=10.0, height=1.0,
                                 position=DOWN * 3.4, font_size=16)
        self.play(FadeIn(info_box), run_time=0.6)
        self.wait(3.0)

        # ========= 绘制整张带权图 =========
        node_group = VGroup()
        node_dict = dict()
        for name, pos in NODE_POS.items():
            if name == "S" or name == "T":
                node = make_graph_node(name, get_node_pos(name), fill_color=BLUE)
            else:
                node = make_graph_node(name, get_node_pos(name))
            node_dict[name] = node
            node_group.add(node)

        update_info_box(self, info_box, "节点：代表路口、取餐点位；S是起点，T是终点")
        self.play(LaggedStart(*[FadeIn(n) for n in node_group], lag_ratio=0.12), run_time=1.5)
        self.wait(3.0)

        edge_group = VGroup()
        label_group = VGroup()
        for u, v, w in EDGE_LIST:
            p1 = get_node_pos(u)
            p2 = get_node_pos(v)
            line = Line(p1, p2, stroke_width=2.2, color=GRAY_B)
            edge_group.add(line)
            mid = (p1 + p2) / 2 + np.array([0, 0.1, 0])
            label = make_edge_label(f"{w}", mid, font_size=14)
            label_group.add(label)

        update_info_box(self, info_box, "边：代表可通行道路；边上数字 = 通行耗时，单位：分钟")
        self.play(LaggedStart(*[Create(e) for e in edge_group], lag_ratio=0.06), run_time=1.5)
        self.play(FadeIn(label_group), run_time=1.0)
        self.wait(3.5)

        # ========= 开始贪心推演：S出发，每次选邻点里耗时最小 =========
        update_info_box(self, info_box, "贪心规则：站在当前点位，只看眼前，直接选相邻耗时最短的路")
        self.wait(3.0)

        # 颜色定义：只描轮廓，不填充变色
        COLOR_START_END_STROKE = ORANGE
        COLOR_MID_STROKE = YELLOW
        STROKE_WIDTH_HIGHLIGHT = 4.5
        STROKE_WIDTH_NORMAL = 1.2

        # 1. 初始高亮起点 S：只加粗轮廓，不改变填充
        s_node = node_dict["S"]
        self.play(s_node[0].animate.set_stroke(COLOR_START_END_STROKE, width=STROKE_WIDTH_HIGHLIGHT), run_time=0.8)
        self.wait(2.0)

        # -------------------------- 第1步：S 的邻居 A、B、C --------------------------
        update_info_box(self, info_box, "当前在起点S，找出所有相邻点位：A、B、C，对比三条道路耗时")
        self.wait(2.0)

        sa_line = Line(get_node_pos("S"), get_node_pos("A"), stroke_width=3, color=YELLOW)
        sb_line = Line(get_node_pos("S"), get_node_pos("B"), stroke_width=3, color=YELLOW)
        sc_line = Line(get_node_pos("S"), get_node_pos("C"), stroke_width=3, color=YELLOW)
        self.play(Create(sa_line), Create(sb_line), Create(sc_line), run_time=1.2)
        # 只加粗候选节点轮廓，填充不变，文字不变
        self.play(node_dict["A"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT),
                  node_dict["B"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT),
                  node_dict["C"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT), run_time=0.8)
        self.wait(1.5)

        update_info_box(self, info_box, "S-A=4，S-B=2，S-C=7" + "\n" + "S-B耗时最小，贪心选择走S-B去往B")
        self.wait(2.5)
        # 淘汰分支：隐藏对比辅助线、A/C轮廓恢复默认
        self.play(FadeOut(sa_line), FadeOut(sc_line),
                  node_dict["A"][0].animate.set_stroke(WHITE, width=STROKE_WIDTH_NORMAL),
                  node_dict["C"][0].animate.set_stroke(WHITE, width=STROKE_WIDTH_NORMAL), run_time=1.0)
        # 绘制选中的主路径
        edge_sb = Line(get_node_pos("S"), get_node_pos("B"), stroke_width=4, color=ACCENT)
        self.play(Create(edge_sb), run_time=1.0)
        # 当前选中节点B保留加粗轮廓高亮
        self.play(node_dict["B"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT), run_time=0.8)
        self.wait(1.5)

        # -------------------------- 第2步：B 的邻居 E、F --------------------------
        update_info_box(self, info_box, "现在到达B，找出所有相邻点位：E、F，对比两条道路耗时")
        self.wait(1.5)

        be_line = Line(get_node_pos("B"), get_node_pos("E"), stroke_width=3, color=YELLOW)
        bf_line = Line(get_node_pos("B"), get_node_pos("F"), stroke_width=3, color=YELLOW)
        self.play(Create(be_line), Create(bf_line), run_time=1.2)
        self.play(node_dict["E"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT),
                  node_dict["F"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT), run_time=0.8)
        self.wait(1.0)

        update_info_box(self, info_box, "B-E=3，B-F=11" + "\n" + "B-E耗时更小，贪心选择走B-E去往E")
        self.wait(2.0)
        self.play(FadeOut(bf_line),
                  node_dict["F"][0].animate.set_stroke(WHITE, width=STROKE_WIDTH_NORMAL), run_time=1.0)
        edge_be = Line(get_node_pos("B"), get_node_pos("E"), stroke_width=4, color=ACCENT)
        self.play(Create(edge_be), run_time=1.0)
        self.play(node_dict["E"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT), run_time=0.8)
        self.wait(1.0)

        # -------------------------- 第3步：E 的邻居 H、T --------------------------
        update_info_box(self, info_box, "现在到达E，有一条连通路E-T可以直接到达T")
        self.wait(1.5)

        # ea_line = Line(get_node_pos("E"), get_node_pos("A"), stroke_width=3, color=YELLOW)
        # eh_line = Line(get_node_pos("E"), get_node_pos("H"), stroke_width=3, color=YELLOW)
        # et_line = Line(get_node_pos("E"), get_node_pos("T"), stroke_width=3, color=YELLOW)
        # self.play(Create(et_line), run_time=1.2)
        # self.play(
        #     node_dict["A"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT),
        #     node_dict["H"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT),
        #     node_dict["T"][0].animate.set_stroke(COLOR_START_END_STROKE, width=STROKE_WIDTH_HIGHLIGHT),
        #     run_time=0.8
        # )
        # self.wait(1.0)
        #
        # update_info_box(self, info_box, "E-A=12，E-H=2，E-T=14" + "\n" + "E-H耗时更小，贪心选择走E-H去往H")
        # self.wait(2.0)
        # self.play(FadeOut(et_line),FadeOut(ea_line),
        #           node_dict["T"][0].animate.set_stroke(WHITE, width=STROKE_WIDTH_NORMAL),
        #           node_dict["A"][0].animate.set_stroke(WHITE, width=STROKE_WIDTH_NORMAL),
        #           run_time=1.0
        #           )
        edge_et = Line(get_node_pos("E"), get_node_pos("T"), stroke_width=4, color=ACCENT)
        self.play(Create(edge_et), run_time=1.0)
        self.play(node_dict["T"][0].animate.set_stroke(COLOR_START_END_STROKE, width=STROKE_WIDTH_HIGHLIGHT),
                  run_time=0.8)
        self.wait(1.0)

        # -------------------------- 第4步：H 的邻居 T --------------------------
        # update_info_box(self, info_box, "现在到达H，只有一条连通道路通向终点T，没有别的选择")
        # self.wait(1.0)
        #
        # ht_line = Line(get_node_pos("H"), get_node_pos("T"), stroke_width=3, color=YELLOW)
        # self.play(Create(ht_line), run_time=1.2)
        # self.play(node_dict["T"][0].animate.set_stroke(COLOR_START_END_STROKE, width=STROKE_WIDTH_HIGHLIGHT),
        #           run_time=0.8)
        # self.wait(1.0)
        #
        # update_info_box(self, info_box, "只能走H-T抵达终点T")
        # self.wait(1.0)
        # edge_ht = Line(get_node_pos("H"), get_node_pos("T"), stroke_width=4, color=ACCENT)
        # self.play(Create(edge_ht), run_time=1.0)
        # self.wait(2.0)
        #
        # # 收集贪心路径，后面用来统计展示
        # greedy_edges = [edge_sb, edge_be, edge_eh, edge_ht]

        # 展示贪心总耗时
        cost_text = Text(f"贪心路线总耗时：2+3+14={GREEDY_COST} 分钟", font_size=SIZE_BODY, color=ACCENT, weight=BOLD)
        cost_text.move_to(RIGHT * 4.3 + UP * 2.2)
        self.play(FadeIn(cost_text), run_time=0.8)
        self.wait(2.0)

        # ========= 对比最优路径，揭示贪心缺陷 =========
        update_info_box(self, info_box, "路线确实走到终点了，但是，还有一条总耗时更少的路线！" + "\n" + "S -> C -> G -> T")
        self.wait(0.5)

        # 最优路径 OPTIMAL_PATH = ["S", "C", "G", "T"]
        opt_edges = []
        for i in range(len(OPTIMAL_PATH) - 1):
            u = OPTIMAL_PATH[i]
            v = OPTIMAL_PATH[i + 1]
            p1 = get_node_pos(u)
            p2 = get_node_pos(v)
            e = Line(p1, p2, stroke_width=4, color=RED)
            opt_edges.append(e)


        for i, edge in enumerate(opt_edges):
            self.play(Create(edge), run_time=1.0)
            if i < len(opt_edges) - 1:
                self.play(node_dict[OPTIMAL_PATH[i + 1]][0].animate.set_stroke(RED_A, width=STROKE_WIDTH_HIGHLIGHT),
                          run_time=0.8)
        self.wait(2.0)
        opt_cost_text = Text(f"最优路线总耗时：7+5+4={OPTIMAL_COST} 分钟", font_size=SIZE_BODY, color=RED,
                             weight=BOLD)
        opt_cost_text.move_to(RIGHT * 4.3 + UP * 1.7)
        self.play(FadeIn(opt_cost_text), run_time=0.8)
        self.wait(2.5)

        # 总结收尾，引出下一集 Dijkstra
        update_info_box(self, info_box,
                        "贪心只看眼前局部，容易踩坑；导航不会这么算。" + "\n" + "下一集：Dijkstra，导航的基础算法")
        self.wait(3.0)

        # self.play(FadeOut(title), FadeOut(subtitle), run_time=0.5)
        # self.wait(2.0)


if __name__ == "__main__":
    print("\n---------------- start ----------------\n")

    print("Ep01 渲染开始")

    print("\n----------------- end -----------------\n")
