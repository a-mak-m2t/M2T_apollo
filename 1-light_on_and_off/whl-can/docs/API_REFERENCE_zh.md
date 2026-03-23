# WHL-CAN API 参考手册

本文档提供 WHL-CAN 库的完整 API 文档。

## 目录

- [概述](#概述)
- [核心类](#核心类)
- [通信层](#通信层)
- [消息构建器](#消息构建器)
- [配置](#配置)
- [错误处理](#错误处理)
- [示例](#示例)

## 概述

WHL-CAN 为 Apollo Cyber RT 通信提供三层架构：

1. **底层**：直接通道通信 (`CyberCore`)
2. **中层**：基于类型的消息传递与主题映射 (`TopicMapper`)
3. **高层**：按需订阅和高级回调 (`SubscriptionManager`)

主要入口点是 `CyberAPI` 类，它集成了所有三层。

## 核心类

### `WhlCanController`

主控制器类，集成键盘输入与 Cyber RT 通信。

#### 构造函数

```python
WhlCanController()
```

使用默认配置创建新的控制器实例。

#### 方法

##### `initialize() -> bool`

初始化 Cyber RT 通信并创建发布者。

**返回值:**
- `bool`: 初始化成功返回 True，否则返回 False

**示例:**
```python
controller = WhlCanController()
if controller.initialize():
    print("准备开始")
else:
    print("初始化失败")
```

##### `start() -> None`

启动 UI 和控制循环。此方法将阻塞直到用户退出。

**示例:**
```python
controller = WhlCanController()
if controller.initialize():
    controller.start()  # 阻塞直到按下 'q'
```

##### `stop() -> None`

停止控制器并清理资源。

**示例:**
```python
controller.stop()
```

##### `get_control_state() -> Dict[str, Any]`

获取当前控制状态的字典。

**返回值:**
- `Dict[str, Any]`: 包含当前控制参数的字典

**键值:**
- `speed`: 当前速度 (float)
- `steering`: 当前转向角度 (float)
- `brake`: 当前刹车压力 (float)
- `gear`: 当前档位 (int)
- `epb`: 电子驻车制动状态 (int)
- `turn_signal_threshold`: 自动转向信号阈值 (float)
- `high_beam`: 远光灯状态 (bool)
- `low_beam`: 近光灯状态 (bool)
- `horn`: 喇叭状态 (bool)
- `emergency_light`: 应急灯状态 (bool)
- `manual_turn_signal`: 手动转向信号状态 (int)

**示例:**
```python
state = controller.get_control_state()
print(f"当前速度: {state['speed']} m/s")
print(f"当前转向: {state['steering']}%")
```

### `CyberAPI`

集成所有通信层的高级 API。

#### 构造函数

```python
CyberAPI(node_name: str, use_default_mappings: bool = True)
```

**参数:**
- `node_name`: Cyber RT 节点的唯一名称
- `use_default_mappings`: 是否加载默认的 Apollo 主题映射

#### 上下文管理器支持

```python
with CyberAPI("my_node") as api:
    # API 自动初始化和清理
    api.send_by_type(message)
```

#### 方法

##### `initialize() -> bool`

初始化 API 和 Cyber RT 通信。

**返回值:**
- `bool`: 成功返回 True，否则返回 False

##### `shutdown() -> None`

关闭 API 并清理资源。

##### `send_message(channel: str, message: Message) -> bool`

向特定通道发送 protobuf 消息（底层接口）。

**参数:**
- `channel`: 目标通道名称
- `message`: Protobuf 消息对象

**返回值:**
- `bool`: 成功返回 True，否则返回 False

**示例:**
```python
success = api.send_message("/apollo/control", control_message)
```

##### `send_by_type(message: Message) -> bool`

使用基于类型的通道映射发送消息（中层接口）。

**参数:**
- `message`: Protobuf 消息对象

**返回值:**
- `bool`: 成功返回 True，否则返回 False

**示例:**
```python
control_cmd = builder.build()
success = api.send_by_type(control_cmd)  # 自动路由到 /apollo/control
```

##### `subscribe_to_type(message_type: Type[Message], callback: Callable) -> bool`

订阅特定类型的消息（高层接口）。

**参数:**
- `message_type`: Protobuf 消息类
- `callback`: 接收到消息时调用的函数

**返回值:**
- `bool`: 订阅成功返回 True，否则返回 False

**回调函数签名:**
```python
def callback(channel: str, message: Message) -> None:
    pass
```

**示例:**
```python
def on_chassis(channel: str, message):
    print(f"速度: {message.speed_mps}")

api.subscribe_to_type(ChassisType, on_chassis)
```

##### `subscribe_to_chassis(callback: Callable) -> bool`

订阅底盘消息的便捷方法。

**参数:**
- `callback`: 接收到底盘消息时调用的函数

**返回值:**
- `bool`: 订阅成功返回 True，否则返回 False

##### `subscribe_to_localization(callback: Callable) -> bool`

订阅定位消息的便捷方法。

**参数:**
- `callback`: 接收到定位消息时调用的函数

**返回值:**
- `bool`: 订阅成功返回 True，否则返回 False

##### `add_callback(channel: str, callback: Callable, **kwargs) -> bool`

添加带有条件和选项的高级回调。

**参数:**
- `channel`: 通道名称
- `callback`: 回调函数
- `priority`: 回调优先级（越高越先执行）
- `condition`: 返回 bool 值以过滤消息的函数
- `once`: 如果为 True，回调在首次执行后被移除
- `rate_limit`: 最大回调频率（每秒调用次数）

**返回值:**
- `bool`: 回调添加成功返回 True

**示例:**
```python
# 条件回调 - 仅用于高速
api.add_callback(
    "/apollo/chassis",
    lambda ch, msg: print("高速！"),
    condition=lambda ch, msg: msg.speed_mps > 10.0,
    priority=10
)

# 限频回调
api.add_callback(
    "/apollo/control",
    lambda ch, msg: print("控制更新"),
    rate_limit=2.0  # 每秒最多 2 次调用
)

# 一次性回调
api.add_callback(
    "/apollo/chassis",
    lambda ch, msg: print("第一条底盘消息"),
    once=True
)
```

##### `get_latest_message(channel: str) -> Optional[Message]`

获取通道中最新的消息。

**参数:**
- `channel`: 通道名称

**返回值:**
- `Optional[Message]`: 最新消息，如果没有接收到消息则返回 None

##### `wait_for_message(channel: str, timeout: float = 5.0) -> Optional[Message]`

等待通道上的消息，带超时。

**参数:**
- `channel`: 通道名称
- `timeout`: 最大等待时间（秒）

**返回值:**
- `Optional[Message]`: 接收到的消息，超时则返回 None

**示例:**
```python
# 最多等待 10 秒获取底盘消息
chassis_msg = api.wait_for_message("/apollo/chassis", timeout=10.0)
if chassis_msg:
    print(f"接收到速度: {chassis_msg.speed_mps}")
else:
    print("未接收到底盘消息")
```

##### `get_subscription_stats(channel: str) -> Optional[Dict]`

获取订阅的统计信息。

**参数:**
- `channel`: 通道名称

**返回值:**
- `Optional[Dict]`: 统计字典，如果通道未订阅则返回 None

**统计键值:**
- `message_count`: 接收的消息总数
- `callback_count`: 执行的回调总数
- `start_time`: 订阅开始时间戳
- `last_message_time`: 最后消息时间戳

##### `get_all_subscriptions() -> List[str]`

获取所有已订阅通道的列表。

**返回值:**
- `List[str]`: 通道名称列表

##### `get_published_channels() -> List[str]`

获取所有已发布通道的列表。

**返回值:**
- `List[str]`: 通道名称列表

##### `get_subscribed_channels() -> List[str]`

获取所有已订阅通道的列表。

**返回值:**
- `List[str]`: 通道名称列表

##### `get_all_mappings() -> Dict[str, str]`

获取所有注册的主题映射。

**返回值:**
- `Dict[str, str]`: 从消息类型名称到通道的映射

##### `get_channel_by_type(message_type: Type[Message]) -> Optional[str]`

获取消息类型对应的通道名称。

**参数:**
- `message_type`: Protobuf 消息类

**返回值:**
- `Optional[str]`: 通道名称，如果未映射则返回 None

### `RichUI`

使用 Rich 库的现代终端用户界面。

#### 构造函数

```python
RichUI(control_callback: Optional[Callable] = None)
```

**参数:**
- `control_callback`: 控制状态更改时调用的函数

#### 方法

##### `start() -> None`

启动 UI 和键盘输入处理。此方法将阻塞直到用户退出。

##### `stop() -> None`

停止 UI 并清理资源。

##### `get_control_state() -> Dict[str, Any]`

获取当前控制状态（与 `WhlCanController.get_control_state()` 格式相同）。

## 通信层

### `CyberCore`

底层 Cyber RT 通信接口。

#### 构造函数

```python
CyberCore(node_name: str)
```

#### 方法

##### `initialize() -> bool`

初始化 Cyber RT 节点。

##### `shutdown() -> None`

关闭 Cyber RT 节点。

##### `create_publisher(channel: str, message_type: Type[Message]) -> bool`

为通道创建发布者。

##### `create_subscriber(channel: str, message_type: Type[Message], callback: Callable) -> bool`

为通道创建订阅者。

##### `publish(channel: str, message: Message) -> bool`

向通道发布消息。

### `TopicMapper`

提供类型到通道映射的中层接口。

#### 构造函数

```python
TopicMapper(cyber_core: CyberCore)
```

#### 方法

##### `register_mapping(name: str, channel: str, message_type: Type[Message], description: str = "") -> None`

注册从消息类型到通道的映射。

**参数:**
- `name`: 映射名称（用于引用）
- `channel`: 通道名称
- `message_type`: Protobuf 消息类
- `description`: 可选描述

##### `get_channel_by_type(message_type: Type[Message]) -> Optional[str]`

获取消息类型对应的通道。

##### `publish_by_type(message: Message) -> bool`

使用类型映射发布消息。

##### `create_subscriber_for_type(message_type: Type[Message], callback: Callable) -> bool`

使用类型映射创建订阅者。

### `SubscriptionManager`

具有高级回调功能的高层订阅管理。

#### 构造函数

```python
SubscriptionManager(cyber_core: CyberCore, topic_mapper: TopicMapper = None)
```

#### 方法

##### `subscribe(channel: str, message_type: Type[Message]) -> bool`

订阅通道。

##### `add_callback(channel: str, callback: Callable, **options) -> bool`

添加带有高级选项的回调。

**选项:**
- `priority`: 执行优先级 (int)
- `condition`: 过滤函数
- `once`: 一次性执行 (bool)
- `rate_limit`: 速率限制 (float)

##### `remove_callback(channel: str, callback: Callable) -> bool`

移除特定回调。

##### `get_latest_message(channel: str) -> Optional[Message]`

获取通道中最新消息。

##### `wait_for_message(channel: str, timeout: float) -> Optional[Message]`

等待消息（带超时）。

## 消息构建器

### `ControlCommandBuilder`

用于创建 Apollo 控制命令的构建器。

#### 构造函数

```python
ControlCommandBuilder()
```

#### 方法

##### `set_header(module_name: str, sequence_num: int) -> 'ControlCommandBuilder'`

设置消息头信息。

##### `set_speed(speed: float) -> 'ControlCommandBuilder'`

设置目标速度（m/s）。

##### `set_steering_target(angle: float) -> 'ControlCommandBuilder'`

设置转向角度百分比（-100 到 100）。

##### `set_throttle(throttle: float) -> 'ControlCommandBuilder'`

设置油门百分比（0 到 100）。

##### `set_brake(brake: float) -> 'ControlCommandBuilder'`

设置刹车百分比（0 到 100）。

##### `set_gear(gear: int) -> 'ControlCommandBuilder'`

设置档位。

**档位值:**
- `0`: 空档
- `1`: 前进档
- `2`: 倒档
- `3`: 驻车档

##### `set_turn_signal(signal: int) -> 'ControlCommandBuilder'`

设置转向信号状态。

**信号值:**
- `0`: 无
- `1`: 左转
- `2`: 右转
- `3`: 危险报警

##### `set_high_beam(enabled: bool) -> 'ControlCommandBuilder'`

设置远光灯状态。

##### `set_low_beam(enabled: bool) -> 'ControlCommandBuilder'`

设置近光灯状态。

##### `set_horn(enabled: bool) -> 'ControlCommandBuilder'`

设置喇叭状态。

##### `build() -> Message`

构建最终的控制命令消息。

**返回值:**
- `Message`: Apollo 控制命令 protobuf

##### `reset() -> 'ControlCommandBuilder'`

将构建器重置为默认值。

#### 使用示例

```python
builder = ControlCommandBuilder()

# 方法链
cmd = (builder
       .set_header("my_module", 1)
       .set_speed(5.0)
       .set_steering_target(-10.0)  # 右转
       .set_brake(0.0)
       .set_gear(1)  # 前进档
       .set_turn_signal(2)  # 右转信号
       .set_low_beam(True)
       .build())

# 发送命令
api.send_by_type(cmd)

# 重置用于下一个命令
builder.reset()
```

## 配置

### Apollo 配置

`apollo_config` 模块处理 Apollo protobuf 消息的动态导入。

#### 函数

##### `import_control_cmd() -> Optional[Module]`

导入 Apollo 控制命令 protobuf 模块。

**返回值:**
- `Optional[Module]`: 包含 `ControlCommand` 类的模块，导入失败则返回 None

##### `import_chassis() -> Optional[Module]`

导入 Apollo 底盘 protobuf 模块。

##### `import_localization() -> Optional[Module]`

导入 Apollo 定位 protobuf 模块。

#### 示例

```python
from whl_can.config.apollo_config import import_control_cmd

control_pb2 = import_control_cmd()
if control_pb2:
    # 使用 control_pb2.ControlCommand
    cmd = control_pb2.ControlCommand()
else:
    print("Apollo 控制 protobuf 不可用")
```

### 默认主题映射

`DefaultTopicMapper` 提供预配置的 Apollo 主题映射：

```python
DEFAULT_MAPPINGS = {
    "control_command": "/apollo/control",
    "chassis": "/apollo/chassis",
    "localization": "/apollo/localization/pose",
    "planning": "/apollo/planning",
    "prediction": "/apollo/prediction",
    "routing": "/apollo/routing_response",
    "monitor": "/apollo/monitor",
}
```

## 错误处理

### 异常

#### `CyberAPIException`

API 错误的基础异常。

```python
try:
    api.send_message("/invalid/channel", message)
except CyberAPIException as e:
    print(f"API 错误: {e}")
```

### 错误模式

#### 初始化错误

```python
api = CyberAPI("my_node")
if not api.initialize():
    print("初始化失败 - 检查 Apollo 环境")
    sys.exit(1)
```

#### 消息发送错误

```python
success = api.send_by_type(message)
if not success:
    print("发送消息失败 - 检查通道和消息类型")
```

#### 订阅错误

```python
def error_handler(channel: str, message):
    try:
        # 处理消息
        speed = message.speed_mps
    except AttributeError as e:
        print(f"消息解析错误: {e}")

api.subscribe_to_chassis(error_handler)
```

### 最佳实践

1. **始终检查返回值** - 对于初始化和发送操作
2. **尽可能使用上下文管理器** - 实现自动清理
3. **在回调函数中处理消息解析错误**
4. **启动应用前验证 Apollo 环境**
5. **使用适当的日志级别** 进行调试

## 示例

### 基础发布者

```python
from whl_can.communication import CyberAPI
from whl_can.proto_handlers import ControlCommandBuilder

with CyberAPI("publisher_example") as api:
    builder = ControlCommandBuilder()

    for i in range(10):
        cmd = (builder
               .reset()
               .set_header("example", i)
               .set_speed(i * 0.5)
               .set_steering_target(i * 2.0)
               .build())

        if api.send_by_type(cmd):
            print(f"发送命令 {i}")
        else:
            print(f"发送命令 {i} 失败")

        time.sleep(0.1)
```

### 带回调的订阅者

```python
from whl_can.communication import CyberAPI

def on_chassis(channel: str, message):
    print(f"速度: {message.speed_mps:.2f} m/s")

def on_high_speed(channel: str, message):
    print("警告: 检测到高速！")

with CyberAPI("subscriber_example") as api:
    # 基础订阅
    api.subscribe_to_chassis(on_chassis)

    # 高速条件回调
    api.add_callback(
        "/apollo/chassis",
        on_high_speed,
        condition=lambda ch, msg: msg.speed_mps > 20.0
    )

    # 保持运行
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("正在关闭...")
```

### 双向通信

```python
from whl_can.communication import CyberAPI
from whl_can.proto_handlers import ControlCommandBuilder

def adaptive_control(chassis_channel: str, chassis_msg):
    """根据当前底盘状态调整控制"""
    current_speed = chassis_msg.speed_mps

    # 如果速度过快则减速
    if current_speed > 10.0:
        cmd = (builder
               .reset()
               .set_speed(5.0)  # 降低速度
               .set_brake(20.0)  # 轻微刹车
               .build())
        api.send_by_type(cmd)

with CyberAPI("adaptive_controller") as api:
    builder = ControlCommandBuilder()

    # 订阅底盘以获取反馈
    api.subscribe_to_chassis(adaptive_control)

    # 发送初始控制命令
    initial_cmd = (builder
                   .set_speed(8.0)
                   .set_gear(1)  # 前进档
                   .build())
    api.send_by_type(initial_cmd)

    # 保持运行
    try:
        while True:
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("停止自适应控制器...")
```

### 消息过滤和统计

```python
from whl_can.communication import CyberAPI, create_rate_limit_condition

def log_stats():
    stats = api.get_subscription_stats("/apollo/chassis")
    if stats:
        print(f"底盘消息: {stats['message_count']}")
        print(f"执行的回调: {stats['callback_count']}")

with CyberAPI("stats_example") as api:
    # 限频日志
    rate_limit = create_rate_limit_condition(1.0)  # 1 Hz
    api.add_callback(
        "/apollo/chassis",
        lambda ch, msg: log_stats(),
        condition=rate_limit
    )

    # 订阅底盘
    api.subscribe_to_chassis(lambda ch, msg: None)  # 静默订阅

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        # 打印最终统计
        for channel in api.get_all_subscriptions():
            stats = api.get_subscription_stats(channel)
            if stats:
                print(f"\n{channel} 的最终统计:")
                print(f"  消息数: {stats['message_count']}")
                print(f"  运行时间: {time.time() - stats['start_time']:.1f}秒")
```

本 API 参考手册涵盖了完整的 WHL-CAN 库接口。更多示例请参见仓库中的 `examples/` 目录。