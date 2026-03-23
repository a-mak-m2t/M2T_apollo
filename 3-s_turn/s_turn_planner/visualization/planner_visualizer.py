"""路径规划可视化工具"""

import numpy as np
import matplotlib.pyplot as plt
from typing import List, Optional

from ..models.trajectory import TrajectoryPoint
from ..models.vehicle import VehicleParams
from ..models.road import SCurveRoad


class PlannerVisualizer:
    """路径规划结果可视化器"""

    def __init__(self, road: SCurveRoad, vehicle: VehicleParams):
        self.road = road
        self.vehicle = vehicle

    def visualize_planning(
        self,
        trajectory: List[TrajectoryPoint],
        s_samples: Optional[np.ndarray] = None,
        l_dp: Optional[np.ndarray] = None,
        l_smooth: Optional[np.ndarray] = None,
    ) -> plt.Figure:
        """
        可视化规划结果

        Args:
            trajectory: 规划的轨迹
            s_samples: DP采样点 (可选)
            l_dp: DP路径 (可选)
            l_smooth: 优化后路径 (可选)

        Returns:
            matplotlib Figure对象
        """
        fig = plt.figure(figsize=(20, 12))
        gs = fig.add_gridspec(3, 4, hspace=0.3, wspace=0.3)

        # 提取轨迹数据
        traj_s = np.array([p.s for p in trajectory])
        traj_x = np.array([p.x for p in trajectory])
        traj_y = np.array([p.y for p in trajectory])
        np.array([p.l for p in trajectory])
        traj_v = np.array([p.v for p in trajectory])
        traj_a = np.array([p.a for p in trajectory])
        traj_t = np.array([p.t for p in trajectory])
        traj_kappa = np.array([p.kappa for p in trajectory])
        traj_jerk = np.array([p.jerk for p in trajectory])

        # 1. 道路平面图 + 规划轨迹
        ax1 = fig.add_subplot(gs[0:2, 0:2])
        self._plot_trajectory_2d(ax1, traj_x, traj_y, traj_v, trajectory)

        # 2. Frenet坐标 - 横向偏移规划过程
        ax2 = fig.add_subplot(gs[0, 2:4])
        self._plot_lateral_planning(ax2, s_samples, l_dp, l_smooth)

        # 3. 速度曲线
        ax3 = fig.add_subplot(gs[1, 2])
        self._plot_velocity_profile(ax3, traj_s, traj_v)

        # 4. 加速度曲线
        ax4 = fig.add_subplot(gs[2, 0])
        self._plot_acceleration_profile(ax4, traj_s, traj_a)

        # 5. Jerk曲线
        ax5 = fig.add_subplot(gs[2, 1])
        self._plot_jerk_profile(ax5, traj_s, traj_jerk)

        # 6. 时间-速度图
        ax6 = fig.add_subplot(gs[2, 2])
        self._plot_time_velocity(ax6, traj_t, traj_v)

        # 7. 曲率对比
        ax7 = fig.add_subplot(gs[1, 3])
        self._plot_curvature_comparison(ax7, traj_s, traj_kappa)

        # 8. 时间-加速度图
        ax8 = fig.add_subplot(gs[2, 3])
        self._plot_time_acceleration(ax8, traj_t, traj_a)

        return fig

    def _plot_trajectory_2d(self, ax, traj_x, traj_y, traj_v, trajectory):
        """绘制2D轨迹图"""
        # 绘制道路
        half_width = self.road.params.road_width / 2
        left_x = self.road.x - half_width * np.sin(self.road.theta)
        left_y = self.road.y + half_width * np.cos(self.road.theta)
        right_x = self.road.x + half_width * np.sin(self.road.theta)
        right_y = self.road.y - half_width * np.cos(self.road.theta)

        ax.fill(
            np.concatenate([left_x, right_x[::-1]]),
            np.concatenate([left_y, right_y[::-1]]),
            color="lightgray",
            alpha=0.5,
            label="Road",
        )
        ax.plot(left_x, left_y, "k--", linewidth=1, alpha=0.7)
        ax.plot(right_x, right_y, "k--", linewidth=1, alpha=0.7)
        ax.plot(
            self.road.x, self.road.y, "b--", linewidth=1.5, alpha=0.5, label="Reference line"
        )

        # 绘制规划轨迹 (用速度着色)
        scatter = ax.scatter(
            traj_x, traj_y, c=traj_v, cmap="jet", s=20, zorder=5, label="Planned trajectory"
        )
        plt.colorbar(scatter, ax=ax, label="Speed (m/s)", cmap="jet")

        # 绘制车辆轮廓 (起点和终点)
        for idx, label in [(0, "Start"), (-1, "End")]:
            self._draw_vehicle(
                ax, traj_x[idx], traj_y[idx], trajectory[idx].theta, label
            )

        ax.set_xlabel("X (m)", fontsize=11)
        ax.set_ylabel("Y (m)", fontsize=11)
        ax.set_title("Plan view with planned trajectory", fontsize=13, fontweight="bold")
        ax.legend(loc="upper left", fontsize=9)
        ax.grid(True, alpha=0.3)
        ax.axis("equal")

    def _plot_lateral_planning(self, ax, s_samples, l_dp, l_smooth):
        """绘制横向路径规划过程"""
        half_width = self.road.params.road_width / 2

        # 绘制道路边界
        if s_samples is not None:
            ax.fill_between(
                s_samples,
                -half_width,
                half_width,
                color="lightgray",
                alpha=0.3,
                label="Road boundaries",
            )

        # 绘制中心线参考
        ax.axhline(
            y=0, color="k", linestyle=":", linewidth=1, alpha=0.5, label="Centerline"
        )

        # 绘制DP路径
        if l_dp is not None and s_samples is not None:
            ax.plot(
                s_samples,
                l_dp,
                "o-",
                color="coral",
                markersize=4,
                linewidth=1.5,
                alpha=0.8,
                label="DP path (discrete)",
            )

        # 绘制QP平滑路径
        if l_smooth is not None and s_samples is not None:
            ax.plot(
                s_samples,
                l_smooth,
                "-",
                color="forestgreen",
                linewidth=2.5,
                alpha=0.9,
                label="QP smoothed path (final)",
            )

        ax.set_xlabel("Arc length s (m)", fontsize=10)
        ax.set_ylabel("Lateral offset l (m)", fontsize=10)
        ax.set_title("Frenet lateral path planning", fontsize=12, fontweight="bold")
        ax.legend(loc="best", fontsize=8)
        ax.grid(True, alpha=0.3)
        if s_samples is not None:
            ax.set_xlim([0, s_samples[-1]])
        ax.set_ylim([-half_width * 1.2, half_width * 1.2])

    def _plot_velocity_profile(self, ax, traj_s, traj_v):
        """绘制速度曲线"""
        ax.plot(traj_s, traj_v, "b-", linewidth=2, label="Planned speed")
        ax.axhline(
            y=self.vehicle.max_speed,
            color="r",
            linestyle="--",
            alpha=0.5,
            label="Max speed",
        )
        ax.set_xlabel("Arc length s (m)", fontsize=10)
        ax.set_ylabel("Speed v (m/s)", fontsize=10)
        ax.set_title("Speed profile", fontsize=12, fontweight="bold")
        ax.legend(fontsize=8)
        ax.grid(True, alpha=0.3)

    def _plot_acceleration_profile(self, ax, traj_s, traj_a):
        """绘制加速度曲线"""
        ax.plot(traj_s, traj_a, "g-", linewidth=2.5, label="Planned acceleration")
        ax.axhline(
            y=self.vehicle.max_acceleration,
            color="r",
            linestyle="--",
            linewidth=1,
            alpha=0.6,
            label=f"Max acceleration ({self.vehicle.max_acceleration} m/s^2)",
        )
        ax.axhline(
            y=self.vehicle.max_deceleration,
            color="r",
            linestyle="--",
            linewidth=1,
            alpha=0.6,
            label=f"Max deceleration ({self.vehicle.max_deceleration} m/s^2)",
        )
        ax.axhline(y=0, color="k", linestyle=":", alpha=0.5)
        ax.set_xlabel("Arc length s (m)", fontsize=10)
        ax.set_ylabel("Acceleration a (m/s^2)", fontsize=10)
        ax.set_title("Acceleration profile", fontsize=12, fontweight="bold")
        ax.legend(fontsize=7)
        ax.grid(True, alpha=0.3)

    def _plot_jerk_profile(self, ax, traj_s, traj_jerk):
        """绘制Jerk曲线"""
        ax.plot(traj_s, traj_jerk, "m-", linewidth=2.5, label="Jerk")
        ax.axhline(
            y=self.vehicle.max_jerk,
            color="r",
            linestyle="--",
            linewidth=1,
            alpha=0.6,
            label=f"Max jerk ({self.vehicle.max_jerk} m/s^3)",
        )
        ax.axhline(
            y=-self.vehicle.max_jerk, color="r", linestyle="--", linewidth=1, alpha=0.6
        )
        ax.axhline(
            y=self.vehicle.comfort_jerk,
            color="orange",
            linestyle=":",
            linewidth=1,
            alpha=0.6,
            label=f"Comfort jerk ({self.vehicle.comfort_jerk} m/s^3)",
        )
        ax.axhline(
            y=-self.vehicle.comfort_jerk,
            color="orange",
            linestyle=":",
            linewidth=1,
            alpha=0.6,
        )
        ax.axhline(y=0, color="k", linestyle=":", alpha=0.5)
        ax.set_xlabel("Arc length s (m)", fontsize=10)
        ax.set_ylabel("Jerk j (m/s^3)", fontsize=10)
        ax.set_title("Jerk profile", fontsize=12, fontweight="bold")
        ax.legend(fontsize=7)
        ax.grid(True, alpha=0.3)

    def _plot_time_velocity(self, ax, traj_t, traj_v):
        """绘制时间-速度曲线"""
        ax.plot(traj_t, traj_v, "b-", linewidth=2)
        ax.set_xlabel("Time t (s)", fontsize=10)
        ax.set_ylabel("Speed v (m/s)", fontsize=10)
        ax.set_title("Speed vs Time", fontsize=12, fontweight="bold")
        ax.grid(True, alpha=0.3)

    def _plot_curvature_comparison(self, ax, traj_s, traj_kappa):
        """绘制曲率对比"""
        ax.plot(
            self.road.s,
            self.road.kappa,
            "r--",
            linewidth=1.5,
            alpha=0.7,
            label="Reference curvature",
        )
        ax.plot(traj_s, traj_kappa, "b-", linewidth=2, label="Trajectory curvature")
        ax.axhline(y=0, color="k", linestyle=":", alpha=0.5)
        ax.set_xlabel("Arc length s (m)", fontsize=10)
        ax.set_ylabel("Curvature κ (1/m)", fontsize=10)
        ax.set_title("Curvature comparison", fontsize=12, fontweight="bold")
        ax.legend(fontsize=8)
        ax.grid(True, alpha=0.3)

    def _plot_time_acceleration(self, ax, traj_t, traj_a):
        """绘制时间-加速度曲线"""
        ax.plot(traj_t, traj_a, "g-", linewidth=2)
        ax.axhline(
            y=self.vehicle.max_acceleration,
            color="r",
            linestyle="--",
            linewidth=1,
            alpha=0.6,
        )
        ax.axhline(
            y=self.vehicle.max_deceleration,
            color="r",
            linestyle="--",
            linewidth=1,
            alpha=0.6,
        )
        ax.axhline(y=0, color="k", linestyle=":", alpha=0.5)
        ax.set_xlabel("Time t (s)", fontsize=10)
        ax.set_ylabel("Acceleration a (m/s^2)", fontsize=10)
        ax.set_title("Acceleration vs Time", fontsize=12, fontweight="bold")
        ax.grid(True, alpha=0.3)

    def _draw_vehicle(self, ax, x, y, theta, label):
        """绘制车辆轮廓"""
        l, w = self.vehicle.length, self.vehicle.width
        corners = np.array(
            [
                [-l / 2, -w / 2],
                [l / 2, -w / 2],
                [l / 2, w / 2],
                [-l / 2, w / 2],
                [-l / 2, -w / 2],
            ]
        )

        # 旋转
        R = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
        corners_rotated = corners @ R.T

        # 平移
        corners_rotated[:, 0] += x
        corners_rotated[:, 1] += y

        color = "green" if label in ("起点", "Start") else "red"
        ax.plot(
            corners_rotated[:, 0],
            corners_rotated[:, 1],
            color=color,
            linewidth=2,
            label=label,
        )
        ax.fill(corners_rotated[:, 0], corners_rotated[:, 1], color=color, alpha=0.3)
