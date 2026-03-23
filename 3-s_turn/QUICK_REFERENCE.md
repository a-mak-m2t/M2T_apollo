# S-Turn Path Planner 快速参考

## 一行命令

```bash
# 运行基础示例
python examples/basic_planning.py

# 运行道路可视化
python examples/road_visualization.py
```

## 最简代码

```python
from s_turn_planner import *
from s_turn_planner.visualization import PlannerVisualizer
import matplotlib.pyplot as plt

# 创建并运行
road = SCurveRoad(SCurveParams())
road.generate_road()
planner = FrenetPlanner(road, VehicleParams(), PlanningConfig())
trajectory, info = planner.generate_trajectory()

# 可视化
vis = PlannerVisualizer(road, VehicleParams())
vis.visualize_planning(trajectory, **info)
plt.show()
```

## 常用参数速查

### 道路参数

```python
SCurveParams(
    curve1_curvature_max=0.05,   # 曲率：0.01(缓) ~ 0.15(急)
    road_width=3.5,              # 宽度：3.0 ~ 3.75 m
    num_points=1000              # 精度：500(快) ~ 2000(精)
)
```

### 车辆参数

```python
VehicleParams(
    max_speed=20.0,              # 速度：10 ~ 30 m/s
    max_acceleration=2.0,        # 加速：1.5 ~ 3.0 m/s²
    comfort_lateral_acc=2.0,     # 横向：1.5 ~ 5.0 m/s²
    length=4.5, width=2.0        # 尺寸
)
```

### 规划配置

```python
PlanningConfig(
    target_speed=15.0,           # 目标速度
    dp_sample_s=50,              # 精度：30(快) ~ 100(精)
    lateral_range=1.5            # 搜索范围：1.0 ~ 2.0 m
)
```

### 状态设置

```python
# 静止启动到停车
InitialState(s=0, l=0, v=0, a=0)
TargetState(s=None, l=0, v=0, a=0)

# 匀速通过
InitialState(s=0, l=0, v=15, a=0)
TargetState(s=None, l=0, v=15, a=0)
```

## 预设场景

### 高速公路
```python
highway = SCurveParams(
    straight_length_start=50, curve1_length=80,
    curve1_curvature_max=0.02, transition_length=30,
    curve2_length=80, curve2_curvature_max=-0.02,
    road_width=3.75
)
```

### 山路急弯
```python
mountain = SCurveParams(
    straight_length_start=15, curve1_length=30,
    curve1_curvature_max=0.15, transition_length=10,
    curve2_length=30, curve2_curvature_max=-0.15,
    road_width=3.0
)
```

### 城市道路
```python
urban = SCurveParams(
    straight_length_start=25, curve1_length=35,
    curve1_curvature_max=0.08, transition_length=15,
    curve2_length=35, curve2_curvature_max=-0.08,
    road_width=3.5
)
```

## 轨迹数据访问

```python
# 遍历轨迹点
for point in trajectory:
    print(f"t={point.t:.2f}s, v={point.v:.2f}m/s, "
          f"pos=({point.x:.2f}, {point.y:.2f})")

# 转NumPy数组
import numpy as np
t = np.array([p.t for p in trajectory])
v = np.array([p.v for p in trajectory])
x = np.array([p.x for p in trajectory])
y = np.array([p.y for p in trajectory])

# 导出CSV
import csv
with open('traj.csv', 'w') as f:
    writer = csv.writer(f)
    writer.writerow(['t', 's', 'x', 'y', 'v', 'a'])
    for p in trajectory:
        writer.writerow([p.t, p.s, p.x, p.y, p.v, p.a])
```

## 常见问题快速解决

| 问题 | 解决方案 |
|-----|---------|
| 速度太慢 | 增大 `target_speed` |
| 不够平滑 | 增大 `velocity_smooth_sigma` |
| 超出道路 | 增大 `w_cost_collision` |
| 计算太慢 | 减少 `dp_sample_s` 和 `num_points` |
| 轨迹太贴边 | 增大 `w_cost_ref` |
| 中文乱码 | 调用 `setup_chinese_font()` |

## 单位换算

```python
# 速度
1 m/s = 3.6 km/h
10 m/s = 36 km/h
20 m/s = 72 km/h
30 m/s = 108 km/h

# 曲率 → 半径
κ = 0.01 → R = 100 m  (缓弯)
κ = 0.05 → R = 20 m   (标准弯)
κ = 0.10 → R = 10 m   (急弯)
κ = 0.15 → R = 6.7 m  (极急弯)
```

## 调试技巧

```python
# 打印关键信息
print(f"道路总长: {road.s[-1]:.2f} m")
print(f"轨迹点数: {len(trajectory)}")
print(f"最大速度: {max(p.v for p in trajectory):.2f} m/s")
print(f"总时间: {trajectory[-1].t:.2f} s")

# 检查约束
max_v = max(p.v for p in trajectory)
max_a = max(p.a for p in trajectory)
assert max_v <= vehicle.max_speed, "速度超限"
assert max_a <= vehicle.max_acceleration, "加速度超限"
```

## 性能对比

| 配置 | 采样点 | 计算时间 | 精度 |
|------|-------|---------|------|
| 快速 | s=30, l=5 | ~0.5s | 低 |
| 标准 | s=50, l=7 | ~1.5s | 中 |
| 精确 | s=100, l=11 | ~5s | 高 |

## 完整示例模板

```python
#!/usr/bin/env python3
"""自定义路径规划"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from s_turn_planner import *
from s_turn_planner.visualization import PlannerVisualizer
from s_turn_planner.utils import setup_chinese_font
import matplotlib.pyplot as plt

def main():
    setup_chinese_font()

    # 配置
    road_params = SCurveParams(
        # TODO: 修改参数
    )
    vehicle = VehicleParams(
        # TODO: 修改参数
    )
    config = PlanningConfig(
        # TODO: 修改参数
    )
    init_state = InitialState(s=0, l=0, v=0, a=0)
    target_state = TargetState(s=None, l=0, v=0, a=0)

    # 生成
    road = SCurveRoad(road_params)
    road.generate_road()
    planner = FrenetPlanner(road, vehicle, config)
    trajectory, debug_info = planner.generate_trajectory(
        init_state, target_state
    )

    # 可视化
    visualizer = PlannerVisualizer(road, vehicle)
    fig = visualizer.visualize_planning(trajectory, **debug_info)
    plt.savefig('result.png', dpi=150, bbox_inches='tight')
    plt.show()

    # 统计
    print(f"轨迹点数: {len(trajectory)}")
    print(f"总距离: {trajectory[-1].s:.2f} m")
    print(f"总时间: {trajectory[-1].t:.2f} s")

if __name__ == '__main__':
    main()
```

## 更多资源

- 📖 [详细使用文档](USER_GUIDE.md)
- 📁 [示例程序](examples/)
- 🔧 [API参考](README.md#api文档)
- ❓ [常见问题](USER_GUIDE.md#10-故障排除)
