"""
基础路径规划示例
演示如何使用S-Turn路径规划器进行基础的路径规划
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
import matplotlib

matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from s_turn_planner import (
    SCurveParams,
    SCurveRoad,
    VehicleParams,
    PlanningConfig,
    InitialState,
    TargetState,
    FrenetPlanner,
)
from s_turn_planner.visualization import PlannerVisualizer
from s_turn_planner.utils import setup_chinese_font


def main():
    """主函数"""
    print("=" * 60)
    print("Apollo-style Path Planner - Basic Example")
    print("=" * 60)

    # 设置中文字体
    setup_chinese_font()

    # 1. 创建S弯道路
    print("\n[Step 1] Generate S-curve road...")
    road_params = SCurveParams(
        straight_length_start=20.0,
        straight_length_end=20.0,
        curve1_length=40.0,
        curve1_curvature_max=0.02,
        transition_length=10.0,
        curve2_length=40.0,
        curve2_curvature_max=-0.02,
        road_width=3,
        num_points=2000,
    )

    road = SCurveRoad(road_params)
    road.generate_road()
    print(f"  Road generated: total length {road.s[-1]:.1f} m")

    # 2. 创建规划器
    print("\n[Step 2] Initialize planner...")
    vehicle = VehicleParams()
    config = PlanningConfig()

    planner = FrenetPlanner(road, vehicle, config)
    print("  Planner initialized")

    # 3. 设置初始和目标状态
    print("\n[Step 3] Set planning boundary conditions...")

    # 场景: 从静止启动, 到终点静止停车
    init_state = InitialState(s=0.0, l=0.0, v=0.0, a=0.0)
    target_state = TargetState(s=None, l=0.0, v=0.0, a=0.0)

    # 4. 生成完整轨迹
    print("\n[Step 4] Run path planning...")
    trajectory, debug_info = planner.generate_trajectory(init_state, target_state)

    # 5. 可视化
    print("\n[Step 5] Generate visualization...")
    visualizer = PlannerVisualizer(road, vehicle)
    visualizer.visualize_planning(
        trajectory,
        s_samples=debug_info["s_samples"],
        l_dp=debug_info["l_dp"],
        l_smooth=debug_info["l_smooth"],
    )

    plt.savefig("path_planning_result.png", dpi=150, bbox_inches="tight")
    print("Visualization saved to: path_planning_result.png")

    # 6. 输出统计信息
    print("\n" + "=" * 60)
    print("Planning result statistics:")
    print("=" * 60)
    print(f"  Trajectory points: {len(trajectory)}")
    print(f"  Total distance: {trajectory[-1].s:.2f} m")
    print(f"  Total time: {trajectory[-1].t:.2f} s")
    print(f"  Average speed: {trajectory[-1].s / trajectory[-1].t:.2f} m/s")
    print(f"  Max speed: {max(p.v for p in trajectory):.2f} m/s")
    print(f"  Max acceleration: {max(p.a for p in trajectory):.2f} m/s^2")
    print(f"  Min acceleration: {min(p.a for p in trajectory):.2f} m/s^2")
    print(f"  Max lateral offset: {max(abs(p.l) for p in trajectory):.2f} m")
    print(f"  Initial speed: {trajectory[0].v:.2f} m/s")
    print(f"  Final speed: {trajectory[-1].v:.2f} m/s")
    print("=" * 60)

    plt.show()


if __name__ == "__main__":
    main()
