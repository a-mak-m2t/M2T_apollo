"""道路可视化工具"""

import numpy as np
import matplotlib.pyplot as plt

from ..models.road import SCurveRoad


class RoadVisualizer:
    """S弯道路可视化器"""

    def __init__(self, road: SCurveRoad):
        self.road = road

    def plot_road(self, figsize=(15, 10)) -> plt.Figure:
        """绘制S弯道路的多个视图"""
        if self.road.s is None:
            self.road.generate_road()

        fig, axes = plt.subplots(2, 2, figsize=figsize)

        # 1. 道路平面图 (x-y)
        self._plot_road_plan_view(axes[0, 0])

        # 2. 曲率随弧长变化 (κ-s)
        self._plot_curvature_profile(axes[0, 1])

        # 3. 切线角度随弧长变化 (θ-s)
        self._plot_heading_profile(axes[1, 0])

        # 4. 曲率半径随弧长变化 (R-s)
        self._plot_radius_profile(axes[1, 1])

        plt.tight_layout()
        return fig

    def _plot_road_plan_view(self, ax):
        """绘制道路平面图"""
        # 计算道路边界线
        half_width = self.road.params.road_width / 2

        # 计算左右边界点
        left_x = self.road.x - half_width * np.sin(self.road.theta)
        left_y = self.road.y + half_width * np.cos(self.road.theta)
        right_x = self.road.x + half_width * np.sin(self.road.theta)
        right_y = self.road.y - half_width * np.cos(self.road.theta)

        # 绘制道路边界(填充区域)
        ax.fill(
            np.concatenate([left_x, right_x[::-1]]),
            np.concatenate([left_y, right_y[::-1]]),
            color="lightgray",
            alpha=0.5,
            label="Road area",
        )

        # 绘制边界线
        ax.plot(left_x, left_y, "k--", linewidth=1.5, alpha=0.7, label="Road boundary")
        ax.plot(right_x, right_y, "k--", linewidth=1.5, alpha=0.7)

        # 绘制中心线
        ax.plot(self.road.x, self.road.y, "b-", linewidth=2, label="Centerline")
        ax.plot(
            self.road.x[0], self.road.y[0], "go", markersize=10, label="Start", zorder=5
        )
        ax.plot(
            self.road.x[-1],
            self.road.y[-1],
            "ro",
            markersize=10,
            label="End",
            zorder=5,
        )

        # 绘制道路方向箭头
        step = len(self.road.x) // 10
        for i in range(0, len(self.road.x), step):
            dx = 2 * np.cos(self.road.theta[i])
            dy = 2 * np.sin(self.road.theta[i])
            ax.arrow(
                self.road.x[i],
                self.road.y[i],
                dx,
                dy,
                head_width=1,
                head_length=0.5,
                fc="red",
                ec="red",
                alpha=0.6,
                zorder=4,
            )

        ax.set_xlabel("X (m)", fontsize=12)
        ax.set_ylabel("Y (m)", fontsize=12)
        ax.set_title("Road Plan View", fontsize=14, fontweight="bold")
        ax.grid(True, alpha=0.3)
        ax.axis("equal")
        ax.legend(loc="upper left", fontsize=9)

    def _plot_curvature_profile(self, ax):
        """绘制曲率分布"""
        ax.plot(self.road.s, self.road.kappa, "r-", linewidth=2)
        ax.axhline(y=0, color="k", linestyle="--", alpha=0.3)
        ax.fill_between(self.road.s, 0, self.road.kappa, alpha=0.3)
        ax.set_xlabel("Arc length s (m)", fontsize=12)
        ax.set_ylabel("Curvature κ (1/m)", fontsize=12)
        ax.set_title("Curvature Profile", fontsize=14, fontweight="bold")
        ax.grid(True, alpha=0.3)

        # 添加参数标注
        p = self.road.params
        ax.text(
            0.02,
            0.98,
            f"Road width: {p.road_width:.1f} m\n"
            f"Max curvature 1: {p.curve1_curvature_max:.4f} 1/m\n"
            f"Max curvature 2: {p.curve2_curvature_max:.4f} 1/m\n"
            f"Curve 1 length: {p.curve1_length:.1f} m\n"
            f"Curve 2 length: {p.curve2_length:.1f} m",
            transform=ax.transAxes,
            fontsize=10,
            verticalalignment="top",
            bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.5),
        )

    def _plot_heading_profile(self, ax):
        """绘制切线角度分布"""
        ax.plot(self.road.s, np.degrees(self.road.theta), "g-", linewidth=2)
        ax.axhline(y=0, color="k", linestyle="--", alpha=0.3)
        ax.set_xlabel("Arc length s (m)", fontsize=12)
        ax.set_ylabel("Heading angle θ (deg)", fontsize=12)
        ax.set_title(
            "Heading Angle Profile", fontsize=14, fontweight="bold"
        )
        ax.grid(True, alpha=0.3)

    def _plot_radius_profile(self, ax):
        """绘制曲率半径分布"""
        # 避免除以零
        radius = np.divide(
            1.0,
            np.abs(self.road.kappa),
            out=np.full_like(self.road.kappa, np.inf),
            where=np.abs(self.road.kappa) > 1e-6,
        )
        radius = np.clip(radius, 0, 500)  # 限制显示范围
        ax.plot(self.road.s, radius, "m-", linewidth=2)
        ax.set_xlabel("Arc length s (m)", fontsize=12)
        ax.set_ylabel("Radius of curvature R (m)", fontsize=12)
        ax.set_title(
            "Radius of Curvature", fontsize=14, fontweight="bold"
        )
        ax.grid(True, alpha=0.3)
        ax.set_ylim([0, 500])
