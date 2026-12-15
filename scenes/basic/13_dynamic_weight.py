# _*_ encoding: utf-8 _*_
# 文件: 13_dynamic_weight.py
# 时间: 2026/12/14_21:11
# 作者: GuanXK

"""
最短路径系列 · 第二季 · 第13条：权重是动态的，导航半路为什么会改路线
=====================================================================

本条（第13条，第二季收官）只讲一件事，30~40 秒：
    钩子：走着走着导航突然让你换路，它是怎么发现的？
    核心知识点：图里边的权重不是写死不变的；
      堵车、事故、红绿灯、车流变化，都会改变这条边的代价。
    画面：复用 S-G 两条路；一开始上路代价25、下路12；
      上路拥堵缓解，代价从25变成11；
      或者反过来：下路突然堵了，代价上涨。
      当权重更新，算法重新跑一遍最短路径，推荐路线切换。
    比喻：权重=实时路况；权重一变，最优解就变。
    收尾金句：最优路径，是跟着世界实时更新的。

布局（竖屏 9:16）：标题在上，中部两条弧线道路，底部信息框。
和12号画面风格对齐，方便连续刷、观感统一。

渲染命令（在 aigc/ 目录下执行）：
    低清快速预览： manim -ql --disable_caching scenes/basic/13_dynamic_weight.py DynamicWeight
    高清出片：     manim -qh scenes/basic/13_dynamic_weight.py DynamicWeight
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from manim import *
from common.vertical import *
from common.palette import *
from common.helpers import *


class DynamicWeight(Scene):
    def construct(self):
        # ---------------- 0. 标题 / 钩子 ----------------
        title = make_title("权重会变：导航半路改路线", font_size=40, position=UP * 6.6)
        subtitle = make_subtitle("开着开着，导航为什么突然换方案？",
                                 position=UP * 5.6)
        self.play(FadeIn(title, shift=DOWN * 0.3), run_time=0.6)
        self.play(FadeIn(subtitle, shift=DOWN * 0.3), run_time=0.5)
        self.wait(1.8)

        info = make_info_box("边的权重，并不是固定写死的数字",
                             width=8.6, position=DOWN * 5.8)
        self.play(FadeIn(info), run_time=0.5)
        self.wait(2.2)

        # ---------------- 1. 端点 S、G，和12号位置对齐 ----------------
        s_center = LEFT * 3.6 + UP * 0.2
        g_center = RIGHT * 3.6 + UP * 0.2
        s_node = make_graph_node("S", s_center, radius=0.4, fill_color=PRIMARY)
        g_node = make_graph_node("G", g_center, radius=0.4, fill_color=ACCENT)
        self.play(FadeIn(s_node), FadeIn(g_node), run_time=0.6)
        self.wait(0.8)

        # ---------------- 2. 两条弧线道路，和12号完全一致 ----------------
        # 上路（上方弧线）
        top_path = CubicBezier(
            s_center + RIGHT * 0.4,
            LEFT * 1.2 + UP * 3.2,
            RIGHT * 1.2 + UP * 3.2,
            g_center + LEFT * 0.4,
            color=WARN, stroke_width=6,
        )
        # 下路（下方弧线）
        bot_path = CubicBezier(
            s_center + RIGHT * 0.4,
            LEFT * 1.2 + DOWN * 3.2,
            RIGHT * 1.2 + DOWN * 3.2,
            g_center + LEFT * 0.4,
            color=ACCENT, stroke_width=6,
        )
        self.play(Create(top_path), Create(bot_path), run_time=1.0)
        self.wait(0.8)

        # ---------------- 3. 初始状态：上路堵(25min)，下路通畅(12min)，推荐下路 ----------------
        top_time_text = Text("预计 25 分钟", font_size=SIZE_BODY, color=WARN, weight=BOLD)
        top_time_text.move_to(UP * 0.7)
        bot_time_text = Text("预计 12 分钟", font_size=SIZE_BODY, color=ACCENT, weight=BOLD)
        bot_time_text.move_to(DOWN * 0.7)

        self.play(FadeIn(top_time_text), FadeIn(bot_time_text), run_time=0.6)
        update_info_box(self, info, "一开始：下路更快，算法选下路", max_width=8.2)
        self.wait(2.6)

        # 初始勾选下路、叉掉上路
        cross_top = VGroup(
            Line(LEFT * 0.22 + UP * 3.0, RIGHT * 0.22 + UP * 3.4, color=WARN, stroke_width=5),
            Line(LEFT * 0.22 + UP * 3.4, RIGHT * 0.22 + UP * 3.0, color=WARN, stroke_width=5),
        )
        check_bot = VGroup(
            Line(LEFT * 0.25 + DOWN * 3.2, ORIGIN + DOWN * 3.0, color=ACCENT, stroke_width=5),
            Line(ORIGIN + DOWN * 3.0, RIGHT * 0.35 + DOWN * 3.35, color=ACCENT, stroke_width=5),
        )
        self.play(Create(cross_top), Create(check_bot), run_time=0.6)
        self.wait(2.0)

        # ---------------- 4. 事件：上路拥堵解除，权重更新，25 → 11 ----------------
        update_info_box(self, info, "收到路况更新：上路堵车消散！", max_width=8.2)
        self.wait(2.4)

        # 颜色切换：上路从红色拥堵，变成畅通绿色
        self.play(top_path.animate.set_color(ACCENT), run_time=0.8)
        # 更新时间文字：25 -> 11
        new_top_time = Text("预计 11 分钟", font_size=SIZE_BODY, color=ACCENT, weight=BOLD)
        new_top_time.move_to(UP * 0.7)
        self.play(ReplacementTransform(top_time_text, new_top_time), run_time=0.7)

        update_info_box(self, info, "权重更新，重新跑最短路径算法", max_width=8.2)
        self.wait(2.6)

        # 切换勾选标记：现在上路更快，切换推荐路线
        self.play(FadeOut(cross_top), FadeOut(check_bot), run_time=0.5)
        check_top = VGroup(
            Line(LEFT * 0.25 + UP * 3.0, ORIGIN + UP * 2.8, color=ACCENT, stroke_width=5),
            Line(ORIGIN + UP * 2.8, RIGHT * 0.35 + UP * 3.15, color=ACCENT, stroke_width=5),
        )
        cross_bot = VGroup(
            Line(LEFT * 0.22 + DOWN * 3.2, RIGHT * 0.22 + DOWN * 2.8, color=WARN, stroke_width=5),
            Line(LEFT * 0.22 + DOWN * 2.8, RIGHT * 0.22 + DOWN * 3.2, color=WARN, stroke_width=5),
        )
        self.play(Create(check_top), Create(cross_bot), run_time=0.6)
        self.wait(2.2)

        # ---------------- 5. 点题金句 ----------------
        update_info_box(self, info, "最优路径不是固定答案，跟着路况实时变化", max_width=8.2)
        self.wait(2.6)

        # ---------------- 6. 结尾面板，第二季收官 ----------------
        self.play(FadeOut(info), run_time=0.5)
        panel = RoundedRectangle(width=8.2, height=1.7, corner_radius=0.25,
                                 stroke_color=PRIMARY, stroke_width=1.5,
                                 fill_color=PANEL, fill_opacity=0.9)
        panel.move_to(DOWN * 5.6)
        line1 = Text("最优路径，是跟着世界实时更新的",
                     font_size=SIZE_BODY, color=TEXT_MAIN, weight=BOLD)
        line1.move_to(panel.get_center() + UP * 0.28)
        line2 = Text("最短路径系列完结｜下一个系列：Dijkstra 拆解",
                     font_size=SIZE_TINY, color=TEXT_DIM)
        line2.move_to(panel.get_center() + DOWN * 0.45)
        self.play(FadeIn(panel), FadeIn(line1, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(line2, shift=UP * 0.2), run_time=0.5)
        self.wait(3.0)


if __name__ == "__main__":
    print("\n-------------- start --------------\n")

    print("\n--------------- end ---------------\n")
