"""轨迹点定义"""


class PathPoint:
    """路径点"""

    def __init__(self, s=0.0, x=0.0, y=0.0, theta=0.0, kappa=0.0, l=0.0):
        self.s = s  # 弧长
        self.x = x  # x坐标
        self.y = y  # y坐标
        self.theta = theta  # 航向角
        self.kappa = kappa  # 曲率
        self.l = l  # 横向偏移


class TrajectoryPoint:
    """轨迹点 (包含时间信息)"""

    def __init__(
        self,
        s=0.0,
        x=0.0,
        y=0.0,
        theta=0.0,
        kappa=0.0,
        v=0.0,
        a=0.0,
        t=0.0,
        l=0.0,
        jerk=0.0,
    ):
        self.s = s  # 弧长
        self.x = x  # x坐标
        self.y = y  # y坐标
        self.theta = theta  # 航向角
        self.kappa = kappa  # 曲率
        self.v = v  # 速度
        self.a = a  # 加速度
        self.t = t  # 时间
        self.l = l  # 横向偏移
        self.jerk = jerk  # 加加速度
