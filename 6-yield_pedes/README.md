# Pedestrian Yielding Safety System

智能行人礼让安全系统 - 基于计算机视觉的实时行人检测、跟踪和安全控制系统。

## 系统概述

本系统集成了行人检测、跟踪、距离估算和安全评估功能,能够实时监控车辆前方的行人,评估碰撞风险,并在必要时触发紧急制动,从而最大限度地保护行人安全。

### 核心功能

- **实时检测与跟踪**: 基于YOLOv8深度学习模型的高精度行人检测和ByteTrack多目标跟踪
- **距离估算**: 单目视觉测距技术,精度±0.5m
- **四级风险评估**: SAFE(>10m) / WARNING(5-10m) / DANGER(2-5m) / EMERGENCY(<2m)
- **智能决策**: 根据风险等级自动选择控制策略(正常/减速/强制动/紧急制动)
- **GUI界面**: 直观的图形界面,支持摄像头/视频文件输入,实时可视化显示
- **控制指令输出**: 标准化的控制指令格式,便于与车辆控制系统集成

### 技术特点

- **轻量高效**: YOLOv8n模型,实时处理>20 FPS
- **单目方案**: 仅需普通摄像头,无需额外传感器
- **模块化设计**: 清晰的三层架构(GUI/业务逻辑/感知处理)
- **灵活配置**: JSON配置文件,支持运行时参数调整

## 快速开始

### 1. 安装依赖

无需安装（使用容器）

### 2. 启动GUI应用

```bash
python app.py
```

### 3. 使用系统

1. **选择输入源**: 在控制面板选择摄像头或视频文件
2. **选择模型**: 选择检测模型(yolov8n/s/m)
3. **配置安全阈值**: 根据实际需求调整距离阈值
4. **点击开始**: 启动系统,实时查看检测结果

## 系统架构

```
┌─────────────────────────────────────────┐
│   GUI应用层 - 可视化展示和交互          │
├─────────────────────────────────────────┤
│   业务逻辑层 - 安全评估和智能决策       │
├─────────────────────────────────────────┤
│   感知处理层 - 检测跟踪和距离估算       │
└─────────────────────────────────────────┘
```

### 主要模块

- **InputManager**: 输入源管理(摄像头/视频文件)
- **Processor**: 感知处理核心(检测+跟踪+测距)
- **SafetyAssessment**: 安全评估(风险分级+路径判断+TTC计算)
- **DecisionEngine**: 决策引擎(综合决策+控制策略)
- **ControlCommandGenerator**: 控制指令生成
- **DisplayController**: 显示控制(可视化渲染)
- **ProcessingThread**: 视频处理线程(异步处理)
- **MainApplication**: 主应用程序窗口

## 配置说明

配置文件: `config.json`

```json
{
  "camera": {
    "focal_length": 800,           // 相机焦距(像素)
    "pedestrian_height": 1.7,      // 行人平均身高(米)
    "default_camera_id": 0         // 默认摄像头ID
  },
  "safety": {
    "warning_distance": 10.0,      // 警告距离(米)
    "danger_distance": 5.0,        // 危险距离(米)
    "emergency_distance": 2.0,     // 紧急距离(米)
    "vehicle_width": 1.8,          // 车辆宽度(米)
    "reaction_time": 0.2           // 系统反应时间(秒)
  }
}
```

## 性能指标

| 指标 | 目标值 |
|------|--------|
| 端到端延迟 | < 100ms |
| 检测准确率 | > 95% |
| 跟踪稳定性 | ID切换 < 5% |
| 距离精度 | ±0.5m |
| 制动响应 | < 200ms |
| 系统帧率 | > 20 FPS |

## 目录结构

```
6-yield_pedes/
├── lib/
│   ├── business/              # 业务逻辑层
│   │   ├── safety_assessment.py
│   │   ├── decision_engine.py
│   │   └── control_command_generator.py
│   ├── gui/                   # GUI应用层
│   │   ├── input_manager.py
│   │   ├── display_controller.py
│   │   ├── processing_thread.py
│   │   ├── control_panel.py
│   │   └── main_application.py
│   ├── detectors/             # 检测器模块
│   ├── trackers/              # 跟踪器模块
│   ├── depth_estimators/      # 深度估计模块
│   ├── data_models.py         # 数据模型
│   ├── processor.py           # 感知处理核心
│   └── config.py              # 配置管理
├── examples/                  # 示例代码
├── config.json                # 配置文件
├── app.py                     # 应用启动脚本
└── pyproject.toml             # 项目配置
```

## 开发说明

### 运行示例

```bash
# 基础感知示例(不含GUI)
python examples/perception.py --video path/to/video.mp4

# 完整GUI应用
python app.py
```

### 扩展开发

系统采用模块化设计,便于扩展:

- **添加新的检测器**: 继承`BaseDetector`类
- **添加新的跟踪器**: 继承`BaseTracker`类
- **修改决策逻辑**: 修改`DecisionEngine.process_tracks()`
- **自定义可视化**: 修改`DisplayController`渲染方法

## License

Apache License 2.0

## 联系方式

- 项目主页: https://github.com/wheelos/apollo-hk
- Issue tracker: https://github.com/wheelos/apollo-hk/issues
