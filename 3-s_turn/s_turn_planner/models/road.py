"""
S弯道路的数学定义和生成

道路参数定义:
- 使用曲率连续的曲线来定义S弯
- 采用clothoid(回旋曲线)或三次螺旋线来实现平滑过渡
"""

import numpy as np
from scipy.integrate import cumulative_trapezoid
from dataclasses import dataclass
from typing import Tuple


@dataclass
class SCurveParams:
    """S弯参数定义"""

    # 直线段长度
    straight_length_start: float = 20.0  # 起始直线段长度(m)
    straight_length_end: float = 20.0  # 结束直线段长度(m)

    # 第一个弯道(左转或右转)
    curve1_length: float = 30.0  # 第一段曲线长度(m)
    curve1_curvature_max: float = 0.05  # 第一段最大曲率(1/m), 正值表示左转

    # 过渡段(从第一个弯到第二个弯)
    transition_length: float = 20.0  # 过渡段长度(m)

    # 第二个弯道(与第一个弯方向相反)
    curve2_length: float = 30.0  # 第二段曲线长度(m)
    curve2_curvature_max: float = -0.05  # 第二段最大曲率(1/m), 负值表示右转

    # 道路宽度
    road_width: float = 3.5  # 道路宽度(m)

    # 采样点数
    num_points: int = 1000


class SCurveRoad:
    """S弯道路生成器"""

    def __init__(self, params: SCurveParams):
        self.params = params
        self.s = None  # 弧长参数
        self.x = None  # x坐标
        self.y = None  # y坐标
        self.theta = None  # 切线角度
        self.kappa = None  # 曲率

    def cubic_spiral_curvature(
        self,
        s: np.ndarray,
        s_start: float,
        s_end: float,
        kappa_start: float,
        kappa_end: float,
    ) -> np.ndarray:
        """
        三次多项式定义的曲率函数,保证C2连续性

        Args:
            s: 弧长参数数组
            s_start: 起始弧长
            s_end: 结束弧长
            kappa_start: 起始曲率
            kappa_end: 结束曲率

        Returns:
            曲率数组
        """
        L = s_end - s_start
        if L <= 0:
            return np.zeros_like(s)

        # 归一化参数 u ∈ [0, 1]
        u = (s - s_start) / L
        u = np.clip(u, 0, 1)

        # 三次多项式: κ(u) = a₀ + a₁u + a₂u² + a₃u³
        # 边界条件: κ(0)=κ_start, κ(1)=κ_end, κ'(0)=0, κ'(1)=0
        a0 = kappa_start
        a1 = 0
        a2 = 3 * (kappa_end - kappa_start)
        a3 = -2 * (kappa_end - kappa_start)

        kappa = a0 + a1 * u + a2 * u**2 + a3 * u**3
        return kappa

    def generate_road(
        self,
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        生成S弯道路

        Returns:
            s: 弧长数组
            x: x坐标数组
            y: y坐标数组
            theta: 切线角度数组
            kappa: 曲率数组
        """
        p = self.params

        # 计算总长度
        total_length = (
            p.straight_length_start
            + p.curve1_length
            + p.transition_length
            + p.curve2_length
            + p.straight_length_end
        )

        # 创建弧长参数数组
        s = np.linspace(0, total_length, p.num_points)

        # 计算各段的分界点
        s1 = p.straight_length_start
        s2 = s1 + p.curve1_length
        s3 = s2 + p.transition_length
        s4 = s3 + p.curve2_length

        # 初始化曲率数组
        kappa = np.zeros_like(s)

        # 第一段: 直线段
        mask1 = s <= s1
        kappa[mask1] = 0

        # 第二段: 第一个弯道 (0 -> kappa_max -> kappa_max -> 0)
        (s > s1) & (s <= s2)
        # 使用三次螺旋线,前半段从0增加到max,后半段从max减少到0
        s2_mid = (s1 + s2) / 2
        mask2a = (s > s1) & (s <= s2_mid)
        mask2b = (s > s2_mid) & (s <= s2)
        kappa[mask2a] = self.cubic_spiral_curvature(
            s[mask2a], s1, s2_mid, 0, p.curve1_curvature_max
        )
        kappa[mask2b] = self.cubic_spiral_curvature(
            s[mask2b], s2_mid, s2, p.curve1_curvature_max, 0
        )

        # 第三段: 过渡段 (0 -> 0)
        mask3 = (s > s2) & (s <= s3)
        kappa[mask3] = 0

        # 第四段: 第二个弯道 (0 -> kappa_min -> kappa_min -> 0)
        (s > s3) & (s <= s4)
        s4_mid = (s3 + s4) / 2
        mask4a = (s > s3) & (s <= s4_mid)
        mask4b = (s > s4_mid) & (s <= s4)
        kappa[mask4a] = self.cubic_spiral_curvature(
            s[mask4a], s3, s4_mid, 0, p.curve2_curvature_max
        )
        kappa[mask4b] = self.cubic_spiral_curvature(
            s[mask4b], s4_mid, s4, p.curve2_curvature_max, 0
        )

        # 第五段: 结束直线段
        mask5 = s > s4
        kappa[mask5] = 0

        # 通过曲率积分计算切线角度
        # θ(s) = θ₀ + ∫κ(s)ds
        theta = cumulative_trapezoid(kappa, s, initial=0)

        # 通过角度积分计算位置
        # x(s) = x₀ + ∫cos(θ(s))ds
        # y(s) = y₀ + ∫sin(θ(s))ds
        x = cumulative_trapezoid(np.cos(theta), s, initial=0)
        y = cumulative_trapezoid(np.sin(theta), s, initial=0)

        # 保存结果
        self.s = s
        self.x = x
        self.y = y
        self.theta = theta
        self.kappa = kappa

        return s, x, y, theta, kappa
