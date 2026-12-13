# _*_ encoding: utf-8 _*_
# 文件: astar_love_long
# 时间: 2026/12/13_16:28
# 作者: GuanXK


# -*- coding: utf-8 -*-
"""
A* 最短路径 · 感情/人生通俗版【加长讲透版】（算法里的人生 系列 01）
=====================================================================
本文件是 astar_love.py 的加长版，不覆盖原版。
原版约 33 秒，内容一闪而过；本版目标 100~120 秒，专门照顾第一次看的小白：
  1. 钩子放慢，多停；
  2. 单独一页先讲清 g / h / f 是什么、开放表 / 关闭表是什么，再开始走；
  3. 每一步拆成「高亮边 → 算已经付出 g → 算心里向往 h → 算综合分 f → 放进考虑」，
     每个关键数字单独停留，信息框把算式用人话念出来；
  4. 节点 badge 同时显示 g / h / f（原版只显示 f，小白看不懂综合分怎么来的）。

比喻映射（节点仍用 S/A/C/B/D/G 的技术标注，信息框讲人话）：
    S = 此刻的你（起点）
    G = 你想去的那种生活 / 对的人（终点）
    g = 你已经实实在在走过、付出的代价（沉没成本 / 现实代价）
    h = 你心里对终点的向往程度（理想、方向感，越小越接近）
    f = g + h = 综合分：既看已经付出多少，也看还离目标多远
    开放表 = 现在还在考虑的选项
    关闭表 = 已经想清楚、不再回头的选择

核心道理（结尾金句）：
    只盯着已经付出的（g），容易在错的路上越陷越深；
    只盯着心里的理想（h），容易空想翻车。
    成熟的选择 = 不辜负走过的路（g），也不忘记想去的方向（h）。

渲染命令（在 aigc/ 目录下执行）：
    低清快速预览： manim -ql --disable_caching scenes/basic/astar_love_long.py AStarLoveLong
    高清出片：     manim -qh scenes/basic/astar_love_long.py AStarLoveLong
"""

import os
import sys

# 三级回退定位项目根目录，保证在 PyCharm / 终端、双机环境都能 import common
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from manim import *
from common.vertical import *
from common.palette import *
from common.helpers import *


class AStarLoveLong(Scene):
    def construct(self):
        # ==========================================================
        # 0. 钩子开场（放慢，约 8 秒）：先抛人生困境，不提算法
        # ==========================================================
        # 主钩子拆两行居中，避免单行超出左右安全边被裁
        hook = VGroup(
            Text("为什么有的人找对象", font_size=SIZE_SUBTITLE,
                 color=TEXT_MAIN, weight=BOLD),
            Text("可以一路避开错的人？", font_size=SIZE_SUBTITLE,
                 color=TEXT_MAIN, weight=BOLD),
        ).arrange(DOWN, buff=0.25)
        hook.move_to(UP * 3.2)
        sub_hook = Text("并非运气好，而是他心里有一个综合分",
                        font_size=SIZE_BODY, color=TEXT_DIM)
        sub_hook.move_to(UP * 1.6)
        self.play(FadeIn(hook, shift=DOWN * 0.4), run_time=0.9)
        self.wait(1.2)
        self.play(FadeIn(sub_hook, shift=DOWN * 0.3), run_time=0.8)
        self.wait(2.2)
        self.play(FadeOut(hook), FadeOut(sub_hook), run_time=0.6)

        # ==========================================================
        # 1. 正题标题
        # ==========================================================
        title = make_title("找对人，其实是一道 A* 选择题", font_size=44)
        subtitle = make_subtitle("g 是你已经付出的，h 是你心里向往的")
        self.play(FadeIn(title, shift=DOWN * 0.4), run_time=0.7)
        self.play(FadeIn(subtitle, shift=DOWN * 0.3), run_time=0.6)
        self.wait(1.4)

        # ==========================================================
        # 2. 概念讲解页（约 18 秒）：先把 g / h / f、两表讲清楚
        #    这一页不画地图，只用三张卡片把概念钉进脑子里
        # ==========================================================
        # 卡片 1：g = 已经付出
        card_g = self._concept_card(
            title="g  已经付出",
            lines=["你实实在在走过、付出的代价",
                   "时间、精力、妥协，已经收不回",
                   "走得越远，g 越大"],
            color=PRIMARY,
        )
        # 卡片 2：h = 心里向往
        card_h = self._concept_card(
            title="h  心里向往",
            lines=["你离想要的生活还有多远的感觉",
                   "越小代表越接近目标",
                   "是方向感，不是已经付出的"],
            color=SECONDARY,
        )
        # 卡片 3：f = g + h 综合分
        card_f = self._concept_card(
            title="f = g + h  综合分",
            lines=["既看已经付出多少，也看还离目标多远",
                   "每次优先挑综合分 f 最小的那个",
                   "这就是 A* 的选择规则"],
            color=HIGHLIGHT,
        )
        cards = VGroup(card_g, card_h, card_f).arrange(DOWN, buff=0.55)
        cards.move_to(UP * 0.2)
        cards.scale_to_fit_width(7.6)

        self.play(FadeIn(card_g, shift=RIGHT * 0.3), run_time=0.8)
        self.wait(2.0)
        self.play(FadeIn(card_h, shift=RIGHT * 0.3), run_time=0.8)
        self.wait(2.0)
        self.play(FadeIn(card_f, shift=RIGHT * 0.3), run_time=0.8)
        self.wait(2.4)

        # 两表说明，放在卡片下方
        table_note = VGroup(
            Text("还在考虑 = 开放表", font_size=SIZE_TINY, color=HIGHLIGHT),
            Text("已经想清楚 = 关闭表", font_size=SIZE_TINY, color=VISITED),
        ).arrange(DOWN, buff=0.2)
        table_note.move_to(DOWN * 5.2)
        self.play(FadeIn(table_note, shift=UP * 0.2), run_time=0.6)
        self.wait(2.0)

        # 概念页整体退场，连同开场标题/副标题一起淡出，避免与建图页标题叠字
        self.play(FadeOut(cards), FadeOut(table_note),
                  FadeOut(title), FadeOut(subtitle), run_time=0.6)

        # ==========================================================
        # 3. 建图：6 个节点的小图（坐标与原版一致，已验证不压边）
        # ==========================================================
        title2 = make_title("找对人，其实是一道 A* 选择题", font_size=44)
        subtitle2 = make_subtitle("S 是此刻的你，G 是你想要的生活")
        self.play(FadeIn(title2), FadeIn(subtitle2), run_time=0.6)

        # 信息框：先说明这张图
        info = make_info_box("这张图是你眼前的选择：每条路都标了要付出多少，"
                             "你要挑一条总代价最小的走到 G",
                             width=8.4, position=DOWN * 6.1)
        self.play(FadeIn(info), run_time=0.6)
        self.wait(1.8)

        pos = {
            "S": np.array([-3.0, 1.4, 0]),
            "A": np.array([-1.1, 2.6, 0]),
            "C": np.array([-1.3, -0.4, 0]),
            "B": np.array([1.0, 2.4, 0]),
            "D": np.array([1.2, -0.2, 0]),
            "G": np.array([2.9, 1.5, 0]),
        }
        # 边权 = 走这条路要付出的现实代价（时间、精力、妥协）
        edges = [
            ("S", "A", 4),
            ("S", "C", 2),
            ("A", "B", 5),
            ("C", "D", 3),
            ("B", "G", 4),
            ("D", "G", 4),
            ("A", "D", 6),
            ("C", "B", 8),
        ]
        # h = 心里离理想还有多远的感觉（越小越接近想要的生活）
        h = {"S": 7, "A": 5, "C": 6, "B": 3, "D": 4, "G": 0}

        # 建节点：S、G 用强调色，其余主色
        nodes = {}
        for name, p in pos.items():
            color = ACCENT if name in ("S", "G") else PRIMARY
            n = make_graph_node(name, p, radius=0.5, fill_color=color)
            nodes[name] = n
            self.add(n)
        # 建边
        edge_objs = {}
        for u, v, w in edges:
            e = make_edge(nodes[u], nodes[v], weight=w)
            edge_objs[(u, v)] = e
            edge_objs[(v, u)] = e
            self.add(e)

        # 开放表 / 关闭表 底部双栏（左：还在考虑；右：已经想清楚）
        # 整体下移到更靠下的位置，避免和中部节点的数值 badge 撞在一起
        open_box = RoundedRectangle(width=3.7, height=2.5, corner_radius=0.2,
                                    stroke_color=HIGHLIGHT, stroke_width=1.5,
                                    fill_color=PANEL, fill_opacity=0.85)
        open_box.move_to(LEFT * 2.05 + DOWN * 3.9)
        open_title = Text("还在考虑", font_size=SIZE_TINY, color=HIGHLIGHT)
        open_title.move_to(open_box.get_top() + UP * 0.45)
        close_box = RoundedRectangle(width=3.7, height=2.5, corner_radius=0.2,
                                     stroke_color=VISITED, stroke_width=1.5,
                                     fill_color=PANEL, fill_opacity=0.85)
        close_box.move_to(RIGHT * 2.05 + DOWN * 3.9)
        close_title = Text("已经想清楚", font_size=SIZE_TINY, color=VISITED)
        close_title.move_to(close_box.get_top() + UP * 0.45)
        self.play(FadeIn(open_box), FadeIn(open_title),
                  FadeIn(close_box), FadeIn(close_title), run_time=0.6)

        # 每个节点下方挂三值 badge：g / h / f
        badges = {}

        # ==========================================================
        # 4. A* 逐步模拟（手写确定步骤，每步拆开算 g、h、f）
        # ==========================================================
        g = {"S": 0}
        parent = {}

        def show_badge(name, gv, hv, fv, color=HIGHLIGHT):
            """节点下方三值 badge：g / h / f 分行显示。"""
            text = f"g={gv} h={hv}\nf={fv}"
            if name in badges:
                badges[name] = replace_badge(
                    self, badges[name], text, color=color, run_time=0.4)
            else:
                b = make_node_badge(nodes[name], text, color=color,
                                    offset=DOWN * 0.78)
                badges[name] = b
                self.add(b)

        show_badge("S", g["S"], h["S"], g["S"] + h["S"], color=HIGHLIGHT)
        open_list = ["S"]
        closed_list = []

        def fmt(node):
            """列表里显示：节点名 + 综合分 f。"""
            fv = g[node] + h[node]
            return f"{node} 综合{fv}"

        # 列表项作为独立顶层 mobject，扁平记录，刷新逐个 remove（0.19 可靠）
        self._list_items = []

        def render_lists(open_items, closed_items):
            """刷新底部两栏列表文字：先全部移除旧项再重画，杜绝叠字。"""
            for it in self._list_items:
                self.remove(it)
            self._list_items = []
            for i, it in enumerate(open_items):
                t = Text(fmt(it), font_size=SIZE_TINY, color=HIGHLIGHT)
                t.move_to(open_box.get_center() + UP * 0.1 - DOWN * 0.45 * i)
                self.add(t)
                self._list_items.append(t)
            for i, it in enumerate(closed_items):
                t = Text(fmt(it), font_size=SIZE_TINY, color=VISITED)
                t.move_to(close_box.get_center() + UP * 0.1 - DOWN * 0.45 * i)
                self.add(t)
                self._list_items.append(t)

        render_lists(open_list, closed_list)

        def relax(u, v, w):
            """从 u 走到 v，若这条路更省现实代价就更新 g，并刷新三值 badge。"""
            tentative = g[u] + w
            if v not in g or tentative < g[v]:
                g[v] = tentative
                parent[v] = u
                fv = tentative + h[v]
                show_badge(v, g[v], h[v], fv, color=HIGHLIGHT)
                return True
            return False

        def step_highlight(edge_key, talk, wait=1.8):
            """高亮一条边，信息框讲一句，停留足够时间。"""
            e = edge_objs[edge_key]
            self.play(e[0].animate.set_stroke_color(HIGHLIGHT).set_stroke_width(4),
                      run_time=0.5)
            update_info_box(self, info, talk)
            self.wait(wait)

        # ---- 步骤 1：从此刻的你 S 出发，看两个眼前选项 ----
        update_info_box(self, info, "先从此刻的你 S 出发。起点还没付出，所以 g=0；"
                                    "心里离理想还远，h=7，综合 f=0+7=7")
        set_node_color(nodes["S"], VISITED, text_color=TEXT_MAIN, opacity=0.3)
        closed_list.append("S")
        open_list.remove("S")
        render_lists(open_list, closed_list)
        self.wait(2.0)

        # 看 A：边 S-A 权 4
        step_highlight(
            ("S", "A"),
            "先看 A：走过去要付出 4。g=0+4=4，h=5，综合 f=4+5=9，放进‘还在考虑’",
            wait=2.2)
        relax("S", "A", 4)
        open_list.append("A")
        render_lists(open_list, closed_list)
        self.wait(1.6)

        # 看 C：边 S-C 权 2
        step_highlight(
            ("S", "C"),
            "再看 C：走过去只要付出 2。g=0+2=2，h=6，综合 f=2+6=8，也放进考虑",
            wait=2.2)
        relax("S", "C", 2)
        open_list.append("C")
        render_lists(open_list, closed_list)
        self.wait(1.6)

        # ---- 步骤 2：综合分 C=8 最低，先认真看 C ----
        update_info_box(self, info, "现在考虑表里 A=9、C=8。A* 永远先挑综合分最小的，"
                                    "所以先看 C——不是最光鲜，却最划算")
        set_node_color(nodes["C"], VISITED, text_color=TEXT_MAIN, opacity=0.3)
        closed_list.append("C")
        open_list.remove("C")
        render_lists(open_list, closed_list)
        self.wait(2.2)

        # C -> D 权 3
        step_highlight(
            ("C", "D"),
            "从 C 走到 D 只要再付 3。g=2+3=5，h=4，综合 f=5+4=9，越走越顺",
            wait=2.2)
        relax("C", "D", 3)
        if "D" not in open_list and "D" not in closed_list:
            open_list.append("D")
        render_lists(open_list, closed_list)
        self.wait(1.6)

        # C -> B 权 8
        step_highlight(
            ("C", "B"),
            "C 硬拐去 B 要付 8。g=2+8=10，h=3，综合 f=10+3=13，太远，不划算",
            wait=2.2)
        relax("C", "B", 8)
        if "B" not in open_list and "B" not in closed_list:
            open_list.append("B")
        render_lists(open_list, closed_list)
        self.wait(1.6)

        # ---- 步骤 3：A、D 并列综合 9，先看 A ----
        update_info_box(self, info, "现在 A 和 D 并列综合 9，先看 A。它当初要的代价更高，"
                                    "看看它能通向哪里")
        set_node_color(nodes["A"], VISITED, text_color=TEXT_MAIN, opacity=0.3)
        closed_list.append("A")
        open_list.remove("A")
        render_lists(open_list, closed_list)
        self.wait(2.2)

        # A -> B 权 5
        step_highlight(
            ("A", "B"),
            "A 到 B 还要再付 5。g=4+5=9，h=3，综合 f=9+3=12，绕远了",
            wait=2.0)
        relax("A", "B", 5)
        if "B" not in open_list and "B" not in closed_list:
            open_list.append("B")
        render_lists(open_list, closed_list)
        self.wait(1.5)

        # A -> D 权 6
        step_highlight(
            ("A", "D"),
            "A 去 D 要付 6，g=4+6=10，比走 C 过来的 g=5 更大，不更新，放弃这条路",
            wait=2.2)
        relax("A", "D", 6)  # 不会更新 g[D]，因为 10 > 5
        render_lists(open_list, closed_list)
        self.wait(1.6)

        # ---- 步骤 4：取 D，通往终点 G ----
        update_info_box(self, info, "轮到 D：走 C 过来的路最省，g=5，再往前就是想要的生活")
        set_node_color(nodes["D"], VISITED, text_color=TEXT_MAIN, opacity=0.3)
        closed_list.append("D")
        open_list.remove("D")
        render_lists(open_list, closed_list)
        self.wait(2.0)

        step_highlight(
            ("D", "G"),
            "D 到 G 再付 4。g=5+4=9，h=0，综合 f=9+0=9，终点 G 出现了",
            wait=2.2)
        relax("D", "G", 4)
        open_list.append("G")
        render_lists(open_list, closed_list)
        self.wait(1.8)

        # ---- 步骤 5：到达 G ----
        update_info_box(self, info, "取出 G，到了！回头看看这一路是怎么走过来的")
        set_node_color(nodes["G"], ACCENT, text_color=ACCENT, opacity=0.4)
        closed_list.append("G")
        open_list.remove("G")
        render_lists(open_list, closed_list)
        self.wait(2.0)

        # ==========================================================
        # 5. 回溯最短路径 S -> C -> D -> G
        # ==========================================================
        path_edges = [("G", "D"), ("D", "C"), ("C", "S")]
        for u, v in path_edges:
            e = edge_objs[(u, v)]
            self.play(e[0].animate.set_stroke_color(ACCENT).set_stroke_width(6),
                      run_time=0.7)
            self.wait(0.6)
        for name in ["S", "C", "D", "G"]:
            set_node_color(nodes[name], ACCENT, text_color=ACCENT, opacity=0.4)
        update_info_box(self, info, "最优路线：S→C→D→G，总共只付出 g=9，没走冤枉路")
        self.wait(2.4)

        # 收尾前把双栏表和列表淡出，给公式 / 金句腾出下方空间
        for it in self._list_items:
            self.remove(it)
        self._list_items = []
        self.play(FadeOut(open_box), FadeOut(open_title),
                  FadeOut(close_box), FadeOut(close_title),
                  FadeOut(info), run_time=0.6)

        # ==========================================================
        # 6. 金句落点：公式 f=g+h 这时才出现，翻译成人生
        # ==========================================================
        formula = VGroup(
            Text("综合分 = ", font_size=SIZE_BODY, color=TEXT_MAIN),
            MathTex("g", font_size=36, color=PRIMARY),
            Text(" 已付出 + ", font_size=SIZE_BODY, color=TEXT_MAIN),
            MathTex("h", font_size=36, color=SECONDARY),
            Text(" 心里方向", font_size=SIZE_BODY, color=TEXT_MAIN),
        ).arrange(RIGHT, buff=0.18)
        formula.move_to(DOWN * 3.0)
        self.play(FadeIn(formula, shift=UP * 0.3), run_time=0.8)
        self.wait(1.6)

        note1 = Text("只看已经付出的，会在错的路上越陷越深（沉没成本）",
                     font_size=SIZE_TINY, color=WARN)
        note1.move_to(DOWN * 3.9)
        note2 = Text("只看心里想要的，容易空想翻车",
                     font_size=SIZE_TINY, color=TEXT_DIM)
        note2.move_to(DOWN * 4.5)
        self.play(FadeIn(note1, shift=UP * 0.2), run_time=0.6)
        self.wait(1.2)
        self.play(FadeIn(note2, shift=UP * 0.2), run_time=0.6)
        self.wait(1.6)

        # 最后一句可截图转发的金句：半透明面板衬托，独占底部
        punch_panel = RoundedRectangle(width=8.4, height=1.5, corner_radius=0.25,
                                       stroke_color=ACCENT, stroke_width=1.5,
                                       fill_color=PANEL, fill_opacity=0.9)
        punch_panel.move_to(DOWN * 5.6)
        punch = Text("好的选择：不辜负走过的路，也不忘记想去的方向",
                     font_size=SIZE_BODY - 4, color=ACCENT, weight=BOLD)
        punch.move_to(punch_panel.get_center())
        self.play(FadeIn(punch_panel), FadeIn(punch, shift=UP * 0.3), run_time=0.8)
        self.wait(3.0)

    # ------------------------------------------------------------------
    # 工具：概念讲解页的一张卡片
    # ------------------------------------------------------------------
    def _concept_card(self, title, lines, color):
        """一张竖排概念卡片：标题条 + 三行说明，返回 VGroup。"""
        head = Text(title, font_size=SIZE_BODY, color=color, weight=BOLD)
        body = VGroup(*[
            Text(line, font_size=SIZE_TINY, color=TEXT_MAIN) for line in lines
        ]).arrange(DOWN, buff=0.18)
        card = VGroup(head, body).arrange(DOWN, buff=0.25)
        box = RoundedRectangle(width=7.6, height=2.0, corner_radius=0.2,
                               stroke_color=color, stroke_width=1.5,
                               fill_color=PANEL, fill_opacity=0.85)
        card.move_to(box.get_center())
        group = VGroup(box, card)
        return group


if __name__ == "__main__":
    print("\n-------------- start --------------\n")

    print("\n--------------- end ---------------\n")
