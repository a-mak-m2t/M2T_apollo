"""规划配置参数"""

from dataclasses import dataclass


@dataclass
class PlanningConfig:
    """规划配置参数"""

    # DP路径规划参数
    dp_sample_s: int = 50  # 纵向采样点数
    dp_sample_l: int = 7  # 横向采样点数
    lateral_range: float = 1.5  # 横向搜索范围 (m)

    # 代价函数权重
    w_cost_smooth: float = 1.0  # 平滑度权重
    w_cost_ref: float = 2.0  # 参考线权重
    w_cost_collision: float = 100.0  # 碰撞权重

    # QP优化参数
    w_l: float = 1.0  # 偏移量权重
    w_dl: float = 10.0  # 一阶导数权重
    w_ddl: float = 100.0  # 二阶导数权重
    w_dddl: float = 1000.0  # 三阶导数权重

    # 速度规划参数
    target_speed: float = 15.0  # 目标速度 (m/s)
    speed_sample_points: int = 200  # 速度采样点数

    # 速度平滑参数
    velocity_smooth_sigma: float = 2.0  # 速度平滑参数
    acceleration_smooth_sigma: float = 3.0  # 加速度平滑参数
