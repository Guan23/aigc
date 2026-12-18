# _*_ coding: utf-8 _*_
# @Time     : 2026/12/15 17:29
# @Author   : GuanXK
# @File     : ep02_dijkstra.py.py


"""
scenes/basic/ep02_dijkstra.py
EP02：Dijkstra【竖屏 9:16】
主题：导航怎么稳定算出耗时最短路线
钩子：贪心算法会踩坑，导航用的Dijkstra，为什么它不会踩坑？
说明：沿用同一套图，和EP01完全一致的节点、边；
      高亮规则和EP01保持统一：只加粗轮廓，不改填充，文字可见；
      修复ManimCE 0.19.1 Table set_cell 报错，全部使用 ReplacementTransform 更新表格
复用：common/vertical.py, common/palette.py, common/graph_data.py
渲染命令：
manim -ql --disable_caching scenes/basic/ep02_dijkstra.py Ep02Dijkstra
manim -qh scenes/basic/ep02_dijkstra.py Ep02Dijkstra
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from manim import *
from common.horizontal import *
from common.graph_data import NODE_POS, EDGE_LIST, get_node_pos
from common.palette import *


class Ep02Dijkstra(Scene):
    def make_table(self, data, scale=0.38, right=4.7, up=-0.37):
        t = Table(data, include_outer_lines=True)
        t.scale(scale)
        t.move_to(RIGHT * right + UP * up)
        return t

    def construct(self):
        # ========= 标题开场钩子 =========
        title = make_title("最短路径 EP02：Dijkstra｜导航的核心算法", font_size=34, position=UP * 3.6)
        subtitle = make_subtitle("不再只看眼前，它会记录所有候选路线", position=UP * 3.0)
        self.play(FadeIn(title, shift=DOWN * 0.2), run_time=0.7)
        self.play(FadeIn(subtitle, shift=DOWN * 0.2), run_time=0.6)
        self.wait(2.0)

        info_box = make_info_box("贪心容易短视，那导航是怎样稳定找到最短路径的？", width=10.0, height=1.0,
                                 position=DOWN * 3.4, font_size=16)
        self.play(FadeIn(info_box), run_time=0.6)
        self.wait(3.0)

        # ========= 绘制整张带权图（和EP01一模一样） =========
        x_off = -1.3
        node_group = VGroup()
        node_dict = dict()
        for name, pos in NODE_POS.items():
            if name == "S" or name == "T":
                node = make_graph_node(name, get_node_pos(name, x_off), fill_color=BLUE)
            else:
                node = make_graph_node(name, get_node_pos(name, x_off))
            node_dict[name] = node
            node_group.add(node)

        update_info_box(self, info_box, "还是这张地图：节点=点位，边=道路，边上数字=通行耗时（分钟）")
        self.play(LaggedStart(*[FadeIn(n) for n in node_group], lag_ratio=0.12), run_time=1.5)
        self.wait(1.5)

        edge_group = VGroup()
        label_group = VGroup()
        for u, v, w in EDGE_LIST:
            p1 = get_node_pos(u, x_off)
            p2 = get_node_pos(v, x_off)
            line = Line(p1, p2, stroke_width=2.2, color=GRAY_B)
            edge_group.add(line)
            mid = (p1 + p2) / 2 + np.array([0, 0.1, 0])
            label = make_edge_label(f"{w}", mid, font_size=14)
            label_group.add(label)

        self.play(LaggedStart(*[Create(e) for e in edge_group], lag_ratio=0.06), run_time=1.5)
        self.play(FadeIn(label_group), run_time=1.0)
        self.wait(2.0)

        # ========= Dijkstra 基础概念介绍 =========
        update_info_box(self, info_box, "贪心的本意是对的，每次都想取得一条当前最短路径")
        self.wait(2.5)
        update_info_box(self, info_box, "但贪心的短视在于，取的是从<当前节点>出发的最短路径，" +
                        "\n" + "而非从<起点S>出发的最短路径")
        self.wait(2.5)
        update_info_box(self, info_box, "因此Dijkstra的核心改进就是:" +
                        "\n" + "每轮记录从<起点S>到达<其他节点>的最短路径和最短耗时")
        self.wait(2.5)
        update_info_box(self, info_box, "本质依然是贪心，只是记录时考虑到了路径更新")
        self.wait(2.5)
        update_info_box(self, info_box, "为此Dijkstra定义了两个关键的集合:" +
                        "\n" + "【已确定集合】和【候选开放集合】")
        self.wait(2.5)
        update_info_box(self, info_box, "【已确定】: 已确定最短路径和最短耗时的节点" +
                        "\n" + "【候选开放】: 暂时有路径到达、但还未敲定属于”最短路径“的节点")
        self.wait(3.0)

        # 配色和EP01对齐：只加粗轮廓
        COLOR_START_END_STROKE = ORANGE
        COLOR_MID_STROKE = YELLOW
        STROKE_WIDTH_HIGHLIGHT = 4.5
        STROKE_WIDTH_NORMAL = 1.2

        # 初始距离表
        table_data_0 = [
            ["节点", "最短耗时", "前驱节点"],
            ["S", "0", "-"],
            ["A", "∞", "-"],
            ["B", "∞", "-"],
            ["C", "∞", "-"],
            ["E", "∞", "-"],
            ["F", "∞", "-"],
            ["G", "∞", "-"],
            ["H", "∞", "-"],
            ["T", "∞", "-"],
        ]
        dist_table = self.make_table(table_data_0)
        self.play(FadeIn(dist_table), run_time=1.0)
        self.wait(1.0)
        update_info_box(self, info_box, "表格中的第一列是<当前所有节点>")
        self.wait(2.5)
        update_info_box(self, info_box, "第二列是从<起点S>到<当前节点>的最短耗时")
        self.wait(2.5)
        update_info_box(self, info_box, "第三列是路径中的<前一个节点>")
        self.wait(2.5)
        update_info_box(self, info_box, "接下来每轮遍历依次做如下事件")
        self.wait(2.5)
        update_info_box(self, info_box, "1、从【已确定集合】中取已确定的节点")
        self.wait(2.5)
        update_info_box(self, info_box, "2、遍历其邻居节点，更新预估耗时，并加入【候选开放集合】")
        self.wait(2.5)
        update_info_box(self, info_box, "3、将耗时最少的新节点加入【已确定集合】")
        self.wait(2.5)

        # -------------------------- 第1轮：起点S入已确定集合 --------------------------
        update_info_box(self, info_box, "第一轮：起点S本身，最短耗时0，直接加入【已确定集合】")
        self.wait(1.0)
        self.play(node_dict["S"][0].animate.set_stroke(COLOR_START_END_STROKE, width=STROKE_WIDTH_HIGHLIGHT),
                  run_time=0.8)

        for cell_text in dist_table.get_entries()[1]:
            cell_text.set_color(RED)

        self.wait(2.5)

        # S邻居 A B C，更新距离
        update_info_box(self, info_box, "遍历S的邻居A、B、C，更新它们的预估耗时")
        self.wait(1.0)
        sa_line = Line(get_node_pos("S", x_off), get_node_pos("A", x_off), stroke_width=3, color=YELLOW)
        sb_line = Line(get_node_pos("S", x_off), get_node_pos("B", x_off), stroke_width=3, color=YELLOW)
        sc_line = Line(get_node_pos("S", x_off), get_node_pos("C", x_off), stroke_width=3, color=YELLOW)
        self.play(Create(sa_line), Create(sb_line), Create(sc_line), run_time=1.0)
        self.play(node_dict["A"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT),
                  node_dict["B"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT),
                  node_dict["C"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT), run_time=0.8)
        self.wait(2.5)

        update_info_box(self, info_box, "S-A=4，S-B=2，S-C=7；" + "\n" + "更新表格，ABC三个节点加入入【候选开放集合】")
        self.wait(2.0)
        table_data_1 = [
            ["节点", "最短耗时", "前驱节点"],
            ["S", "0", "-"],
            ["A", "4", "S"],
            ["B", "2", "S"],
            ["C", "7", "S"],
            ["E", "∞", "-"],
            ["F", "∞", "-"],
            ["G", "∞", "-"],
            ["H", "∞", "-"],
            ["T", "∞", "-"],
        ]
        new_table = self.make_table(table_data_1)
        self.play(ReplacementTransform(dist_table, new_table), run_time=1.0)
        dist_table = new_table
        self.wait(2.5)

        update_info_box(self, info_box, "开放集合里，B的耗时最小，把B移入【已确定集合】")
        self.wait(2.2)
        for cell_text in dist_table.get_entries()[3]:
            cell_text.set_color(RED)
        self.play(FadeOut(sa_line), FadeOut(sc_line),
                  node_dict["A"][0].animate.set_stroke(WHITE, width=STROKE_WIDTH_NORMAL),
                  node_dict["C"][0].animate.set_stroke(WHITE, width=STROKE_WIDTH_NORMAL), run_time=1.0)
        self.wait(2.0)

        # -------------------------- 第2轮：处理B --------------------------
        update_info_box(self, info_box, "第二轮：从【已确定集合】中取刚确定的节点B，邻居是E、F")
        self.wait(2.0)
        be_line = Line(get_node_pos("B", x_off), get_node_pos("E", x_off), stroke_width=3, color=YELLOW)
        bf_line = Line(get_node_pos("B", x_off), get_node_pos("F", x_off), stroke_width=3, color=YELLOW)
        self.play(Create(be_line), Create(bf_line), run_time=1.2)
        self.play(node_dict["E"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT),
                  node_dict["F"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT), run_time=0.8)
        self.wait(2.2)

        update_info_box(self, info_box, "B-E=3，S到E总耗时=2+3=5" + "\n" + "B-F=11，S到F总耗时=2+11=13")
        self.wait(2.5)
        table_data_2 = [
            ["节点", "最短耗时", "前驱节点"],
            ["S", "0", "-"],
            ["A", "4", "S"],
            ["B", "2", "S"],
            ["C", "7", "S"],
            ["E", "5", "B"],
            ["F", "13", "B"],
            ["G", "∞", "-"],
            ["H", "∞", "-"],
            ["T", "∞", "-"],
        ]
        new_table = self.make_table(table_data_2)
        self.play(ReplacementTransform(dist_table, new_table), run_time=1.2)
        dist_table = new_table
        self.wait(2.0)

        update_info_box(self, info_box, "当前【候选开放集合】：A(4),E(5),C(7),F(13)，最小是A" +
                        "\n" + "将A节点加入【已确定集合】")
        self.wait(2.2)
        for cell_text in dist_table.get_entries()[2]:
            cell_text.set_color(RED)
        self.play(FadeOut(be_line), FadeOut(bf_line),
                  node_dict["E"][0].animate.set_stroke(WHITE, width=STROKE_WIDTH_NORMAL),
                  node_dict["F"][0].animate.set_stroke(WHITE, width=STROKE_WIDTH_NORMAL), run_time=1.0)
        self.play(node_dict["A"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT), run_time=0.8)
        self.wait(2.0)

        # -------------------------- 第3轮：处理A（A没有新邻居，无更新） --------------------------
        update_info_box(self, info_box, "第三轮：A没有新的未确定邻居，不更新表格，继续在【开放集合】选最小")
        self.wait(2.5)
        update_info_box(self, info_box, "当前【候选开放集合】：E(5),C(7),F(13)，最小是E" +
                        "\n" + "将E节点加入【已确定集合】")
        self.wait(2.2)
        for cell_text in dist_table.get_entries()[5]:
            cell_text.set_color(RED)
        self.play(node_dict["E"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT), run_time=0.8)
        self.wait(2.0)

        # E邻居 H、T
        update_info_box(self, info_box, "E的邻居：H、T；E-H=2，E-T=14")
        self.wait(2.0)
        eh_line = Line(get_node_pos("E", x_off), get_node_pos("H", x_off), stroke_width=3, color=YELLOW)
        et_line = Line(get_node_pos("E", x_off), get_node_pos("T", x_off), stroke_width=3, color=YELLOW)
        self.play(Create(eh_line), Create(et_line), run_time=1.2)
        self.play(node_dict["H"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT),
                  node_dict["T"][0].animate.set_stroke(COLOR_START_END_STROKE, width=STROKE_WIDTH_HIGHLIGHT),
                  run_time=0.8)
        self.wait(2.2)

        update_info_box(self, info_box, "S-H=5+2=7；S-T=5+14=19，更新表格")
        self.wait(2.5)
        table_data_3 = [
            ["节点", "最短耗时", "前驱节点"],
            ["S", "0", "-"],
            ["A", "4", "S"],
            ["B", "2", "S"],
            ["C", "7", "S"],
            ["E", "5", "B"],
            ["F", "13", "B"],
            ["G", "∞", "-"],
            ["H", "7", "E"],
            ["T", "19", "E"],
        ]
        new_table = self.make_table(table_data_3)
        self.play(ReplacementTransform(dist_table, new_table), run_time=1.2)
        dist_table = new_table
        self.wait(2.0)
        self.play(FadeOut(eh_line), FadeOut(et_line),
                  node_dict["T"][0].animate.set_stroke(WHITE, width=STROKE_WIDTH_NORMAL), run_time=1.0)
        self.wait(2.0)

        # -------------------------- 第4轮：开放集合最小C(7)，确定C --------------------------
        update_info_box(self, info_box, "开放集合：C(7),H(7),F(13),T(19)，选C，处理C")
        self.wait(2.2)
        self.play(node_dict["C"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT), run_time=0.8)
        self.wait(2.0)

        # C邻居 F、G
        update_info_box(self, info_box, "C邻居F、G；S→C=7，C→F=4，C→G=2")
        self.wait(2.0)
        cf_line = Line(get_node_pos("C", x_off), get_node_pos("F", x_off), stroke_width=3, color=YELLOW)
        cg_line = Line(get_node_pos("C", x_off), get_node_pos("G", x_off), stroke_width=3, color=YELLOW)
        self.play(Create(cf_line), Create(cg_line), run_time=1.2)
        self.play(node_dict["F"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT),
                  node_dict["G"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT), run_time=0.8)
        self.wait(2.2)

        update_info_box(self, info_box, "S→F：原来13，现在7+4=11，找到更短路线，更新；S→G=7+2=9")
        self.wait(2.5)
        table_data_4 = [
            ["节点", "最短耗时", "前驱节点"],
            ["S", "0", "-"],
            ["A", "4", "S"],
            ["B", "2", "S"],
            ["C", "7", "S"],
            ["E", "5", "B"],
            ["F", "11", "C"],
            ["G", "9", "C"],
            ["H", "7", "E"],
            ["T", "19", "E"],
        ]
        new_table = self.make_table(table_data_4)
        self.play(ReplacementTransform(dist_table, new_table), run_time=1.2)
        dist_table = new_table
        self.wait(2.0)
        self.play(FadeOut(cf_line), FadeOut(cg_line),
                  node_dict["F"][0].animate.set_stroke(WHITE, width=STROKE_WIDTH_NORMAL), run_time=1.0)
        self.wait(2.0)

        # -------------------------- 第5轮：开放集合最小H(7)，确定H --------------------------
        update_info_box(self, info_box, "开放集合最小是H(7)，确定H；H邻居只有T，H→T=3")
        self.wait(2.2)
        self.play(node_dict["H"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT), run_time=0.8)
        self.wait(2.0)
        ht_line = Line(get_node_pos("H", x_off), get_node_pos("T", x_off), stroke_width=3, color=YELLOW)
        self.play(Create(ht_line), run_time=1.2)
        self.play(node_dict["T"][0].animate.set_stroke(COLOR_START_END_STROKE, width=STROKE_WIDTH_HIGHLIGHT),
                  run_time=0.8)
        self.wait(2.2)

        update_info_box(self, info_box, "S→T当前记录是19；新路线 S→H→T =7+3=10，比19更小，更新T！")
        self.wait(2.5)
        table_data_5 = [
            ["节点", "最短耗时", "前驱节点"],
            ["S", "0", "-"],
            ["A", "4", "S"],
            ["B", "2", "S"],
            ["C", "7", "S"],
            ["E", "5", "B"],
            ["F", "11", "C"],
            ["G", "9", "C"],
            ["H", "7", "E"],
            ["T", "10", "H"],
        ]
        new_table = self.make_table(table_data_5)
        self.play(ReplacementTransform(dist_table, new_table), run_time=1.2)
        dist_table = new_table
        self.wait(2.0)
        self.play(FadeOut(ht_line), run_time=1.0)
        self.wait(2.0)

        # -------------------------- 第6轮：开放集合最小G(9)，确定G --------------------------
        update_info_box(self, info_box, "开放集合最小G(9)，确定G；G连通T，G→T=1")
        self.wait(2.2)
        self.play(node_dict["G"][0].animate.set_stroke(COLOR_MID_STROKE, width=STROKE_WIDTH_HIGHLIGHT), run_time=0.8)
        self.wait(2.0)
        gt_line = Line(get_node_pos("G", x_off), get_node_pos("T", x_off), stroke_width=3, color=YELLOW)
        self.play(Create(gt_line), run_time=1.2)
        self.play(node_dict["T"][0].animate.set_stroke(COLOR_START_END_STROKE, width=STROKE_WIDTH_HIGHLIGHT),
                  run_time=0.8)
        self.wait(2.2)

        update_info_box(self, info_box, "S→G=9，G→T=1，总耗时=10，和当前T的记录持平，不更新")
        self.wait(2.5)
        self.play(FadeOut(gt_line), run_time=1.0)
        self.wait(2.0)

        # -------------------------- 第7轮：开放集合最小F(11)，确定F，无新更短路径 --------------------------
        update_info_box(self, info_box, "继续处理F，没有发现更短路线；最后剩下T，T确定")
        self.wait(2.5)
        self.play(node_dict["T"][0].animate.set_stroke(COLOR_START_END_STROKE, width=STROKE_WIDTH_HIGHLIGHT),
                  run_time=0.8)
        self.wait(2.0)

        # 回溯最优路径 S-C-G-T
        update_info_box(self, info_box, "全部节点确定完毕，回溯前驱：S → C → G → T，总耗时10分钟")
        self.wait(2.5)
        path_edges = []
        path_seq = ["S", "C", "G", "T"]
        for i in range(len(path_seq) - 1):
            u = path_seq[i]
            v = path_seq[i + 1]
            p1 = get_node_pos(u, x_off)
            p2 = get_node_pos(v, x_off)
            e = Line(p1, p2, stroke_width=4, color=ACCENT)
            path_edges.append(e)
            self.play(Create(e), run_time=1.0)
            self.wait(1.2)

        # 总结，引出A*
        update_info_box(self, info_box, "Dijkstra保证最短，但是它会漫无目的向四周搜索；下一集A*，导航的预判算法")
        self.wait(3.5)

        self.play(FadeOut(title), FadeOut(subtitle), run_time=0.5)
        self.wait(2.0)


if __name__ == "__main__":
    print("\n---------------- start ----------------\n")

    print("Ep02 Dijkstra 渲染开始")

    print("\n----------------- end -----------------\n")
