"""车辆参数定义"""

from dataclasses import dataclass


@dataclass
class VehicleParams:
    """车辆参数"""

    max_speed: float = 20.0  # 最大速度 (m/s)
    max_acceleration: float = 2.0  # 最大加速度 (m/s^2)
    max_deceleration: float = -4.0  # 最大减速度 (m/s^2)
    max_lateral_acc: float = 4.0  # 最大横向加速度 (m/s^2)
    max_curvature: float = 0.2  # 最大曲率 (1/m)
    comfort_lateral_acc: float = 2.0  # 舒适横向加速度 (m/s^2)
    max_jerk: float = 2.0  # 最大加加速度 (m/s^3)
    comfort_jerk: float = 1.0  # 舒适加加速度 (m/s^3)
    length: float = 4.5  # 车长 (m)
    width: float = 2.0  # 车宽 (m)
