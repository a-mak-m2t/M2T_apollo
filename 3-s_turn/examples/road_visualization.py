"""
道路可视化示例
演示如何生成和可视化S弯道路
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
import matplotlib

matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
import numpy as np
from s_turn_planner import SCurveParams, SCurveRoad
from s_turn_planner.visualization import RoadVisualizer
from s_turn_planner.utils import setup_chinese_font


def main():
    """主函数:演示S弯道路生成"""

    # 设置中文字体
    setup_chinese_font()

    # 定义S弯参数
    params = SCurveParams(
        straight_length_start=20.0,  # 起始直线20米
        straight_length_end=20.0,  # 结束直线20米
        curve1_length=40.0,  # 第一个弯道40米
        curve1_curvature_max=0.1,  # 左转,曲率半径≈10米
        transition_length=15.0,  # 过渡段15米
        curve2_length=40.0,  # 第二个弯道40米
        curve2_curvature_max=-0.1,  # 右转,曲率半径≈10米
        num_points=2000,  # 采样点数
    )

    # 生成道路
    print("Generating S-curve road...")
    print("\nRoad parameters:")
    print(f"  Road width: {params.road_width} m")
    print(f"  Start straight: {params.straight_length_start} m")
    print(
        f"  First curve: length={params.curve1_length} m, max curvature={params.curve1_curvature_max:.4f} 1/m, "
        f"min radius={1 / abs(params.curve1_curvature_max):.2f} m"
    )
    print(f"  Transition: {params.transition_length} m")
    print(
        f"  Second curve: length={params.curve2_length} m, max curvature={params.curve2_curvature_max:.4f} 1/m, "
        f"min radius={1 / abs(params.curve2_curvature_max):.2f} m"
    )
    print(f"  End straight: {params.straight_length_end} m")
    print(
        f"  Total length: {params.straight_length_start + params.curve1_length + params.transition_length + params.curve2_length + params.straight_length_end} m\n"
    )

    road = SCurveRoad(params)
    s, x, y, theta, kappa = road.generate_road()

    # 打印统计信息
    print("Generation complete!")
    print(f"  Number of samples: {len(s)}")
    print(f"  X range: [{x.min():.2f}, {x.max():.2f}] m")
    print(f"  Y range: [{y.min():.2f}, {y.max():.2f}] m")
    print(
        f"  Heading range: [{np.degrees(theta.min()):.2f}, {np.degrees(theta.max()):.2f}] deg"
    )
    print(f"  Curvature range: [{kappa.min():.4f}, {kappa.max():.4f}] 1/m\n")

    # 绘制道路
    visualizer = RoadVisualizer(road)
    visualizer.plot_road(figsize=(16, 10))
    plt.savefig("s_curve_road.png", dpi=150, bbox_inches="tight")
    print("Road visualization saved to: s_curve_road.png")

    plt.show()


if __name__ == "__main__":
    main()
