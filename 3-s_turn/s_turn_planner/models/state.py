"""状态定义"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class InitialState:
    """初始状态"""

    s: float = 0.0  # 起始弧长位置
    l: float = 0.0  # 起始横向偏移
    v: float = 0.0  # 起始速度
    a: float = 0.0  # 起始加速度


@dataclass
class TargetState:
    """目标状态"""

    s: Optional[float] = None  # 目标弧长位置 (None表示道路终点)
    l: float = 0.0  # 目标横向偏移
    v: float = 0.0  # 目标速度
    a: float = 0.0  # 目标加速度
