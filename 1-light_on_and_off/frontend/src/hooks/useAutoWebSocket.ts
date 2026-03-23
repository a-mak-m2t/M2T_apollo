import { useEffect, useRef } from "react";
import { webSocketService } from "@/services/WebSocketService";
import type {
  SubscriptionConfig,
  ConnectionStatus,
  DataChannel,
  VehicleData,
} from "@/services/websocketTypes";

interface UseAutoWebSocketOptions {
  /**
   * 是否自动连接，默认为 true
   */
  autoConnect?: boolean;

  /**
   * WebSocket服务器URL，默认使用服务中的配置
   */
  url?: string;

  /**
   * 自动订阅配置
   */
  autoSubscription?: SubscriptionConfig;

  /**
   * 连接状态变化回调
   */
  onStatusChange?: (status: ConnectionStatus) => void;

  /**
   * 连接建立成功回调
   */
  onConnectionEstablished?: () => void;

  /**
   * 错误处理回调
   */
  onError?: (error: unknown) => void;

  /**
   * 消息处理器配置
   */
  messageHandlers?: {
    [K in DataChannel]?: (data: VehicleData) => void;
  };
}

/**
 * 自动WebSocket连接钩子
 * 在组件挂载时自动连接WebSocket，并可选择性地自动订阅频道
 */
export function useAutoWebSocket(options: UseAutoWebSocketOptions = {}) {
  const {
    autoConnect = true,
    url = "ws://localhost:8080/ws",
    autoSubscription,
    onStatusChange,
    onConnectionEstablished,
    onError,
    messageHandlers,
  } = options;

  // 使用ref来避免重复连接
  const isInitialized = useRef(false);
  const isConnecting = useRef(false);

  useEffect(() => {
    if (!autoConnect || isInitialized.current) {
      return;
    }

    isInitialized.current = true;

    const initializeWebSocket = async () => {
      if (isConnecting.current) {
        return;
      }

      isConnecting.current = true;

      try {
        console.log("[useAutoWebSocket] 开始初始化WebSocket连接...");

        // 配置WebSocket服务
        webSocketService.configure({
          url,
          reconnect: true,
          reconnect_interval: 3000,
          max_reconnect_attempts: 5,
          heartbeat_interval: 30000,
        });

        // 设置自动订阅配置
        if (autoSubscription) {
          webSocketService.setAutoSubscription(autoSubscription);
        }

        // 设置事件监听器
        if (onStatusChange) {
          webSocketService.onStatusChange(onStatusChange);
        }

        if (onConnectionEstablished) {
          webSocketService.onConnectionEstablished(onConnectionEstablished);
        }

        if (onError) {
          webSocketService.onError(onError);
        }

        // 设置消息处理器
        if (messageHandlers) {
          Object.entries(messageHandlers).forEach(([channel, handler]) => {
            if (handler) {
              webSocketService.onMessage(channel as DataChannel, handler);
            }
          });
        }

        // 检查是否已经连接
        if (webSocketService.isConnected()) {
          console.log("[useAutoWebSocket] WebSocket已经连接");
          return;
        }

        // 开始连接
        await webSocketService.connect();
        console.log("[useAutoWebSocket] WebSocket连接成功");
      } catch (error) {
        console.error("[useAutoWebSocket] WebSocket连接失败:", error);
        if (onError) {
          onError(error);
        }
      } finally {
        isConnecting.current = false;
      }
    };

    initializeWebSocket();

    // 清理函数
    return () => {
      // 注意：这里不主动断开连接，因为WebSocket服务是全局单例
      // 如果需要在组件卸载时断开连接，可以添加选项来控制
      console.log("[useAutoWebSocket] 组件卸载，保持WebSocket连接");
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [autoConnect, url]);

  return {
    webSocketService,
    isConnected: () => webSocketService.isConnected(),
    getConnectionStatus: () => webSocketService.getConnectionStatus(),
  };
}
