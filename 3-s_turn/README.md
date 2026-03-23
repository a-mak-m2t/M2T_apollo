# S-Turn Path Planner

[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

Apollo风格路径规划器 - S弯场景实现

基于Frenet坐标系的路径规划器，专门用于处理S弯道路场景。采用Apollo自动驾驶平台的EM Planner思想，结合动态规划(DP)和二次规划(QP)方法，生成平滑且符合车辆动力学约束的行驶轨迹。

## ✨ 主要特性

- 🚗 **Frenet坐标系规划**: 基于道路参考线的Frenet坐标系进行路径规划
- 🔍 **动态规划路径搜索**: 使用DP算法进行横向路径的全局最优搜索
- 📐 **二次规划路径优化**: 通过QP优化生成平滑的横向路径
- ⚡ **速度规划**: 考虑动力学约束、曲率限制和舒适性的速度规划
- 🎢 **Jerk约束**: 支持加加速度约束，提升乘坐舒适性
- 🛣️ **S弯道路生成**: 基于曲率连续的三次多项式生成平滑的S弯道路
- 📊 **丰富可视化**: 道路、轨迹、速度、加速度等多维度展示

## 📋 目录

- [快速开始](#快速开始)
- [安装](#安装)
- [使用文档](#使用文档)
- [项目结构](#项目结构)
- [核心算法](#核心算法)
- [配置参数](#配置参数)
- [示例](#示例)
- [API文档](#api文档)
- [常见问题](#常见问题)

## 🚀 快速开始

### 最简示例

```python
from s_turn_planner import (
    SCurveParams, SCurveRoad,
    VehicleParams, PlanningConfig,
    InitialState, TargetState,
    FrenetPlanner
)
from s_turn_planner.visualization import PlannerVisualizer
import matplotlib.pyplot as plt

# 1. 创建道路
road = SCurveRoad(SCurveParams())
road.generate_road()

# 2. 创建规划器
planner = FrenetPlanner(road, VehicleParams(), PlanningConfig())

# 3. 生成轨迹
trajectory, debug_info = planner.generate_trajectory()

# 4. 可视化
visualizer = PlannerVisualizer(road, VehicleParams())
visualizer.visualize_planning(trajectory, **debug_info)
plt.show()
```

运行结果：
```
开始路径规划...
  初始状态: s=0.0m, l=0.0m, v=0.0m/s, a=0.0m/s^2
  目标状态: s=130.0m, l=0.0m, v=0.0m/s, a=0.0m/s^2
  [1/4] DP路径搜索...
  [2/4] QP路径优化...
  [3/4] 速度规划...
  [4/4] 生成轨迹点...
规划完成! 生成 50 个轨迹点
```

## 💾 安装

### 系统要求

- Python >= 3.10
- NumPy >= 2.2.6
- SciPy >= 1.15.3
- Matplotlib >= 3.10.7

### 使用uv安装（推荐）

```bash
# 1. 安装uv（如果还没有安装）
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. 克隆项目
git clone <repository-url>
cd 3-s_turn

# 3. 使用uv安装依赖
uv sync

# 4. 运行示例
uv run python examples/basic_planning.py
```

### 使用pip安装

```bash
# 克隆项目
git clone <repository-url>
cd 3-s_turn

# 安装依赖
pip install -e .

# 运行示例
python examples/basic_planning.py
```

## 📚 使用文档

详细的使用文档请查看 [USER_GUIDE.md](USER_GUIDE.md)

### 快速导航

- [基础使用](USER_GUIDE.md#基础使用)
- [道路配置](USER_GUIDE.md#道路配置)
- [车辆参数](USER_GUIDE.md#车辆参数)
- [规划配置](USER_GUIDE.md#规划配置)
- [高级功能](USER_GUIDE.md#高级功能)
- [可视化定制](USER_GUIDE.md#可视化定制)

## 📁 项目结构

```
3-s_turn/
├── s_turn_planner/           # 核心包
│   ├── __init__.py
│   ├── models/               # 数据模型
│   │   ├── vehicle.py        # 车辆参数
│   │   ├── state.py          # 状态定义
│   │   ├── trajectory.py     # 轨迹点定义
│   │   └── road.py           # 道路模型
│   ├── planners/             # 规划器
│   │   └── frenet_planner.py # Frenet规划器
│   ├── visualization/        # 可视化
│   │   ├── road_visualizer.py        # 道路可视化
│   │   └── planner_visualizer.py     # 规划结果可视化
│   ├── utils/                # 工具函数
│   │   └── font_setup.py     # 字体设置
│   ├── config/               # 配置
│   │   └── planning_config.py # 规划配置
│   └── assets/               # 资源文件
│       └── simhei.ttf        # 中文字体
├── examples/                 # 示例程序
│   ├── basic_planning.py     # 基础规划示例
│   └── road_visualization.py # 道路可视化示例
├── tests/                    # 测试
├── docs/                     # 文档
├── pyproject.toml           # 项目配置
├── README.md                # 本文件
└── USER_GUIDE.md            # 详细使用文档
```

## 🧮 核心算法

### 1. 道路生成

使用三次多项式定义曲率函数，保证C2连续性：

```
道路结构：
[直线段] → [S弯1] → [过渡段] → [S弯2] → [直线段]
```

曲率函数：κ(u) = a₀ + a₁u + a₂u² + a₃u³

### 2. 路径规划

**动态规划(DP)**:
- 代价函数：J = w₁·平滑度 + w₂·参考线偏离 + w₃·碰撞风险
- 状态转移：从起点到终点的最优横向路径

**二次规划(QP)**:
- 目标函数：最小化路径曲率和偏离
- 约束条件：起点/终点约束、边界约束

### 3. 速度规划

考虑约束：
- 曲率限制：v² ≤ a_lat / κ
- 加速度约束：a_min ≤ a ≤ a_max
- Jerk约束：|j| ≤ j_max
- 前向/后向扫描确保可达性

## ⚙️ 配置参数

### 道路参数 (SCurveParams)

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `straight_length_start` | 20.0 | 起始直线段长度 (m) |
| `straight_length_end` | 20.0 | 结束直线段长度 (m) |
| `curve1_length` | 30.0 | 第一段曲线长度 (m) |
| `curve1_curvature_max` | 0.05 | 第一段最大曲率 (1/m) |
| `transition_length` | 20.0 | 过渡段长度 (m) |
| `curve2_length` | 30.0 | 第二段曲线长度 (m) |
| `curve2_curvature_max` | -0.05 | 第二段最大曲率 (1/m) |
| `road_width` | 3.5 | 道路宽度 (m) |
| `num_points` | 1000 | 采样点数 |

### 车辆参数 (VehicleParams)

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `max_speed` | 20.0 | 最大速度 (m/s) |
| `max_acceleration` | 2.0 | 最大加速度 (m/s²) |
| `max_deceleration` | -4.0 | 最大减速度 (m/s²) |
| `max_lateral_acc` | 4.0 | 最大横向加速度 (m/s²) |
| `comfort_lateral_acc` | 2.0 | 舒适横向加速度 (m/s²) |
| `max_jerk` | 2.0 | 最大加加速度 (m/s³) |
| `comfort_jerk` | 1.0 | 舒适加加速度 (m/s³) |
| `length` | 4.5 | 车长 (m) |
| `width` | 2.0 | 车宽 (m) |

### 规划配置 (PlanningConfig)

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `dp_sample_s` | 50 | 纵向采样点数 |
| `dp_sample_l` | 7 | 横向采样点数 |
| `lateral_range` | 1.5 | 横向搜索范围 (m) |
| `w_cost_smooth` | 1.0 | 平滑度权重 |
| `w_cost_ref` | 2.0 | 参考线权重 |
| `w_cost_collision` | 100.0 | 碰撞权重 |
| `target_speed` | 15.0 | 目标速度 (m/s) |
| `velocity_smooth_sigma` | 2.0 | 速度平滑参数 |
| `acceleration_smooth_sigma` | 3.0 | 加速度平滑参数 |

## 📊 可视化输出

规划器生成包含以下内容的可视化图表：

1. **道路平面图与规划轨迹**: 2D俯视图，颜色表示速度
2. **Frenet横向路径规划**: DP路径 vs QP平滑路径对比
3. **速度曲线**: 弧长-速度关系，显示速度限制
4. **加速度曲线**: 弧长-加速度关系，显示加速度约束
5. **Jerk曲线**: 弧长-加加速度关系，显示舒适度约束
6. **时间-速度曲线**: 时间域速度变化
7. **曲率对比**: 参考线曲率 vs 实际轨迹曲率
8. **时间-加速度曲线**: 时间域加速度变化

## 💡 示例

### 示例1：基础路径规划

```bash
uv run python examples/basic_planning.py
```

生成完整的路径规划结果和可视化图表。

### 示例2：道路可视化

```bash
uv run python examples/road_visualization.py
```

展示S弯道路的几何特性。

### 示例3：自定义场景

```python
from s_turn_planner import *

# 定义急弯道路
road_params = SCurveParams(
    curve1_curvature_max=0.1,  # 更急的弯道
    curve2_curvature_max=-0.1,
    road_width=3.0
)

# 定义运动车辆（非零初速度）
init_state = InitialState(s=0.0, l=0.0, v=10.0, a=0.0)
target_state = TargetState(s=None, l=0.0, v=5.0, a=0.0)

# 生成轨迹
road = SCurveRoad(road_params)
road.generate_road()
planner = FrenetPlanner(road, VehicleParams(), PlanningConfig())
trajectory, debug_info = planner.generate_trajectory(init_state, target_state)
```

## 📖 API文档

### 主要类

#### `SCurveRoad`
S弯道路生成器

```python
road = SCurveRoad(params: SCurveParams)
road.generate_road() -> Tuple[s, x, y, theta, kappa]
```

#### `FrenetPlanner`
Frenet坐标系路径规划器

```python
planner = FrenetPlanner(road: SCurveRoad,
                        vehicle: VehicleParams,
                        config: PlanningConfig)
trajectory, debug_info = planner.generate_trajectory(
    init_state: InitialState = None,
    target_state: TargetState = None
)
```

#### `PlannerVisualizer`
规划结果可视化器

```python
visualizer = PlannerVisualizer(road: SCurveRoad,
                                vehicle: VehicleParams)
fig = visualizer.visualize_planning(
    trajectory: List[TrajectoryPoint],
    s_samples: np.ndarray = None,
    l_dp: np.ndarray = None,
    l_smooth: np.ndarray = None
)
```

完整API文档请参考各模块的docstring。

## ❓ 常见问题

### Q: 如何调整规划速度？

A: 修改 `PlanningConfig` 中的 `target_speed` 参数：
```python
config = PlanningConfig(target_speed=20.0)  # 提高到20 m/s
```

### Q: 如何处理更急的弯道？

A: 调整道路参数的曲率和车辆的横向加速度：
```python
road_params = SCurveParams(curve1_curvature_max=0.15)  # 更大曲率
vehicle = VehicleParams(max_lateral_acc=6.0)  # 更高横向加速度
```

### Q: 中文字体显示不正常？

A: 确保 `simhei.ttf` 字体文件在 `s_turn_planner/assets/` 目录下，或者在代码中调用：
```python
from s_turn_planner.utils import setup_chinese_font
setup_chinese_font()
```

### Q: 如何保存轨迹数据？

A: 轨迹点包含所有信息，可以导出为CSV：
```python
import csv
with open('trajectory.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['t', 's', 'x', 'y', 'v', 'a', 'theta', 'kappa', 'l', 'jerk'])
    for p in trajectory:
        writer.writerow([p.t, p.s, p.x, p.y, p.v, p.a, p.theta, p.kappa, p.l, p.jerk])
```

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可证

MIT License

## 🙏 参考

- [Apollo自动驾驶平台](https://github.com/ApolloAuto/apollo) - EM Planner
- Frenet坐标系路径规划方法
- 动态规划与二次规划优化理论

## 📮 联系方式

如有问题或建议，请通过以下方式联系：

- 提交 [Issue](https://github.com/your-repo/issues)
- 发送邮件至 your-email@example.com

---

⭐ 如果这个项目对您有帮助，欢迎给个Star！
