# _*_ coding: utf-8 _*_
# @Time     : 2026/12/14 09:50
# @Author   : GuanXK
# @File     : graph_data.py

# -*- coding: utf-8 -*-
"""
common/graph_data.py
统一带权图数据，EP01~EP04 全部复用
修改说明：H-T 权重由9改为12，贪心路线代价变大，形成明显陷阱对比
节点：S,A,B,C,D,E,F,G,H,T
边为无向带权边，权重 = 通行时间（分钟）
ManimCE 0.19.1
"""
import numpy as np

# 节点坐标（适配 16:9 横屏画布 x:[-8,8], y:[-4.5,4.5]）
NODE_POS = {
    "S": (-5.0, -1.0),
    "A": (-3.5, 1.0),
    "B": (-3.0, -2.0),
    "C": (-2.0, -3.0),
    "D": (-2.0, 2.2),
    "E": (-0.8, -0.8),
    "F": (0.2, -2.4),
    "G": (1.8, -3.1),
    "H": (0.0, 1.6),
    "T": (4.0, -1.2)
}

# 无向边列表 (u, v, weight)
# 改动：H-T 由 9 -> 12，贪心路径代价上升，和最优路径拉开差距
EDGE_LIST = [
    ("S", "A", 4),
    ("S", "B", 2),
    ("S", "C", 7),
    ("A", "D", 1),
    ("A", "E", 12),
    ("B", "E", 3),
    ("B", "F", 11),
    ("C", "F", 2),
    ("C", "G", 5),
    ("D", "H", 8),
    ("E", "H", 2),
    ("E", "T", 14),
    ("F", "G", 3),
    ("F", "T", 6),
    ("G", "T", 4),
    ("H", "T", 12)
]


def get_node_pos(name):
    return np.array([NODE_POS[name][0], NODE_POS[name][1], 0])


def build_edge_dict():
    """构建边索引字典 key=(u,v) 保证u<v，方便动画查找边对象"""
    ed = dict()
    for u, v, w in EDGE_LIST:
        key = (u, v) if u < v else (v, u)
        ed[key] = w
    return ed


EDGE_DICT = build_edge_dict()

# 预定义两条关键路径
# 贪心路径：S -> B -> E -> H -> T
GREEDY_PATH = ["S", "B", "E", "H", "T"]
# 全局最优路径：S -> C -> F -> G -> T
OPTIMAL_PATH = ["S", "C", "F", "G", "T"]

# 代价预计算
GREEDY_COST = 2 + 3 + 2 + 12
OPTIMAL_COST = 7 + 2 + 3 + 4

if __name__ == "__main__":
    print("\n---------------- start ----------------\n")

    print(f"贪心路径总代价 = {GREEDY_COST}")
    print(f"最优路径总代价 = {OPTIMAL_COST}")

    print("\n----------------- end -----------------\n")
