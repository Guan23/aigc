# -*- coding: utf-8 -*-
# @Time     : 2026/12/16
# @Author   : GuanXK
# @File     : graph_data.py
"""
common/graph_data.py
统一带权图数据，EP01~EP04 全部复用
【改动说明】
1. 保留你原版所有边、贪心路径、最优路径、预计算代价、build_edge_dict
2. 仅修改 NODE_POS：整体向上平移，适配16:9横屏，避免图太靠下遮挡底部提示文字
3. H-T 权重仍然是12，维持贪心陷阱对比效果不变
节点：S,A,B,C,D,E,F,G,H,T
边为无向带权边，权重 = 通行时间（分钟）
ManimCE 0.19.1
"""
import numpy as np

# 节点坐标【仅y全部+1.3，x不变，拓扑完全不变，适配16:9 [-8,8] x [-4.5,4.5]】
X_OFF, Y_OFF = 0, 0
NODE_POS = {
    "S": (-5.0 + X_OFF, -0.5 + Y_OFF),
    "A": (-3.8 + X_OFF, 1.6 + Y_OFF),
    "B": (-3.2 + X_OFF, -0.7 + Y_OFF),
    "C": (-1.8 + X_OFF, -2.2 + Y_OFF),
    "D": (-2.0 + X_OFF, 2.0 + Y_OFF),
    "E": (-0.8 + X_OFF, 0.5 + Y_OFF),
    "F": (0.2 + X_OFF, -1.0 + Y_OFF),
    "G": (3.0 + X_OFF, -2.0 + Y_OFF),
    "H": (1.0 + X_OFF, 1.8 + Y_OFF),
    "T": (3.4 + X_OFF, 0.1 + Y_OFF)
}

# 无向边列表 (u, v, weight)
# 原版完整保留：H-T 由 9 -> 12，贪心路径代价上升，和最优路径拉开差距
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


def get_node_pos(name, x_off=0, y_off=0):
    return np.array([NODE_POS[name][0] + x_off, NODE_POS[name][1] + y_off, 0])


def build_edge_dict():
    """构建边索引字典 key=(u,v) 保证u<v，方便动画查找边对象"""
    ed = dict()
    for u, v, w in EDGE_LIST:
        key = (u, v) if u < v else (v, u)
        ed[key] = w
    return ed


EDGE_DICT = build_edge_dict()

# 预定义两条关键路径
# 贪心路径：S -> B -> E -> T
GREEDY_PATH = ["S", "B", "E", "T"]
# 全局最优路径：S -> C -> G -> T
OPTIMAL_PATH = ["S", "C", "G", "T"]

# 代价预计算
GREEDY_COST = 2 + 3 + 14
OPTIMAL_COST = 7 + 5 + 4

if __name__ == "__main__":
    print("\n---------------- start ----------------\n")

    print(f"贪心路径总代价 = {GREEDY_COST}")
    print(f"最优路径总代价 = {OPTIMAL_COST}")

    print("\n----------------- end -----------------\n")
