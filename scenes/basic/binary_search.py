# _*_ encoding: utf-8 _*_
# 文件: binary_search.py
# 时间: 2026/12/4_23:18
# 作者: GuanXK

"""
二分查找（Binary Search）原理可视化
=====================================

场景：在一个有序升序数组里查找目标值 38。
核心思想：每次只看中间元素，根据大小比较直接排除一半区间，
        把 O(n) 的逐个查找压缩到 O(log n)。

画面分工（9:16 竖屏，逻辑坐标系 9 宽 x 16 高）：
    - 顶部 UP*6.5：大标题；UP*5.5：副标题
    - 中部 UP*2.2：一排数组格子
    - 格子上方：mid 指针（黄色）；格子下方：L、R 指针（橙色）
    - 底部 DOWN*5.6：信息框，实时显示当前比较结论
    - 命中后：底部弹出复杂度对比 O(log n) vs O(n)

渲染命令（在 aigc/ 目录下执行）：
    manim -qh scenes/basic/binary_search.py BinarySearch
    调试时把 -qh 换成 -ql 低清快速预览。
"""

import os
import sys

# 路径引导：无论从哪个目录启动 manim，都能找到项目根目录下的 common 包
# （脚本位于 aigc/scenes/basic/ 下，向上三层即为 aigc 根目录）
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from manim import *
# 竖屏配置必须在 manim 导入之后再引入，否则分辨率设置会被覆盖
from common.vertical import *
from common.palette import *
from common.helpers import *


class BinarySearch(Scene):
    def construct(self):
        # --------------------------------------------------------------
        # 0. 准备数据：有序升序数组，目标值 38
        # --------------------------------------------------------------
        data = [2, 5, 8, 12, 16, 23, 38, 45, 56, 72, 91]
        target = 38
        n = len(data)

        # --------------------------------------------------------------
        # 1. 标题区
        # --------------------------------------------------------------
        title = make_title("二分查找", font_size=52)
        subtitle = make_subtitle("有序数组里，每次猜中间，一半一半排除")
        self.play(FadeIn(title, shift=DOWN * 0.4), run_time=0.6)
        self.play(FadeIn(subtitle, shift=DOWN * 0.3), run_time=0.5)

        # --------------------------------------------------------------
        # 2. 数组格子：11 个格子，cell_width=0.62，总宽约 7.82，居中
        # --------------------------------------------------------------
        cells = make_array(data, cell_width=0.62, gap=0.10, font_size=26)
        cells.move_to(UP * 2.2)
        self.play(FadeIn(cells, shift=UP * 0.3), run_time=0.8)

        # --------------------------------------------------------------
        # 3. 三个游标指针：L / R 在格子下方，mid 在格子上方
        # --------------------------------------------------------------
        ptr_left = make_pointer("L", POINTER)
        ptr_right = make_pointer("R", POINTER)
        ptr_mid = make_pointer("mid", HIGHLIGHT)

        # 初始：L 指向最左，R 指向最右，先放进画面
        move_pointer(self, ptr_left, cells[0], direction=DOWN, run_time=0.6)
        move_pointer(self, ptr_right, cells[n - 1], direction=DOWN, run_time=0.6)
        self.add(ptr_left, ptr_right)

        # 底部信息框：开场说明
        info = make_info_box(f"目标 {target}，共 {n} 个元素；先看中间那个数",
                             width=8.2, position=DOWN * 5.6)
        self.play(FadeIn(info), run_time=0.5)
        self.wait(0.8)

        # --------------------------------------------------------------
        # 4. 第一轮：l=0, r=10，mid=5（值 23）
        #    38 > 23 → 目标在右半，排除左半 [0..5]
        # --------------------------------------------------------------
        l, r = 0, n - 1
        mid = (l + r) // 2  # mid = 5，对应值 23

        self.play(FadeIn(ptr_mid), run_time=0.3)
        move_pointer(self, ptr_mid, cells[mid], direction=UP, run_time=0.6)
        animate_highlight(self, cells[mid])
        update_info_box(self, info,
                        f"mid={data[mid]}，{target} > {data[mid]} → 排除左半，往右找")
        self.wait(0.6)

        # 把左半 [0..mid] 逐个置红变暗，表示不再考虑
        for i in range(0, mid + 1):
            dim_cell(self, cells[i], run_time=0.18)

        l = mid + 1  # 收缩左边界：l = 6
        move_pointer(self, ptr_left, cells[l], direction=DOWN, run_time=0.6)
        self.wait(0.6)

        # --------------------------------------------------------------
        # 5. 第二轮：l=6, r=10，mid=8（值 56）
        #    38 < 56 → 目标在左半，排除右半 [8..10]
        # --------------------------------------------------------------
        mid = (l + r) // 2  # mid = 8，对应值 56
        move_pointer(self, ptr_mid, cells[mid], direction=UP, run_time=0.6)
        animate_highlight(self, cells[mid])
        update_info_box(self, info,
                        f"mid={data[mid]}，{target} < {data[mid]} → 排除右半，往左找")
        self.wait(0.6)

        # 把右半 [mid..r] 逐个置红变暗
        for i in range(mid, r + 1):
            dim_cell(self, cells[i], run_time=0.18)

        r = mid - 1  # 收缩右边界：r = 7
        move_pointer(self, ptr_right, cells[r], direction=DOWN, run_time=0.6)
        self.wait(0.6)

        # --------------------------------------------------------------
        # 6. 第三轮：l=6, r=7，mid=6（值 38）→ 命中
        # --------------------------------------------------------------
        mid = (l + r) // 2  # mid = 6，对应值 38
        move_pointer(self, ptr_mid, cells[mid], direction=UP, run_time=0.6)
        flash_cell(self, cells[mid])
        update_info_box(self, info, f"命中！{target} 在索引 {mid}，只比较了 3 次")
        self.wait(1.0)

        # --------------------------------------------------------------
        # 7. 结论：复杂度对比 O(log n) vs O(n)
        # --------------------------------------------------------------
        cmp_binary = VGroup(
            Text("二分查找", font_size=SIZE_BODY, color=TEXT_MAIN),
            MathTex("O(\\log n)", font_size=44, color=ACCENT),
        ).arrange(RIGHT, buff=0.4)

        cmp_linear = VGroup(
            Text("顺序查找", font_size=SIZE_BODY, color=TEXT_MAIN),
            MathTex("O(n)", font_size=44, color=WARN),
        ).arrange(RIGHT, buff=0.4)

        conclusion = VGroup(cmp_binary, cmp_linear).arrange(RIGHT, buff=1.6)
        conclusion.move_to(DOWN * 3.2)
        self.play(FadeIn(conclusion, shift=UP * 0.3), run_time=0.6)

        # 收尾停留，方便观众看清结论
        self.wait(2.0)


if __name__ == "__main__":
    print("\n-------------- start --------------\n")

    print("\n--------------- end ---------------\n")
