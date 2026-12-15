# _*_ encoding: utf-8 _*_
# 文件: 11_floyd_cost.py
# 时间: 2026/12/14_19:56
# 作者: GuanXK

"""
最短路径系列 · 第二季 · Floyd 第 3 条：它的代价——为什么导航不用它
=====================================================================

本条（Floyd 第 3 条）只讲一件事，30~50 秒：
    钩子：Floyd 能一次性算出全城所有点对，听着很美，为什么导航偏偏不用？
    核心：三重循环 = n × n × n = O(n³)。路口一多，计算量爆炸。
          8 个点 512 次；一座城市几万个路口，n³ 根本算不动。
    对比：导航只需要"你现在 → 目的地"这一条线，用 Dijkstra / A* 按需算，
          不用把全城所有点对都提前算出来。
    画面：左边小图 + 矩阵，右边/下方用数字对比 8 点 vs 一万点；
          结尾点题：全算一遍很爽，但绝大多数结果你根本用不上。

布局（竖屏 9:16）：标题在上，中部放 n³ 增长对比，底部信息框。

渲染命令（在 aigc/ 目录下执行）：
    低清快速预览： manim -ql --disable_caching scenes/basic/11_floyd_cost.py FloydCost
    高清出片：     manim -qh scenes/basic/11_floyd_cost.py FloydCost
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from manim import *
from common.vertical import *
from common.palette import *
from common.helpers import *


class FloydCost(Scene):
    def construct(self):
        # ---------------- 0. 标题 / 钩子 ----------------
        title = make_title("Floyd 的代价：导航为什么不用它", font_size=38, position=UP * 6.6)
        subtitle = make_subtitle("一次性算全城，听着很美，问题出在哪？",
                                 position=UP * 5.6)
        self.play(FadeIn(title, shift=DOWN * 0.3), run_time=0.6)
        self.play(FadeIn(subtitle, shift=DOWN * 0.3), run_time=0.5)
        self.wait(1.6)

        info = make_info_box("Floyd 把所有点对都算出来，可你真用得上吗？",
                             width=8.6, position=DOWN * 5.8)
        self.play(FadeIn(info), run_time=0.5)
        self.wait(2.2)

        # ---------------- 1. 三重循环 = n³ ----------------
        formula = Text("三重循环：k 个中转 × n 个起点 × n 个终点",
                       font_size=SIZE_BODY, color=TEXT_FORMULA)
        formula.move_to(UP * 3.6)
        self.play(FadeIn(formula, shift=DOWN * 0.2), run_time=0.6)
        self.wait(1.6)

        big = Text("O(n³)", font_size=72, color=HIGHLIGHT, weight=BOLD)
        big.move_to(UP * 2.1)
        self.play(Write(big), run_time=0.8)
        update_info_box(self, info, "计算量 = n × n × n，随点数立方暴涨", max_width=8.2)
        self.wait(2.8)

        # ---------------- 2. 数字对比：8 点 vs 一万点 ----------------
        # 卡片：8 个点
        card8 = RoundedRectangle(width=3.6, height=2.0, corner_radius=0.2,
                                 stroke_color=ACCENT, stroke_width=1.5,
                                 fill_color=PANEL, fill_opacity=0.9)
        card8.move_to(LEFT * 2.1 + DOWN * 0.6)
        t8a = Text("8 个点（咱们的小图）", font_size=SIZE_BODY, color=TEXT_MAIN)
        t8a.move_to(card8.get_center() + UP * 0.55)
        t8b = Text("8³ = 512 次", font_size=SIZE_BODY, color=ACCENT, weight=BOLD)
        t8b.move_to(card8.get_center() + DOWN * 0.35)

        # 卡片：1 万个路口
        card10k = RoundedRectangle(width=3.6, height=2.0, corner_radius=0.2,
                                   stroke_color=WARN, stroke_width=1.5,
                                   fill_color=PANEL, fill_opacity=0.9)
        card10k.move_to(RIGHT * 2.1 + DOWN * 0.6)
        t10a = Text("1 万个路口（一座城）", font_size=SIZE_BODY, color=TEXT_MAIN)
        t10a.move_to(card10k.get_center() + UP * 0.55)
        t10b = Text("10000³ = 10¹² 次", font_size=SIZE_BODY, color=WARN, weight=BOLD)
        t10b.move_to(card10k.get_center() + DOWN * 0.35)

        self.play(FadeIn(card8), FadeIn(t8a), FadeIn(t8b), run_time=0.7)
        self.wait(1.6)
        self.play(FadeIn(card10k), FadeIn(t10a), FadeIn(t10b), run_time=0.7)
        update_info_box(self, info, "8 点轻松，一万点要算一万亿次，根本扛不住", max_width=8.2)
        self.wait(3.2)

        # ---------------- 3. 导航只算一条线 ----------------
        update_info_box(self, info, "可导航只要：你现在 → 目的地，这一条线", max_width=8.2)
        self.wait(2.4)

        # 划掉"全算"，圈出"按需"
        cross = Cross(card10k, color=WARN, stroke_width=3)
        self.play(Create(cross), run_time=0.6)
        self.wait(0.8)

        use = Text("Dijkstra / A*：只按需算这一条",
                   font_size=SIZE_BODY, color=ACCENT, weight=BOLD)
        use.move_to(DOWN * 3.3)
        self.play(FadeIn(use, shift=UP * 0.2), run_time=0.7)
        update_info_box(self, info, "不用提前把全城所有点对都算出来", max_width=8.2)
        self.wait(2.6)

        # ---------------- 4. 结尾面板 ----------------
        self.play(FadeOut(info), run_time=0.5)
        panel = RoundedRectangle(width=8.2, height=1.7, corner_radius=0.25,
                                 stroke_color=PRIMARY, stroke_width=1.5,
                                 fill_color=PANEL, fill_opacity=0.9)
        panel.move_to(DOWN * 5.6)
        line1 = Text("全算一遍很爽，但绝大多数结果你用不上",
                     font_size=SIZE_BODY, color=TEXT_MAIN, weight=BOLD)
        line1.move_to(panel.get_center() + UP * 0.28)
        line2 = Text("下一条：最短 ≠ 最快，为什么导航推荐更长的路",
                     font_size=SIZE_TINY, color=TEXT_DIM)
        line2.move_to(panel.get_center() + DOWN * 0.45)
        self.play(FadeIn(panel), FadeIn(line1, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(line2, shift=UP * 0.2), run_time=0.5)
        self.wait(3.0)


if __name__ == "__main__":
    print("\n-------------- start --------------\n")

    print("\n--------------- end ---------------\n")
