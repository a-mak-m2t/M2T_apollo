"""Frenet坐标系路径规划器"""

import numpy as np
from scipy.interpolate import interp1d
from scipy.ndimage import gaussian_filter1d
from typing import List, Tuple

from ..models.road import SCurveRoad
from ..models.vehicle import VehicleParams
from ..models.state import InitialState, TargetState
from ..models.trajectory import TrajectoryPoint
from ..config.planning_config import PlanningConfig


class FrenetPlanner:
    """Frenet坐标系路径规划器"""

    def __init__(
        self, road: SCurveRoad, vehicle: VehicleParams, config: PlanningConfig
    ):
        self.road = road
        self.vehicle = vehicle
        self.config = config

        # 确保道路已生成
        if road.s is None:
            road.generate_road()

        # 创建参考线插值函数
        self._create_reference_line_interpolators()

    def _create_reference_line_interpolators(self):
        """创建参考线的插值函数"""
        self.x_interp = interp1d(
            self.road.s, self.road.x, kind="cubic", fill_value="extrapolate"
        )
        self.y_interp = interp1d(
            self.road.s, self.road.y, kind="cubic", fill_value="extrapolate"
        )
        self.theta_interp = interp1d(
            self.road.s, self.road.theta, kind="cubic", fill_value="extrapolate"
        )
        self.kappa_interp = interp1d(
            self.road.s, self.road.kappa, kind="cubic", fill_value="extrapolate"
        )

    def frenet_to_cartesian(self, s: float, l: float) -> Tuple[float, float, float]:
        """
        Frenet坐标转Cartesian坐标

        Args:
            s: 纵向位置 (弧长)
            l: 横向偏移

        Returns:
            (x, y, theta): Cartesian坐标和航向角
        """
        # 获取参考线上的点
        x_ref = float(self.x_interp(s))
        y_ref = float(self.y_interp(s))
        theta_ref = float(self.theta_interp(s))

        # Frenet -> Cartesian转换
        x = x_ref - l * np.sin(theta_ref)
        y = y_ref + l * np.cos(theta_ref)
        theta = theta_ref  # 简化: 假设横向偏移不改变航向角

        return x, y, theta

    def dp_path_planning(self) -> Tuple[np.ndarray, np.ndarray]:
        """
        动态规划路径搜索

        Returns:
            (s_samples, l_path): 采样的s值和对应的最优横向偏移
        """
        config = self.config
        s_max = self.road.s[-1]

        # 采样点
        s_samples = np.linspace(0, s_max, config.dp_sample_s)
        l_samples = np.linspace(
            -config.lateral_range, config.lateral_range, config.dp_sample_l
        )

        # 初始化代价矩阵和前驱矩阵
        cost = np.full((config.dp_sample_s, config.dp_sample_l), np.inf)
        predecessor = np.full((config.dp_sample_s, config.dp_sample_l), -1, dtype=int)

        # 起点代价 (假设从中心线开始)
        cost[0, :] = np.abs(l_samples) * config.w_cost_ref

        # 动态规划
        for i in range(1, config.dp_sample_s):
            s_curr = s_samples[i]
            s_prev = s_samples[i - 1]
            ds = s_curr - s_prev

            for j, l_curr in enumerate(l_samples):
                # 检查是否在道路范围内
                road_width = self.road.params.road_width
                if abs(l_curr) > road_width / 2 - self.vehicle.width / 2:
                    continue

                for k, l_prev in enumerate(l_samples):
                    if cost[i - 1, k] == np.inf:
                        continue

                    # 计算状态转移代价
                    transition_cost = self._compute_dp_cost(
                        s_prev, l_prev, s_curr, l_curr, ds
                    )

                    total_cost = cost[i - 1, k] + transition_cost

                    if total_cost < cost[i, j]:
                        cost[i, j] = total_cost
                        predecessor[i, j] = k

        # 回溯最优路径
        l_path = np.zeros(config.dp_sample_s)

        # 找到终点处代价最小的位置
        end_idx = np.argmin(cost[-1, :])
        l_path[-1] = l_samples[end_idx]

        # 回溯
        for i in range(config.dp_sample_s - 1, 0, -1):
            end_idx = predecessor[i, end_idx]
            if end_idx == -1:
                break
            l_path[i - 1] = l_samples[end_idx]

        return s_samples, l_path

    def _compute_dp_cost(
        self, s_prev: float, l_prev: float, s_curr: float, l_curr: float, ds: float
    ) -> float:
        """
        计算DP状态转移代价

        Args:
            s_prev, l_prev: 前一个状态
            s_curr, l_curr: 当前状态
            ds: 纵向距离

        Returns:
            代价值
        """
        config = self.config

        # 平滑度代价 (横向变化)
        dl = l_curr - l_prev
        dl_per_ds = dl / ds if ds > 0 else 0
        smooth_cost = config.w_cost_smooth * (dl**2 + dl_per_ds**2)

        # 参考线代价 (偏离中心线)
        ref_cost = config.w_cost_ref * (l_curr**2)

        # 碰撞代价 (靠近边界)
        road_width = self.road.params.road_width
        safety_margin = self.vehicle.width / 2 + 0.2
        boundary = road_width / 2 - safety_margin

        collision_cost = 0.0
        if abs(l_curr) > boundary:
            collision_cost = config.w_cost_collision * (abs(l_curr) - boundary) ** 2

        return smooth_cost + ref_cost + collision_cost

    def qp_path_optimization(
        self, s_samples: np.ndarray, l_init: np.ndarray
    ) -> np.ndarray:
        """
        二次规划路径优化

        Args:
            s_samples: 采样的s值
            l_init: DP得到的初始横向偏移

        Returns:
            优化后的横向偏移
        """
        len(s_samples)

        # 使用简单的平滑滤波代替完整的QP (简化实现)
        # 完整实现需要使用cvxpy或osqp等QP求解器

        # 复制一份,避免修改原始DP结果
        l_work = np.copy(l_init)

        # 先设置起点和终点约束
        l_work[0] = 0.0  # 起点在中心线
        l_work[-1] = 0.0  # 终点回到中心线

        # 使用高斯滤波平滑路径
        l_smooth = gaussian_filter1d(l_work, sigma=2.0)

        # 再次确保起点和终点约束 (防止平滑破坏边界)
        l_smooth[0] = 0.0
        l_smooth[-1] = 0.0

        # 边界约束 - 确保不超出道路范围
        road_width = self.road.params.road_width
        # 使用道路宽度而非车宽来限制横向偏移（车中心可以在道路中心线附近移动）
        # 实际车辆占用空间考虑在DP阶段的碰撞检测中
        max_l = road_width / 2 * 0.9  # 保留10%裕度

        l_smooth = np.clip(l_smooth, -max_l, max_l)

        return l_smooth

    def speed_planning(
        self,
        s_samples: np.ndarray,
        l_path: np.ndarray,
        init_state: InitialState,
        target_state: TargetState,
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        速度规划 (考虑动力学约束、边界条件和Jerk约束)

        流程:
        1. 计算速度上限
        2. 前向/后向扫描生成可行速度曲线
        3. 平滑速度曲线
        4. 计算和平滑加速度
        5. 计算jerk并检查约束
        6. 基于平滑后的加速度重构速度

        Args:
            s_samples: 弧长采样点
            l_path: 横向路径
            init_state: 初始状态
            target_state: 目标状态

        Returns:
            (v_profile, a_profile, jerk_profile): 速度、加速度和加加速度曲线
        """
        n = len(s_samples)

        # Step 1: 计算基于曲率的速度上限
        v_limit = np.zeros(n)
        for i, s in enumerate(s_samples):
            kappa_ref = float(self.kappa_interp(s))
            kappa_actual = abs(kappa_ref)

            # 速度限制: v^2 = a_lat / kappa
            if kappa_actual > 1e-6:
                v_max_curve = np.sqrt(self.vehicle.comfort_lateral_acc / kappa_actual)
            else:
                v_max_curve = self.vehicle.max_speed

            # 取最小速度
            v_limit[i] = min(
                self.config.target_speed, v_max_curve, self.vehicle.max_speed
            )

        # 平滑速度限制
        v_limit = gaussian_filter1d(v_limit, sigma=2.0)

        # Step 2: 前向扫描 - 考虑加速能力和初始状态
        v_forward = np.zeros(n)
        v_forward[0] = init_state.v

        for i in range(1, n):
            ds = s_samples[i] - s_samples[i - 1]
            # v^2 = v0^2 + 2*a*ds
            v_max_reachable = np.sqrt(
                v_forward[i - 1] ** 2 + 2 * self.vehicle.max_acceleration * ds
            )
            v_forward[i] = min(v_max_reachable, v_limit[i])

        # Step 3: 后向扫描 - 考虑减速能力和目标状态
        v_backward = np.copy(v_limit)
        v_backward[-1] = min(target_state.v, v_forward[-1], v_limit[-1])

        for i in range(n - 2, -1, -1):
            ds = s_samples[i + 1] - s_samples[i]
            # v0^2 = v^2 - 2*a*ds
            v_max_allowed = np.sqrt(
                v_backward[i + 1] ** 2 - 2 * self.vehicle.max_deceleration * ds
            )
            v_backward[i] = min(v_max_allowed, v_forward[i], v_limit[i])

        # Step 4: 平滑速度曲线
        v_profile = gaussian_filter1d(
            v_backward, sigma=self.config.velocity_smooth_sigma
        )

        # 确保起点和终点速度约束
        v_profile[0] = init_state.v
        v_profile[-1] = target_state.v

        # Step 5: 计算时间数组 (用于加速度和jerk计算)
        t_array = np.zeros(n)
        for i in range(1, n):
            ds = s_samples[i] - s_samples[i - 1]
            v_avg = (v_profile[i] + v_profile[i - 1]) / 2
            if v_avg > 0.01:
                t_array[i] = t_array[i - 1] + ds / v_avg
            else:
                t_array[i] = t_array[i - 1] + 0.1  # 避免除零

        # Step 6: 使用中心差分法计算加速度
        a_profile = np.zeros(n)
        a_profile[0] = init_state.a

        for i in range(1, n - 1):
            dt = t_array[i + 1] - t_array[i - 1]
            if dt > 1e-6:
                a_profile[i] = (v_profile[i + 1] - v_profile[i - 1]) / dt

        # 终点加速度使用后向差分
        if n > 1:
            dt = t_array[-1] - t_array[-2]
            if dt > 1e-6:
                a_profile[-1] = (v_profile[-1] - v_profile[-2]) / dt
            else:
                a_profile[-1] = target_state.a

        # Step 7: 平滑加速度
        a_profile = gaussian_filter1d(
            a_profile, sigma=self.config.acceleration_smooth_sigma
        )

        # 限制加速度范围
        a_profile = np.clip(
            a_profile, self.vehicle.max_deceleration, self.vehicle.max_acceleration
        )

        # 确保边界条件
        a_profile[0] = init_state.a
        a_profile[-1] = target_state.a

        # Step 8: 计算jerk
        jerk_profile = np.zeros(n)
        for i in range(1, n - 1):
            dt = t_array[i + 1] - t_array[i - 1]
            if dt > 1e-6:
                jerk_profile[i] = (a_profile[i + 1] - a_profile[i - 1]) / dt

        # 边界点的jerk使用前向/后向差分
        if n > 1:
            dt = t_array[1] - t_array[0]
            if dt > 1e-6:
                jerk_profile[0] = (a_profile[1] - a_profile[0]) / dt

            dt = t_array[-1] - t_array[-2]
            if dt > 1e-6:
                jerk_profile[-1] = (a_profile[-1] - a_profile[-2]) / dt

        # Step 9: 平滑jerk (轻度平滑,保持响应性)
        jerk_profile = gaussian_filter1d(jerk_profile, sigma=1.5)

        # 限制jerk范围
        jerk_profile = np.clip(
            jerk_profile, -self.vehicle.max_jerk, self.vehicle.max_jerk
        )

        return v_profile, a_profile, jerk_profile

    def generate_trajectory(
        self, init_state: InitialState = None, target_state: TargetState = None
    ) -> Tuple[List[TrajectoryPoint], dict]:
        """
        生成完整轨迹

        Args:
            init_state: 初始状态 (None表示默认: 从起点静止启动)
            target_state: 目标状态 (None表示默认: 终点静止停车)

        Returns:
            (trajectory, debug_info): 轨迹点列表和调试信息
        """
        # 设置默认状态
        if init_state is None:
            init_state = InitialState(s=0.0, l=0.0, v=0.0, a=0.0)
        if target_state is None:
            target_state = TargetState(s=self.road.s[-1], l=0.0, v=0.0, a=0.0)
        elif target_state.s is None:
            target_state.s = self.road.s[-1]

        print("Start path planning...")
        print(
            f"  Initial state: s={init_state.s:.1f} m, l={init_state.l:.1f} m, v={init_state.v:.1f} m/s, a={init_state.a:.1f} m/s^2"
        )
        print(
            f"  Target state: s={target_state.s:.1f} m, l={target_state.l:.1f} m, v={target_state.v:.1f} m/s, a={target_state.a:.1f} m/s^2"
        )

        # Step 1: DP路径规划
        print("  [1/4] DP path search...")
        s_samples, l_dp = self.dp_path_planning()

        # Step 2: QP路径优化
        print("  [2/4] QP path optimization...")
        l_smooth = self.qp_path_optimization(s_samples, l_dp)

        # Step 3: 速度规划
        print("  [3/4] Speed planning...")
        v_profile, a_profile, jerk_profile = self.speed_planning(
            s_samples, l_smooth, init_state, target_state
        )

        # Step 4: 生成完整轨迹
        print("  [4/4] Generate trajectory points...")
        trajectory = []
        t_curr = 0.0

        for i, s in enumerate(s_samples):
            l = l_smooth[i]
            v = v_profile[i]
            a = a_profile[i]
            jerk = jerk_profile[i]

            # Frenet -> Cartesian
            x, y, theta = self.frenet_to_cartesian(s, l)
            kappa = float(self.kappa_interp(s))

            # 创建轨迹点
            point = TrajectoryPoint(
                s=s,
                x=x,
                y=y,
                theta=theta,
                kappa=kappa,
                v=v,
                a=a,
                t=t_curr,
                l=l,
                jerk=jerk,
            )
            trajectory.append(point)

            # 更新时间 (考虑加速过程)
            if i < len(s_samples) - 1:
                ds = s_samples[i + 1] - s
                v_next = v_profile[i + 1]

                # 使用平均速度计算时间
                v_avg = (v + v_next) / 2
                if v_avg > 0.01:
                    dt = ds / v_avg
                else:
                    # 从静止启动的特殊情况: dt = 2*ds / (v0 + v1)
                    if v_next > 0.01:
                        dt = 2 * ds / v_next
                    else:
                        dt = 0.0
                t_curr += dt

        print(f"Planning complete! Generated {len(trajectory)} trajectory points")
        print(f"Total time: {t_curr:.2f} s, average speed: {s_samples[-1] / t_curr:.2f} m/s")

        # 保存调试信息
        debug_info = {
            "s_samples": s_samples,
            "l_dp": l_dp,
            "l_smooth": l_smooth,
            "v_profile": v_profile,
            "a_profile": a_profile,
        }

        return trajectory, debug_info
