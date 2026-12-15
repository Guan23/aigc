# _*_ encoding: utf-8 _*_
# 文件: 12_short_not_fast.py
# 时间: 2026/12/14_20:40
# 作者: GuanXK

"""
最短路径系列 · 第二季 · 第 12 条：最短 ≠ 最快（反常识对比）
=====================================================================

本条（第 12 条，第二季收尾上）只讲一件事，30~40 秒：
    钩子：这条路明明更短，导航为什么偏偏推荐更长的那条？
    反常识：距离短 ≠ 时间短。一条路米数少，但红灯多、堵车；
          另一条稍长，却一路畅通。导航比的是"时间"，不是"米数"。
    画面：同一起点 S、同一终点 G，上下两条平滑弧线分开画：
          上路（短但堵）：向上拱，距离短，标红，耗时久；
          下路（长但畅）：向下拱，距离长，标绿，耗时短。
          两条路各自的"距离 / 预计耗时"标签放在自己那条路旁边，互不重叠。
    结尾：点出边权真正比的是"代价/时间"，为 13 条"权重会变"埋钩子。

布局（竖屏 9:16）：标题在上，中部上下两条路对比，底部信息框。

渲染命令（在 aigc/ 目录下执行）：
    低清快速预览： manim -ql --disable_caching scenes/basic/12_short_not_fast.py ShortNotFast
    高清出片：     manim -qh scenes/basic/12_short_not_fast.py ShortNotFast
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from manim import *
from common.vertical import *
from common.palette import *
from common.helpers import *


class ShortNotFast(Scene):
    def construct(self):
        # ---------------- 0. 标题 / 钩子 ----------------
        title = make_title("最短 ≠ 最快", font_size=44, position=UP * 6.6)
        subtitle = make_subtitle("这条路明明更短，导航为啥推荐更长的？",
                                 position=UP * 5.6)
        self.play(FadeIn(title, shift=DOWN * 0.3), run_time=0.6)
        self.play(FadeIn(subtitle, shift=DOWN * 0.3), run_time=0.5)
        self.wait(1.8)

        info = make_info_box("同样的起点和终点，两条路你选哪条？",
                             width=8.6, position=DOWN * 5.8)
        self.play(FadeIn(info), run_time=0.5)
        self.wait(2.2)

        # ---------------- 1. 两个端点 S、G（中间高度，上下两条路共用） ----------------
        s_center = LEFT * 3.6 + UP * 0.2
        g_center = RIGHT * 3.6 + UP * 0.2
        s_node = make_graph_node("S", s_center, radius=0.4, fill_color=PRIMARY)
        g_node = make_graph_node("G", g_center, radius=0.4, fill_color=ACCENT)
        self.play(FadeIn(s_node), FadeIn(g_node), run_time=0.6)
        self.wait(0.8)

        # ---------------- 2. 上路：短但堵（红），向上拱的平滑弧线 ----------------
        # 用三次贝塞尔：从 S 右侧出发，控制点把弧线抬到上方，落到 G 左侧
        top_path = CubicBezier(
            s_center + RIGHT * 0.4,
            LEFT * 1.2 + UP * 3.2,
            RIGHT * 1.2 + UP * 3.2,
            g_center + LEFT * 0.4,
            color=WARN, stroke_width=6,
        )
        top_label = Text("距离短 · 但堵车", font_size=SIZE_BODY, color=WARN, weight=BOLD)
        top_label.move_to(UP * 3.9)
        top_dist = Text("距离 5 km", font_size=SIZE_CODE, color=TEXT_DIM)
        top_dist.move_to(UP * 1.2)
        top_time = Text("预计 25 分钟", font_size=SIZE_BODY, color=WARN, weight=BOLD)
        top_time.move_to(UP * 0.7)

        self.play(Create(top_path), run_time=1.0)
        self.play(FadeIn(top_label, shift=DOWN * 0.2), run_time=0.5)
        self.wait(1.2)
        self.play(FadeIn(top_dist), FadeIn(top_time), run_time=0.6)
        update_info_box(self, info, "这条 5 公里，看着更近，却要 25 分钟", max_width=8.2)
        self.wait(2.6)

        # ---------------- 3. 下路：长但畅（绿），向下拱的平滑弧线 ----------------
        bot_path = CubicBezier(
            s_center + RIGHT * 0.4,
            LEFT * 1.2 + DOWN * 3.2,
            RIGHT * 1.2 + DOWN * 3.2,
            g_center + LEFT * 0.4,
            color=ACCENT, stroke_width=6,
        )
        bot_label = Text("距离长 · 但畅通", font_size=SIZE_BODY, color=ACCENT, weight=BOLD)
        bot_label.move_to(DOWN * 3.9)
        bot_dist = Text("距离 8 km", font_size=SIZE_CODE, color=TEXT_DIM)
        bot_dist.move_to(DOWN * 1.2)
        bot_time = Text("预计 12 分钟", font_size=SIZE_BODY, color=ACCENT, weight=BOLD)
        bot_time.move_to(DOWN * 0.7)

        self.play(Create(bot_path), run_time=1.0)
        self.play(FadeIn(bot_label, shift=UP * 0.2), run_time=0.5)
        self.wait(1.2)
        self.play(FadeIn(bot_dist), FadeIn(bot_time), run_time=0.6)
        update_info_box(self, info, "这条 8 公里，远一点，却只要 12 分钟", max_width=8.2)
        self.wait(2.8)

        # ---------------- 4. 打脸直觉 ----------------
        update_info_box(self, info, "导航选的是 12 分钟那条，不是 5 公里那条", max_width=8.2)
        self.wait(2.6)

        # 上路中点打叉、下路中点打勾（自画，位置固定在道路中点附近，不斜穿全屏）
        cross = VGroup(
            Line(LEFT * 0.22 + UP * 3.0, RIGHT * 0.22 + UP * 3.4, color=WARN, stroke_width=5),
            Line(LEFT * 0.22 + UP * 3.4, RIGHT * 0.22 + UP * 3.0, color=WARN, stroke_width=5),
        )
        check = VGroup(
            Line(LEFT * 0.25 + DOWN * 3.2, ORIGIN + DOWN * 3.0, color=ACCENT, stroke_width=5),
            Line(ORIGIN + DOWN * 3.0, RIGHT * 0.35 + DOWN * 3.35, color=ACCENT, stroke_width=5),
        )
        self.play(Create(cross), run_time=0.6)
        self.play(FadeIn(check, scale=1.3), run_time=0.5)
        self.wait(1.6)

        # ---------------- 5. 点题 ----------------
        update_info_box(self, info, "边权比的是时间代价，不是米数", max_width=8.2)
        self.wait(2.6)

        # ---------------- 6. 结尾面板 ----------------
        self.play(FadeOut(info), run_time=0.5)
        panel = RoundedRectangle(width=8.2, height=1.7, corner_radius=0.25,
                                 stroke_color=PRIMARY, stroke_width=1.5,
                                 fill_color=PANEL, fill_opacity=0.9)
        panel.move_to(DOWN * 5.6)
        line1 = Text("导航算的是时间，不是距离",
                     font_size=SIZE_BODY, color=TEXT_MAIN, weight=BOLD)
        line1.move_to(panel.get_center() + UP * 0.28)
        line2 = Text("下一条：路况随时在变，边权怎么跟着变？",
                     font_size=SIZE_TINY, color=TEXT_DIM)
        line2.move_to(panel.get_center() + DOWN * 0.45)
        self.play(FadeIn(panel), FadeIn(line1, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(line2, shift=UP * 0.2), run_time=0.5)
        self.wait(3.0)


if __name__ == "__main__":
    print("\n-------------- start --------------\n")

    print("\n--------------- end ---------------\n")
