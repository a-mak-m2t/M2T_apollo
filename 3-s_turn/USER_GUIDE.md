# S-Turn Path Planner 使用指南

本文档提供详细的使用说明，帮助您快速上手并充分利用S-Turn路径规划器的功能。

## 目录

1. [基础使用](#1-基础使用)
2. [道路配置](#2-道路配置)
3. [车辆参数配置](#3-车辆参数配置)
4. [规划配置](#4-规划配置)
5. [状态设置](#5-状态设置)
6. [轨迹生成](#6-轨迹生成)
7. [可视化](#7-可视化)
8. [高级功能](#8-高级功能)
9. [最佳实践](#9-最佳实践)
10. [故障排除](#10-故障排除)

---

## 1. 基础使用

### 1.1 导入必要的模块

```python
from s_turn_planner import (
    SCurveParams,           # 道路参数
    SCurveRoad,             # 道路生成器
    VehicleParams,          # 车辆参数
    PlanningConfig,         # 规划配置
    InitialState,           # 初始状态
    TargetState,            # 目标状态
    FrenetPlanner           # Frenet规划器
)
from s_turn_planner.visualization import (
    PlannerVisualizer,      # 规划结果可视化
    RoadVisualizer          # 道路可视化
)
from s_turn_planner.utils import setup_chinese_font
import matplotlib.pyplot as plt
```

### 1.2 最简单的例子

```python
# 设置中文字体（可选）
setup_chinese_font()

# 1. 创建道路（使用默认参数）
road = SCurveRoad(SCurveParams())
road.generate_road()

# 2. 创建规划器（使用默认参数）
planner = FrenetPlanner(road, VehicleParams(), PlanningConfig())

# 3. 生成轨迹（使用默认初始和目标状态）
trajectory, debug_info = planner.generate_trajectory()

# 4. 可视化
visualizer = PlannerVisualizer(road, VehicleParams())
fig = visualizer.visualize_planning(
    trajectory,
    s_samples=debug_info['s_samples'],
    l_dp=debug_info['l_dp'],
    l_smooth=debug_info['l_smooth']
)
plt.savefig('result.png', dpi=150, bbox_inches='tight')
plt.show()
```

**输出说明**：
- 控制台会显示规划进度和统计信息
- 生成的图表包含8个子图，展示完整的规划结果
- 图片保存为 `result.png`

---

## 2. 道路配置

### 2.1 理解S弯道路结构

S弯道路由5个部分组成：

```
[直线1] → [弯道1] → [过渡段] → [弯道2] → [直线2]
  20m      40m       20m        40m       20m
```

### 2.2 基础道路配置

```python
from s_turn_planner import SCurveParams, SCurveRoad

# 创建自定义道路参数
road_params = SCurveParams(
    # 直线段长度
    straight_length_start=20.0,    # 起始直线 (m)
    straight_length_end=20.0,      # 结束直线 (m)

    # 第一个弯道
    curve1_length=40.0,            # 弯道长度 (m)
    curve1_curvature_max=0.05,     # 最大曲率 (1/m)，正值=左转

    # 过渡段
    transition_length=20.0,        # 过渡段长度 (m)

    # 第二个弯道
    curve2_length=40.0,            # 弯道长度 (m)
    curve2_curvature_max=-0.05,    # 最大曲率 (1/m)，负值=右转

    # 道路属性
    road_width=3.5,                # 道路宽度 (m)
    num_points=1000                # 采样点数（越多越精确）
)

# 生成道路
road = SCurveRoad(road_params)
road.generate_road()

# 查看道路信息
print(f"道路总长: {road.s[-1]:.2f} m")
print(f"X范围: [{road.x.min():.2f}, {road.x.max():.2f}] m")
print(f"Y范围: [{road.y.min():.2f}, {road.y.max():.2f}] m")
```

### 2.3 不同场景的道路配置

#### 缓弯场景（高速公路）
```python
highway_params = SCurveParams(
    straight_length_start=50.0,
    curve1_length=80.0,
    curve1_curvature_max=0.02,     # 小曲率 = 大半径 = 缓弯
    transition_length=30.0,
    curve2_length=80.0,
    curve2_curvature_max=-0.02,
    road_width=3.75,               # 标准车道宽度
    num_points=2000
)
```

#### 急弯场景（山路）
```python
mountain_params = SCurveParams(
    straight_length_start=15.0,
    curve1_length=30.0,
    curve1_curvature_max=0.15,     # 大曲率 = 小半径 = 急弯
    transition_length=10.0,
    curve2_length=30.0,
    curve2_curvature_max=-0.15,
    road_width=3.0,                # 窄路
    num_points=1500
)
```

#### 城市道路
```python
urban_params = SCurveParams(
    straight_length_start=25.0,
    curve1_length=35.0,
    curve1_curvature_max=0.08,
    transition_length=15.0,
    curve2_length=35.0,
    curve2_curvature_max=-0.08,
    road_width=3.5,
    num_points=1200
)
```

### 2.4 曲率与转弯半径的关系

| 曲率 κ (1/m) | 半径 R (m) | 场景 |
|-------------|-----------|------|
| 0.01 | 100 | 高速公路 |
| 0.02 | 50 | 快速路 |
| 0.05 | 20 | 普通道路 |
| 0.10 | 10 | 急弯 |
| 0.15 | 6.7 | 极急弯 |

计算公式：`R = 1 / |κ|`

---

## 3. 车辆参数配置

### 3.1 基础车辆配置

```python
from s_turn_planner import VehicleParams

# 创建车辆参数
vehicle = VehicleParams(
    # 速度限制
    max_speed=20.0,                # 最大速度 (m/s) = 72 km/h

    # 加速度限制
    max_acceleration=2.0,          # 最大加速度 (m/s²)
    max_deceleration=-4.0,         # 最大减速度 (m/s²)

    # 横向加速度限制
    max_lateral_acc=4.0,           # 最大横向加速度 (m/s²)
    comfort_lateral_acc=2.0,       # 舒适横向加速度 (m/s²)

    # 加加速度（Jerk）限制
    max_jerk=2.0,                  # 最大Jerk (m/s³)
    comfort_jerk=1.0,              # 舒适Jerk (m/s³)

    # 车辆尺寸
    length=4.5,                    # 车长 (m)
    width=2.0                      # 车宽 (m)
)
```

### 3.2 不同车型配置

#### 轿车
```python
sedan = VehicleParams(
    max_speed=30.0,                # 108 km/h
    max_acceleration=3.0,
    max_deceleration=-5.0,
    max_lateral_acc=5.0,
    comfort_lateral_acc=2.5,
    max_jerk=3.0,
    comfort_jerk=1.5,
    length=4.5,
    width=1.8
)
```

#### SUV
```python
suv = VehicleParams(
    max_speed=25.0,                # 90 km/h
    max_acceleration=2.5,
    max_deceleration=-4.5,
    max_lateral_acc=4.0,
    comfort_lateral_acc=2.0,
    max_jerk=2.5,
    comfort_jerk=1.0,
    length=4.8,
    width=2.0
)
```

#### 货车
```python
truck = VehicleParams(
    max_speed=20.0,                # 72 km/h
    max_acceleration=1.5,
    max_deceleration=-3.5,
    max_lateral_acc=3.0,
    comfort_lateral_acc=1.5,
    max_jerk=1.5,
    comfort_jerk=0.8,
    length=6.0,
    width=2.2
)
```

### 3.3 参数对规划的影响

| 参数增大 | 规划效果 |
|---------|---------|
| `max_speed` | 整体速度提高，完成时间缩短 |
| `max_acceleration` | 加速更快，启动阶段更短 |
| `max_lateral_acc` | 可以更快通过弯道 |
| `comfort_lateral_acc` | 弯道速度受此限制（优先） |
| `max_jerk` | 允许更激进的加减速变化 |
| `comfort_jerk` | 平滑度建议值（警告阈值） |

---

## 4. 规划配置

### 4.1 基础规划配置

```python
from s_turn_planner import PlanningConfig

config = PlanningConfig(
    # DP路径规划参数
    dp_sample_s=50,                # 纵向采样点数（越多越精确但越慢）
    dp_sample_l=7,                 # 横向采样点数（越多搜索空间越大）
    lateral_range=1.5,             # 横向搜索范围 (m)

    # 代价函数权重
    w_cost_smooth=1.0,             # 平滑度权重
    w_cost_ref=2.0,                # 参考线权重（倾向于沿中心线）
    w_cost_collision=100.0,        # 碰撞权重（远离边界）

    # QP优化参数（保持默认即可）
    w_l=1.0,
    w_dl=10.0,
    w_ddl=100.0,
    w_dddl=1000.0,

    # 速度规划参数
    target_speed=15.0,             # 目标速度 (m/s)
    speed_sample_points=200,       # 速度采样点数

    # 平滑参数
    velocity_smooth_sigma=2.0,     # 速度平滑强度
    acceleration_smooth_sigma=3.0  # 加速度平滑强度
)
```

### 4.2 调优指南

#### 提高精度
```python
high_precision_config = PlanningConfig(
    dp_sample_s=100,               # 更多纵向采样
    dp_sample_l=11,                # 更多横向采样
    lateral_range=2.0,             # 更大搜索范围
    velocity_smooth_sigma=1.5,     # 减少平滑（保留细节）
    acceleration_smooth_sigma=2.0
)
```

#### 提高速度（降低计算量）
```python
fast_config = PlanningConfig(
    dp_sample_s=30,                # 减少采样
    dp_sample_l=5,
    lateral_range=1.0,
    velocity_smooth_sigma=3.0,     # 增加平滑（减少震荡）
    acceleration_smooth_sigma=4.0
)
```

#### 激进驾驶
```python
aggressive_config = PlanningConfig(
    target_speed=20.0,             # 更高目标速度
    w_cost_smooth=0.5,             # 降低平滑度要求
    w_cost_ref=1.0,                # 降低参考线权重（允许更大偏离）
    lateral_range=2.0
)
```

#### 保守驾驶
```python
conservative_config = PlanningConfig(
    target_speed=10.0,             # 较低目标速度
    w_cost_smooth=2.0,             # 提高平滑度要求
    w_cost_ref=5.0,                # 提高参考线权重（更贴近中心线）
    w_cost_collision=200.0,        # 提高碰撞代价（更远离边界）
    lateral_range=1.0
)
```

---

## 5. 状态设置

### 5.1 初始状态

```python
from s_turn_planner import InitialState

# 从静止启动
init_state = InitialState(
    s=0.0,      # 起始弧长位置 (m)
    l=0.0,      # 起始横向偏移 (m)，0表示在中心线
    v=0.0,      # 起始速度 (m/s)
    a=0.0       # 起始加速度 (m/s²)
)

# 运动起点
init_state = InitialState(
    s=0.0,
    l=0.0,
    v=10.0,     # 初速度10 m/s
    a=0.0
)

# 偏离中心线起点
init_state = InitialState(
    s=0.0,
    l=0.5,      # 偏离中心线0.5m（向左）
    v=5.0,
    a=0.0
)
```

### 5.2 目标状态

```python
from s_turn_planner import TargetState

# 默认：道路终点，静止停车
target_state = TargetState(
    s=None,     # None表示道路终点
    l=0.0,      # 回到中心线
    v=0.0,      # 停车
    a=0.0
)

# 指定终点位置
target_state = TargetState(
    s=100.0,    # 在100m处结束
    l=0.0,
    v=0.0,
    a=0.0
)

# 通过型（不停车）
target_state = TargetState(
    s=None,
    l=0.0,
    v=15.0,     # 保持15 m/s通过终点
    a=0.0
)
```

### 5.3 常见场景配置

#### 场景1：从静止启动到静止停车
```python
init = InitialState(s=0.0, l=0.0, v=0.0, a=0.0)
target = TargetState(s=None, l=0.0, v=0.0, a=0.0)
```

#### 场景2：匀速通过
```python
init = InitialState(s=0.0, l=0.0, v=15.0, a=0.0)
target = TargetState(s=None, l=0.0, v=15.0, a=0.0)
```

#### 场景3：加速通过
```python
init = InitialState(s=0.0, l=0.0, v=5.0, a=0.0)
target = TargetState(s=None, l=0.0, v=20.0, a=0.0)
```

#### 场景4：减速停车
```python
init = InitialState(s=0.0, l=0.0, v=20.0, a=0.0)
target = TargetState(s=None, l=0.0, v=0.0, a=0.0)
```

---

## 6. 轨迹生成

### 6.1 基础轨迹生成

```python
from s_turn_planner import FrenetPlanner

# 创建规划器
planner = FrenetPlanner(road, vehicle, config)

# 生成轨迹
trajectory, debug_info = planner.generate_trajectory(init_state, target_state)

# 轨迹是TrajectoryPoint对象的列表
print(f"生成 {len(trajectory)} 个轨迹点")
print(f"总时间: {trajectory[-1].t:.2f} s")
print(f"总距离: {trajectory[-1].s:.2f} m")
```

### 6.2 访问轨迹数据

每个轨迹点包含以下属性：

```python
for i, point in enumerate(trajectory):
    print(f"点 {i}:")
    print(f"  时间: {point.t:.2f} s")
    print(f"  位置: ({point.x:.2f}, {point.y:.2f}) m")
    print(f"  弧长: {point.s:.2f} m")
    print(f"  横向偏移: {point.l:.2f} m")
    print(f"  速度: {point.v:.2f} m/s")
    print(f"  加速度: {point.a:.2f} m/s²")
    print(f"  Jerk: {point.jerk:.2f} m/s³")
    print(f"  航向角: {point.theta:.2f} rad")
    print(f"  曲率: {point.kappa:.4f} 1/m")
```

### 6.3 调试信息

```python
# debug_info包含中间结果
s_samples = debug_info['s_samples']    # 采样点的s值
l_dp = debug_info['l_dp']              # DP路径
l_smooth = debug_info['l_smooth']      # QP平滑路径
v_profile = debug_info['v_profile']    # 速度曲线
a_profile = debug_info['a_profile']    # 加速度曲线
```

### 6.4 导出轨迹数据

```python
import csv
import numpy as np

# 导出为CSV
def export_trajectory_csv(trajectory, filename='trajectory.csv'):
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['time', 'arc_length', 'x', 'y', 'velocity',
                        'acceleration', 'heading', 'curvature',
                        'lateral_offset', 'jerk'])
        for p in trajectory:
            writer.writerow([p.t, p.s, p.x, p.y, p.v, p.a,
                           p.theta, p.kappa, p.l, p.jerk])
    print(f"轨迹已导出到 {filename}")

# 导出为NumPy数组
def trajectory_to_numpy(trajectory):
    data = np.array([[p.t, p.s, p.x, p.y, p.v, p.a, p.theta,
                      p.kappa, p.l, p.jerk] for p in trajectory])
    return data

# 使用
export_trajectory_csv(trajectory)
data = trajectory_to_numpy(trajectory)
np.save('trajectory.npy', data)
```

---

## 7. 可视化

### 7.1 完整可视化

```python
from s_turn_planner.visualization import PlannerVisualizer
import matplotlib.pyplot as plt

# 创建可视化器
visualizer = PlannerVisualizer(road, vehicle)

# 生成完整可视化（8个子图）
fig = visualizer.visualize_planning(
    trajectory,
    s_samples=debug_info['s_samples'],
    l_dp=debug_info['l_dp'],
    l_smooth=debug_info['l_smooth']
)

# 保存和显示
plt.savefig('planning_result.png', dpi=150, bbox_inches='tight')
plt.show()
```

### 7.2 只可视化道路

```python
from s_turn_planner.visualization import RoadVisualizer

visualizer = RoadVisualizer(road)
fig = visualizer.plot_road(figsize=(16, 10))
plt.savefig('road.png', dpi=150)
plt.show()
```

### 7.3 自定义可视化

```python
import numpy as np
import matplotlib.pyplot as plt

# 提取数据
t = np.array([p.t for p in trajectory])
v = np.array([p.v for p in trajectory])
a = np.array([p.a for p in trajectory])
x = np.array([p.x for p in trajectory])
y = np.array([p.y for p in trajectory])

# 创建自定义图表
fig, axes = plt.subplots(2, 2, figsize=(12, 8))

# 时间-速度
axes[0, 0].plot(t, v, 'b-', linewidth=2)
axes[0, 0].set_xlabel('Time (s)')
axes[0, 0].set_ylabel('Velocity (m/s)')
axes[0, 0].set_title('Velocity Profile')
axes[0, 0].grid(True)

# 时间-加速度
axes[0, 1].plot(t, a, 'r-', linewidth=2)
axes[0, 1].set_xlabel('Time (s)')
axes[0, 1].set_ylabel('Acceleration (m/s²)')
axes[0, 1].set_title('Acceleration Profile')
axes[0, 1].grid(True)

# 轨迹平面图
axes[1, 0].plot(x, y, 'g-', linewidth=2)
axes[1, 0].plot(road.x, road.y, 'k--', alpha=0.5, label='Reference')
axes[1, 0].set_xlabel('X (m)')
axes[1, 0].set_ylabel('Y (m)')
axes[1, 0].set_title('Trajectory')
axes[1, 0].axis('equal')
axes[1, 0].grid(True)
axes[1, 0].legend()

# 速度-加速度相图
axes[1, 1].plot(v, a, 'm-', linewidth=2)
axes[1, 1].set_xlabel('Velocity (m/s)')
axes[1, 1].set_ylabel('Acceleration (m/s²)')
axes[1, 1].set_title('Phase Portrait')
axes[1, 1].grid(True)

plt.tight_layout()
plt.savefig('custom_visualization.png', dpi=150)
plt.show()
```

---

## 8. 高级功能

### 8.1 批量规划

```python
# 测试不同目标速度
target_speeds = [10, 15, 20, 25]
results = []

for speed in target_speeds:
    config = PlanningConfig(target_speed=speed)
    planner = FrenetPlanner(road, vehicle, config)
    trajectory, _ = planner.generate_trajectory()

    results.append({
        'target_speed': speed,
        'actual_max_speed': max(p.v for p in trajectory),
        'total_time': trajectory[-1].t,
        'trajectory': trajectory
    })

# 比较结果
for r in results:
    print(f"目标速度: {r['target_speed']} m/s, "
          f"实际最大速度: {r['actual_max_speed']:.2f} m/s, "
          f"总时间: {r['total_time']:.2f} s")
```

### 8.2 多车辆对比

```python
vehicles = {
    'sedan': VehicleParams(max_speed=30, max_acceleration=3.0),
    'suv': VehicleParams(max_speed=25, max_acceleration=2.5),
    'truck': VehicleParams(max_speed=20, max_acceleration=1.5)
}

trajectories = {}
for name, vehicle in vehicles.items():
    planner = FrenetPlanner(road, vehicle, config)
    traj, _ = planner.generate_trajectory()
    trajectories[name] = traj

# 可视化对比
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(12, 6))
for name, traj in trajectories.items():
    t = [p.t for p in traj]
    v = [p.v for p in traj]
    ax.plot(t, v, linewidth=2, label=name)

ax.set_xlabel('Time (s)', fontsize=12)
ax.set_ylabel('Velocity (m/s)', fontsize=12)
ax.set_title('Vehicle Comparison', fontsize=14, fontweight='bold')
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3)
plt.show()
```

### 8.3 参数敏感性分析

```python
import numpy as np

# 测试横向加速度的影响
lateral_accs = np.linspace(2.0, 6.0, 5)
max_speeds_achieved = []

for lat_acc in lateral_accs:
    vehicle = VehicleParams(comfort_lateral_acc=lat_acc)
    planner = FrenetPlanner(road, vehicle, config)
    trajectory, _ = planner.generate_trajectory()
    max_speeds_achieved.append(max(p.v for p in trajectory))

# 绘制结果
plt.figure(figsize=(10, 6))
plt.plot(lateral_accs, max_speeds_achieved, 'o-', linewidth=2, markersize=8)
plt.xlabel('Lateral Acceleration Limit (m/s²)', fontsize=12)
plt.ylabel('Max Speed Achieved (m/s)', fontsize=12)
plt.title('Sensitivity Analysis: Lateral Acceleration vs Max Speed',
          fontsize=14, fontweight='bold')
plt.grid(True, alpha=0.3)
plt.show()
```

---

## 9. 最佳实践

### 9.1 推荐工作流程

```python
# 1. 设置中文字体
from s_turn_planner.utils import setup_chinese_font
setup_chinese_font()

# 2. 定义场景
road_params = SCurveParams(...)
vehicle = VehicleParams(...)
config = PlanningConfig(...)
init_state = InitialState(...)
target_state = TargetState(...)

# 3. 生成道路和规划器
road = SCurveRoad(road_params)
road.generate_road()
planner = FrenetPlanner(road, vehicle, config)

# 4. 生成轨迹
trajectory, debug_info = planner.generate_trajectory(init_state, target_state)

# 5. 验证结果
max_speed = max(p.v for p in trajectory)
max_acc = max(p.a for p in trajectory)
max_jerk = max(abs(p.jerk) for p in trajectory)

print(f"最大速度: {max_speed:.2f} m/s (限制: {vehicle.max_speed} m/s)")
print(f"最大加速度: {max_acc:.2f} m/s² (限制: {vehicle.max_acceleration} m/s²)")
print(f"最大Jerk: {max_jerk:.2f} m/s³ (限制: {vehicle.max_jerk} m/s³)")

# 6. 可视化和保存
visualizer = PlannerVisualizer(road, vehicle)
fig = visualizer.visualize_planning(trajectory, **debug_info)
plt.savefig('result.png', dpi=150, bbox_inches='tight')

# 7. 导出数据
export_trajectory_csv(trajectory)
```

### 9.2 性能优化建议

1. **减少采样点数**：如果只需要粗略结果
   ```python
   config = PlanningConfig(dp_sample_s=30, dp_sample_l=5)
   road_params = SCurveParams(num_points=500)
   ```

2. **关闭实时显示**：批量处理时
   ```python
   # 只保存，不显示
   plt.savefig('result.png')
   plt.close()  # 不调用plt.show()
   ```

3. **使用合适的精度**：权衡速度和精度
   ```python
   # 快速预览
   quick_config = PlanningConfig(dp_sample_s=20)

   # 最终结果
   final_config = PlanningConfig(dp_sample_s=100)
   ```

### 9.3 常见陷阱

❌ **错误示例**：
```python
# 1. 忘记生成道路
road = SCurveRoad(params)
# 没有调用 road.generate_road()
planner = FrenetPlanner(road, ...)  # 会报错

# 2. 参数不匹配
vehicle = VehicleParams(max_speed=10)
config = PlanningConfig(target_speed=20)  # 目标速度超过最大速度

# 3. 道路太窄
road_params = SCurveParams(road_width=1.5)
vehicle = VehicleParams(width=2.0)  # 车比路宽
```

✅ **正确示例**：
```python
# 1. 始终生成道路
road = SCurveRoad(params)
road.generate_road()  # ✓

# 2. 确保参数一致
vehicle = VehicleParams(max_speed=20)
config = PlanningConfig(target_speed=15)  # ✓

# 3. 留出安全裕度
road_params = SCurveParams(road_width=3.5)
vehicle = VehicleParams(width=2.0)  # ✓ 留有余量
```

---

## 10. 故障排除

### 问题1：规划失败或轨迹异常

**可能原因**：
- 参数配置不合理
- 道路太窄
- 速度要求太高

**解决方案**：
```python
# 检查道路宽度
print(f"道路宽度: {road.params.road_width} m")
print(f"车辆宽度: {vehicle.width} m")
assert road.params.road_width > vehicle.width + 0.5  # 至少留0.5m余量

# 降低速度要求
config = PlanningConfig(target_speed=10.0)  # 从低开始

# 增大横向搜索范围
config = PlanningConfig(lateral_range=2.0)
```

### 问题2：速度曲线不平滑

**解决方案**：
```python
# 增加平滑参数
config = PlanningConfig(
    velocity_smooth_sigma=3.0,        # 增大
    acceleration_smooth_sigma=4.0     # 增大
)

# 增加采样点
config = PlanningConfig(
    dp_sample_s=100,                  # 增多
    speed_sample_points=300
)
```

### 问题3：中文显示乱码

**解决方案**：
```python
# 方法1：使用字体设置工具
from s_turn_planner.utils import setup_chinese_font
setup_chinese_font()

# 方法2：手动设置
import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False
```

### 问题4：计算时间过长

**解决方案**：
```python
# 减少采样点
config = PlanningConfig(
    dp_sample_s=30,        # 默认50
    dp_sample_l=5,         # 默认7
)

road_params = SCurveParams(
    num_points=500         # 默认1000
)
```

### 问题5：轨迹超出道路边界

**解决方案**：
```python
# 增大碰撞权重
config = PlanningConfig(
    w_cost_collision=200.0  # 默认100.0
)

# 减小横向搜索范围
config = PlanningConfig(
    lateral_range=1.0       # 默认1.5
)

# 增大道路宽度
road_params = SCurveParams(
    road_width=4.0          # 默认3.5
)
```

---

## 附录A：完整示例程序

### 示例1：基础规划

见 `examples/basic_planning.py`

### 示例2：道路可视化

见 `examples/road_visualization.py`

### 示例3：参数对比

```python
# 创建文件：examples/parameter_comparison.py
import sys
from pathlib import Path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from s_turn_planner import *
from s_turn_planner.utils import setup_chinese_font
import matplotlib.pyplot as plt
import numpy as np

setup_chinese_font()

# 创建道路
road = SCurveRoad(SCurveParams())
road.generate_road()

# 测试不同配置
configs = {
    '保守': PlanningConfig(target_speed=10.0, w_cost_collision=200.0),
    '标准': PlanningConfig(target_speed=15.0),
    '激进': PlanningConfig(target_speed=20.0, w_cost_smooth=0.5)
}

results = {}
for name, config in configs.items():
    planner = FrenetPlanner(road, VehicleParams(), config)
    traj, _ = planner.generate_trajectory()
    results[name] = traj

# 可视化对比
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

for name, traj in results.items():
    t = np.array([p.t for p in traj])
    s = np.array([p.s for p in traj])
    v = np.array([p.v for p in traj])
    a = np.array([p.a for p in traj])

    axes[0, 0].plot(t, v, label=name, linewidth=2)
    axes[0, 1].plot(t, a, label=name, linewidth=2)
    axes[1, 0].plot(s, v, label=name, linewidth=2)
    axes[1, 1].plot(v, a, label=name, linewidth=2)

axes[0, 0].set_title('时间-速度')
axes[0, 0].set_xlabel('时间 (s)')
axes[0, 0].set_ylabel('速度 (m/s)')
axes[0, 0].legend()
axes[0, 0].grid(True)

axes[0, 1].set_title('时间-加速度')
axes[0, 1].set_xlabel('时间 (s)')
axes[0, 1].set_ylabel('加速度 (m/s²)')
axes[0, 1].legend()
axes[0, 1].grid(True)

axes[1, 0].set_title('弧长-速度')
axes[1, 0].set_xlabel('弧长 (m)')
axes[1, 0].set_ylabel('速度 (m/s)')
axes[1, 0].legend()
axes[1, 0].grid(True)

axes[1, 1].set_title('速度-加速度相图')
axes[1, 1].set_xlabel('速度 (m/s)')
axes[1, 1].set_ylabel('加速度 (m/s²)')
axes[1, 1].legend()
axes[1, 1].grid(True)

plt.tight_layout()
plt.savefig('parameter_comparison.png', dpi=150)
plt.show()
```

---

## 附录B：API速查表

### 主要类

| 类 | 用途 | 关键方法 |
|----|------|---------|
| `SCurveRoad` | 道路生成 | `generate_road()` |
| `FrenetPlanner` | 路径规划 | `generate_trajectory()` |
| `PlannerVisualizer` | 结果可视化 | `visualize_planning()` |
| `RoadVisualizer` | 道路可视化 | `plot_road()` |

### 数据类

| 类 | 属性 |
|----|------|
| `SCurveParams` | 道路几何参数 |
| `VehicleParams` | 车辆动力学参数 |
| `PlanningConfig` | 规划算法配置 |
| `InitialState` | s, l, v, a |
| `TargetState` | s, l, v, a |
| `TrajectoryPoint` | t, s, x, y, v, a, theta, kappa, l, jerk |

---

## 总结

本使用指南涵盖了S-Turn Path Planner的所有主要功能和使用场景。通过这些示例和最佳实践，您应该能够：

✅ 配置各种道路场景
✅ 调整车辆和规划参数
✅ 生成和分析轨迹
✅ 创建自定义可视化
✅ 解决常见问题

如有任何问题或建议，欢迎提交Issue或Pull Request！

**下一步**：
- 查看 `examples/` 目录中的示例程序
- 阅读源代码中的docstring
- 尝试不同的参数组合
- 贡献您的改进！
