# _*_ encoding: utf-8 _*_
# 文件: binary_search_love.py
# 时间: 2026/12/4_23:18
# 作者: GuanXK

"""
二分查找 · 通俗版（算法里的人生 系列 02）
=====================================================

框架沿用 A* 感情版：钩子 → 故事化推演 → 金句落点。
不再一上来讲 O(log n)，而是用"在一排已经排好条件的选项里找对人"做比喻，
让普通观众先被生活困境拉住，再顺带看懂二分查找为什么每次能砍掉一半。

比喻映射（画面上仍是有序数组 [2,5,8,12,16,23,38,45,56,72,91]，目标 38）：
    数组 = 一排"条件从低到高排好"的候选（比如收入/条件逐级递增）
    目标 38 = 你心里那条标准线
    逐个翻（顺序查找 O(n)）= 一个一个去试，问到最后才知道，累死还耽误人
    二分 = 每次只问中间那个：比我的标准高还是低？一句话直接排除一半
    mid = 你先问的那个"中间代表"
    L / R = 还没被排除的候选区间的左右边界

核心道理（结尾金句）：
    东西一旦排好序，就不用从头试到尾；
    会先问"中间那个"的人，一句话砍掉一半弯路。

画面分工（9:16 竖屏，逻辑坐标系 9 宽 x 16 高）：
  - 开头 3 秒：一句扎心钩子，不提算法
  - 中部：有序数组格子，mid 指针在上方，L/R 在下方，被排除的区间置红变暗
  - 底部信息框：每一步用大白话讲"这一步在找对象/找答案里意味着什么"
  - 结尾：命中后才出现复杂度对比，翻译成人生金句

渲染命令（在 aigc/ 目录下执行）：
    低清快速预览： manim -ql --disable_caching scenes/basic/binary_search_love.py BinarySearchLove
    高清出片：     manim -qh scenes/basic/binary_search_love.py BinarySearchLove
"""

import os
import sys

# 三级回退定位项目根目录，保证在 PyCharm / 终端、双机环境都能 import common
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from manim import *
from common.vertical import *
from common.palette import *
from common.helpers import *


class BinarySearchLove(Scene):
    def construct(self):
        # ==========================================================
        # 0. 钩子开场（0-3 秒）：先抛人生困境，不提算法
        # ==========================================================
        # 主钩子：拆两行居中，避免单行超出左右安全边被裁
        hook = VGroup(
            Text("为什么有的人找对象", font_size=SIZE_SUBTITLE,
                 color=TEXT_MAIN, weight=BOLD),
            Text("只问三句话就知道对不对？", font_size=SIZE_SUBTITLE,
                 color=TEXT_MAIN, weight=BOLD),
        ).arrange(DOWN, buff=0.25)
        hook.move_to(UP * 3.2)
        sub_hook = Text("不是会读心，是他先问中间那个",
                        font_size=SIZE_BODY, color=TEXT_DIM)
        sub_hook.move_to(UP * 1.6)
        self.play(FadeIn(hook, shift=DOWN * 0.4), run_time=0.7)
        self.play(FadeIn(sub_hook, shift=DOWN * 0.3), run_time=0.6)
        self.wait(1.6)
        self.play(FadeOut(hook), FadeOut(sub_hook), run_time=0.5)

        # ==========================================================
        # 1. 正题标题 + 比喻说明
        # ==========================================================
        title = make_title("找对人，其实是一次二分查找", font_size=44)
        subtitle = make_subtitle("条件排好序，问中间那个，一句话砍掉一半")
        self.play(FadeIn(title, shift=DOWN * 0.4), run_time=0.6)
        self.play(FadeIn(subtitle, shift=DOWN * 0.3), run_time=0.5)

        # 信息框：先把比喻讲清楚，再开始走
        info = make_info_box("候选已按条件从低到高排好，你心里有条标准线 38",
                             width=8.4, position=DOWN * 5.6)
        self.play(FadeIn(info), run_time=0.5)
        self.wait(1.0)

        # ==========================================================
        # 2. 准备数据：有序升序数组，目标值 38
        # ==========================================================
        data = [2, 5, 8, 12, 16, 23, 38, 45, 56, 72, 91]
        target = 38
        n = len(data)

        # 数组格子：11 个，cell_width=0.62，总宽约 7.82，居中
        cells = make_array(data, cell_width=0.62, gap=0.10, font_size=26)
        cells.move_to(UP * 2.2)
        self.play(FadeIn(cells, shift=UP * 0.3), run_time=0.8)

        # 三个游标：L/R 在格子下方，mid 在格子上方
        ptr_left = make_pointer("L", POINTER)
        ptr_right = make_pointer("R", POINTER)
        ptr_mid = make_pointer("mid", HIGHLIGHT)

        move_pointer(self, ptr_left, cells[0], direction=DOWN, run_time=0.6)
        move_pointer(self, ptr_right, cells[n - 1], direction=DOWN, run_time=0.6)
        self.add(ptr_left, ptr_right)

        # ==========================================================
        # 3. 第一轮：l=0, r=10，mid=5（值 23）
        #    38 > 23 → 中间这个条件太低，比他低的整片都不用看，往右找
        # ==========================================================
        l, r = 0, n - 1
        mid = (l + r) // 2  # mid = 5，对应值 23

        self.play(FadeIn(ptr_mid), run_time=0.3)
        move_pointer(self, ptr_mid, cells[mid], direction=UP, run_time=0.6)
        animate_highlight(self, cells[mid])
        update_info_box(self, info,
                        f"先问中间 {data[mid]}：比标准 {target} 低，"
                        f"比他低的整片都不用看")
        self.wait(0.8)

        # 左半 [0..mid] 逐个置红变暗，表示不再考虑
        for i in range(0, mid + 1):
            dim_cell(self, cells[i], run_time=0.18)

        l = mid + 1  # 收缩左边界：l = 6
        move_pointer(self, ptr_left, cells[l], direction=DOWN, run_time=0.6)
        self.wait(0.8)

        # ==========================================================
        # 4. 第二轮：l=6, r=10，mid=8（值 56）
        #    38 < 56 → 中间这个条件太高，比他高的整片都不用看，往左找
        # ==========================================================
        mid = (l + r) // 2  # mid = 8，对应值 56
        move_pointer(self, ptr_mid, cells[mid], direction=UP, run_time=0.6)
        animate_highlight(self, cells[mid])
        update_info_box(self, info,
                        f"再问中间 {data[mid]}：比标准 {target} 高，"
                        f"比他高的整片都不用看")
        self.wait(0.8)

        # 右半 [mid..r] 逐个置红变暗
        for i in range(mid, r + 1):
            dim_cell(self, cells[i], run_time=0.18)

        r = mid - 1  # 收缩右边界：r = 7
        move_pointer(self, ptr_right, cells[r], direction=DOWN, run_time=0.6)
        self.wait(0.8)

        # ==========================================================
        # 5. 第三轮：l=6, r=7，mid=6（值 38）→ 命中
        # ==========================================================
        mid = (l + r) // 2  # mid = 6，对应值 38
        move_pointer(self, ptr_mid, cells[mid], direction=UP, run_time=0.6)
        flash_cell(self, cells[mid])
        update_info_box(self, info, f"就是他！标准 {target}，只问 3 次，"
                                    f"没把 11 个人挨个问一遍")
        self.wait(1.2)

        # ==========================================================
        # 6. 收尾：把指针和信息框淡出，给结论 / 金句腾地方
        # ==========================================================
        self.play(FadeOut(ptr_mid), FadeOut(ptr_left), FadeOut(ptr_right),
                  FadeOut(info), run_time=0.5)

        # ==========================================================
        # 7. 复杂度对比：这时才露脸，翻译成人生
        # ==========================================================
        cmp_binary = VGroup(
            Text("二分查找", font_size=SIZE_BODY, color=TEXT_MAIN),
            MathTex("O(\\log n)", font_size=44, color=ACCENT),
        ).arrange(RIGHT, buff=0.4)

        cmp_linear = VGroup(
            Text("挨个试", font_size=SIZE_BODY, color=TEXT_MAIN),
            MathTex("O(n)", font_size=44, color=WARN),
        ).arrange(RIGHT, buff=0.4)

        conclusion = VGroup(cmp_binary, cmp_linear).arrange(RIGHT, buff=1.6)
        conclusion.move_to(DOWN * 3.0)
        self.play(FadeIn(conclusion, shift=UP * 0.3), run_time=0.6)

        note1 = Text("挨个问，问到最后才知道，时间和感情都耗光",
                     font_size=SIZE_TINY, color=WARN)
        note1.move_to(DOWN * 3.9)
        note2 = Text("条件一旦排好序，就不用从头试到尾",
                     font_size=SIZE_TINY, color=TEXT_DIM)
        note2.move_to(DOWN * 4.5)
        self.play(FadeIn(note1, shift=UP * 0.2), run_time=0.5)
        self.play(FadeIn(note2, shift=UP * 0.2), run_time=0.5)

        # 最后一句可截图转发的金句：半透明面板衬托，独占底部
        punch_panel = RoundedRectangle(width=8.4, height=1.5, corner_radius=0.25,
                                       stroke_color=ACCENT, stroke_width=1.5,
                                       fill_color=PANEL, fill_opacity=0.9)
        punch_panel.move_to(DOWN * 5.6)
        punch = Text("会先问中间那句话的人，少走一半弯路",
                     font_size=SIZE_BODY - 4, color=ACCENT, weight=BOLD)
        punch.move_to(punch_panel.get_center())
        self.play(FadeIn(punch_panel), FadeIn(punch, shift=UP * 0.3), run_time=0.7)
        self.wait(2.4)


if __name__ == "__main__":
    print("\n-------------- start --------------\n")

    print("\n--------------- end ---------------\n")
