import "./App.css";
import ModernCarScene from "@/components/ModernCarScene";
import { useAutoWebSocket } from "@/hooks/useAutoWebSocket";
import { useVehicleStore } from "@/stores";
import type {
  SubscriptionConfig,
  ConnectionStatus,
} from "@/services/websocketTypes";

function App() {
  // 获取store中的数据更新方法
  const updateFromChassisData = useVehicleStore(
    (state) => state.updateFromChassisData,
  );
  const updateFromLocalizationData = useVehicleStore(
    (state) => state.updateFromLocalizationData,
  );
  const updateFromControlData = useVehicleStore(
    (state) => state.updateFromControlData,
  );
  const updateConnectionStatus = useVehicleStore(
    (state) => state.updateConnectionStatus,
  );

  // 动态构建WebSocket URL，支持从任何接口访问
  const wsProtocol = window.location.protocol === "https:" ? "wss:" : "ws:";
  const wsHost = window.location.hostname;
  const wsUrl = `${wsProtocol}//${wsHost}:8080/ws`;

  // 自动WebSocket连接配置
  const autoSubscriptionConfig: SubscriptionConfig = {
    channels: ["chassis", "localization", "control"],
    frequency: 30, // 30Hz
    buffer_size: 1000,
    priority: "high",
  };

  // 使用自动WebSocket连接钩子
  useAutoWebSocket({
    autoConnect: true,
    url: wsUrl,
    autoSubscription: autoSubscriptionConfig,
    onStatusChange: (status: ConnectionStatus) => {
      updateConnectionStatus(status);
    },
    onConnectionEstablished: () => {
      console.log("[App] WebSocket连接建立成功，已自动订阅数据频道");
    },
    onError: (error) => {
      console.error("[App] WebSocket错误:", error);
    },
    messageHandlers: {
      chassis: (data) => {
        if (data.chassis) {
          updateFromChassisData(data.chassis);
        }
      },
      localization: (data) => {
        if (data.localization) {
          updateFromLocalizationData(data.localization);
        }
      },
      control: (data) => {
        if (data.control) {
          updateFromControlData(data.control);
        }
      },
    },
  });

  return <ModernCarScene />;
}

export default App;
