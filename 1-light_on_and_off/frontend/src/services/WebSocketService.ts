/**
 * Apollo WebSocket Service
 * Provides type-safe, reliable WebSocket communication with auto-reconnection
 */

import type {
  ConnectionStatus,
  ConnectionConfig,
  SubscriptionConfig,
  WebSocketServiceInterface,
  ClientRequest,
  ClientAction,
  ServerResponse,
  ResponseMessage,
  DataMessage,
  ErrorMessage,
  EventMessage,
  DataChannel,
  VehicleData,
  ControlMessage,
  SystemStatus,
  ServerEvent,
} from "./websocketTypes";
import { Protocol } from "./websocketTypes";

type MessageHandler = (data: VehicleData) => void;
type EventHandler = (data: unknown) => void;
type StatusHandler = (status: ConnectionStatus) => void;
type ErrorHandler = (error: ErrorMessage) => void;

export class WebSocketService implements WebSocketServiceInterface {
  private ws: WebSocket | null = null;
  private config: ConnectionConfig;
  private status: ConnectionStatus = "disconnected";
  private subscriptions = new Map<string, SubscriptionConfig>();
  private messageHandlers = new Map<DataChannel, MessageHandler[]>();
  private eventHandlers = new Map<ServerEvent, EventHandler[]>();
  private statusHandlers: StatusHandler[] = [];
  private errorHandlers: ErrorHandler[] = [];
  private pendingRequests = new Map<
    string,
    {
      resolve: (value: unknown) => void;
      reject: (error: Error) => void;
      timeout: ReturnType<typeof setTimeout>;
    }
  >();

  private reconnectAttempts = 0;
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null;
  private heartbeatTimer: ReturnType<typeof setTimeout> | null = null;

  // 自动订阅配置
  private autoSubscriptionConfig: SubscriptionConfig | null = null;
  private onConnectionEstablishedCallback: (() => void) | null = null;

  constructor(config?: Partial<ConnectionConfig>) {
    this.config = {
      url: "ws://localhost:8080/ws",
      reconnect: true,
      reconnect_interval: Protocol.DEFAULT_RECONNECT_INTERVAL,
      max_reconnect_attempts: Protocol.MAX_RECONNECT_ATTEMPTS,
      heartbeat_interval: Protocol.DEFAULT_HEARTBEAT_INTERVAL,
      request_timeout: Protocol.DEFAULT_REQUEST_TIMEOUT,
      ...config,
    };
  }

  // === Connection Management ===

  async connect(config?: ConnectionConfig): Promise<void> {
    if (config) {
      this.config = { ...this.config, ...config };
    }

    if (this.status === "connected" || this.status === "connecting") {
      return;
    }

    this.setStatus("connecting");

    try {
      await this.createConnection();

      // Send connect message to establish protocol handshake
      // Note: We need to be in 'connecting' state to allow sendRequest to work
      await this.sendRequest("connect", {});

      // Only set to connected after successful handshake
      this.setStatus("connected");
      this.reconnectAttempts = 0;
      this.startHeartbeat();
      console.log("[WebSocketService] Connection established successfully");

      // 自动开始订阅（如果配置了自动订阅）
      await this.handleAutoSubscription();
    } catch (error) {
      this.setStatus("error");
      console.error("[WebSocketService] Connection failed:", error);

      if (
        this.config.reconnect &&
        this.reconnectAttempts < (this.config.max_reconnect_attempts || 5)
      ) {
        this.scheduleReconnect();
      }

      throw error;
    }
  }

  private async createConnection(): Promise<void> {
    return new Promise((resolve, reject) => {
      try {
        this.ws = new WebSocket(this.config.url);

        this.ws.onopen = () => {
          console.log("[WebSocketService] WebSocket connection opened");
          resolve();
        };

        this.ws.onmessage = (event) => {
          this.handleMessage(event.data);
        };

        this.ws.onclose = (event) => {
          console.log(
            "[WebSocketService] WebSocket connection closed:",
            event.code,
            event.reason,
          );
          this.handleDisconnection();
        };

        this.ws.onerror = (error) => {
          console.error("[WebSocketService] WebSocket error:", error);
          reject(new Error("WebSocket connection failed"));
        };
      } catch (error) {
        reject(error);
      }
    });
  }

  async disconnect(): Promise<void> {
    this.config.reconnect = false; // Stop auto-reconnection
    this.stopHeartbeat();
    this.clearReconnectTimer();
    this.clearPendingRequests();

    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.close(1000, "Normal closure");
    }

    this.setStatus("disconnected");
    console.log("[WebSocketService] Disconnected");
  }

  isConnected(): boolean {
    return (
      this.status === "connected" && this.ws?.readyState === WebSocket.OPEN
    );
  }

  getConnectionStatus(): ConnectionStatus {
    return this.status;
  }

  // === Message Handling ===

  private handleMessage(data: string): void {
    try {
      const message: ServerResponse = JSON.parse(data);

      switch (message.type) {
        case "response":
          this.handleResponse(message as ResponseMessage);
          break;
        case "data":
          this.handleDataMessage(message as DataMessage);
          break;
        case "error":
          this.handleErrorMessage(message as ErrorMessage);
          break;
        case "event":
          this.handleEventMessage(message as EventMessage);
          break;
        default:
          console.warn("[WebSocketService] Unknown message type:", message);
      }
    } catch (error) {
      console.error("[WebSocketService] Failed to parse message:", error);
    }
  }

  private handleResponse(message: ResponseMessage): void {
    // Handle both requestId (camelCase) and request_id (snake_case) for compatibility
    const messageWithId = message as ResponseMessage & {
      request_id?: string;
      requestId?: string;
    };
    const requestId = messageWithId.requestId || messageWithId.request_id;
    if (requestId) {
      const pending = this.pendingRequests.get(requestId);
      if (pending) {
        clearTimeout(pending.timeout);
        this.pendingRequests.delete(requestId);

        if (message.success) {
          pending.resolve(message.data);
        } else {
          pending.reject(new Error(message.error || "Request failed"));
        }
      }
    }
  }

  private handleDataMessage(message: DataMessage): void {
    const handlers = this.messageHandlers.get(message.channel);
    if (handlers) {
      handlers.forEach((handler) => {
        try {
          handler(message.data);
        } catch (error) {
          console.error("[WebSocketService] Error in message handler:", error);
        }
      });
    }
  }

  private handleErrorMessage(message: ErrorMessage): void {
    console.error("[WebSocketService] Server error:", message);
    this.errorHandlers.forEach((handler) => {
      try {
        handler(message);
      } catch (error) {
        console.error("[WebSocketService] Error in error handler:", error);
      }
    });
  }

  private handleEventMessage(message: EventMessage): void {
    const handlers = this.eventHandlers.get(message.event);
    if (handlers) {
      handlers.forEach((handler) => {
        try {
          handler(message.data);
        } catch (error) {
          console.error("[WebSocketService] Error in event handler:", error);
        }
      });
    }

    // Handle special events
    switch (message.event) {
      case "heartbeat":
        // Heartbeat handling
        break;
      case "connection_established":
        console.log("[WebSocketService] Connection established event received");
        break;
    }
  }

  // === Subscription Management ===

  async subscribe(config: SubscriptionConfig): Promise<string> {
    if (!this.isConnected()) {
      throw new Error("Not connected to WebSocket server");
    }

    const subscriptionId = this.generateId();
    this.subscriptions.set(subscriptionId, config);

    try {
      // Send subscription request with the subscription_id included in the config
      const subscriptionRequest = {
        subscription_id: subscriptionId,
        channels: config.channels,
        frequency: config.frequency,
        buffer_size: config.buffer_size,
        priority: config.priority,
        filters: config.filters,
      };

      await this.sendRequest("subscribe", subscriptionRequest);

      console.log(
        "[WebSocketService] Subscribed to channels:",
        config.channels,
      );
      return subscriptionId;
    } catch (error) {
      this.subscriptions.delete(subscriptionId);
      throw error;
    }
  }

  async unsubscribe(subscriptionId: string): Promise<void> {
    if (!this.subscriptions.has(subscriptionId)) {
      console.warn(
        "[WebSocketService] Subscription not found:",
        subscriptionId,
      );
      return;
    }

    try {
      await this.sendRequest("unsubscribe", {
        subscription_id: subscriptionId,
      });
      this.subscriptions.delete(subscriptionId);
      console.log("[WebSocketService] Unsubscribed:", subscriptionId);
    } catch (error) {
      console.error("[WebSocketService] Failed to unsubscribe:", error);
      throw error;
    }
  }

  async unsubscribeAll(): Promise<void> {
    const promises = Array.from(this.subscriptions.keys()).map((id) =>
      this.unsubscribe(id).catch((error) =>
        console.error("[WebSocketService] Failed to unsubscribe:", id, error),
      ),
    );

    await Promise.allSettled(promises);
    this.subscriptions.clear();
  }

  // === Message Sending ===

  async sendControlCommand(command: ControlMessage): Promise<void> {
    await this.sendRequest("send_control", command);
  }

  async sendRequest(action: ClientAction, data?: unknown): Promise<unknown> {
    // Allow 'connect' action during 'connecting' state for handshake
    if (
      !this.isConnected() &&
      !(action === "connect" && this.status === "connecting")
    ) {
      throw new Error("Not connected to WebSocket server");
    }

    // Ensure WebSocket is available and open
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) {
      throw new Error("WebSocket is not open");
    }

    const request: ClientRequest = {
      id: this.generateId(),
      timestamp: Date.now(),
      version: Protocol.VERSION,
      type: "request",
      action,
      data,
    };

    return new Promise((resolve, reject) => {
      const timeout = setTimeout(() => {
        this.pendingRequests.delete(request.id);
        reject(new Error(`Request timeout: ${action}`));
      }, this.config.request_timeout);

      this.pendingRequests.set(request.id, { resolve, reject, timeout });

      try {
        this.ws!.send(JSON.stringify(request));
      } catch (error) {
        this.pendingRequests.delete(request.id);
        clearTimeout(timeout);
        reject(error);
      }
    });
  }

  // === Event Listeners ===

  onMessage(channel: DataChannel, handler: MessageHandler): void {
    if (!this.messageHandlers.has(channel)) {
      this.messageHandlers.set(channel, []);
    }
    this.messageHandlers.get(channel)!.push(handler);
  }

  onEvent(event: ServerEvent, handler: EventHandler): void {
    if (!this.eventHandlers.has(event)) {
      this.eventHandlers.set(event, []);
    }
    this.eventHandlers.get(event)!.push(handler);
  }

  onStatusChange(handler: StatusHandler): void {
    this.statusHandlers.push(handler);
  }

  onError(handler: ErrorHandler): void {
    this.errorHandlers.push(handler);
  }

  // === Status Queries ===

  async getStatus(): Promise<SystemStatus> {
    const result = await this.sendRequest("get_status");
    return result as SystemStatus;
  }

  getSubscriptions(): string[] {
    return Array.from(this.subscriptions.keys());
  }

  // === Configuration Management ===

  configure(config: Partial<ConnectionConfig>): void {
    this.config = { ...this.config, ...config };
  }

  /**
   * 设置自动订阅配置，连接建立后会自动订阅指定的频道
   */
  setAutoSubscription(config: SubscriptionConfig): void {
    this.autoSubscriptionConfig = config;
  }

  /**
   * 设置连接建立成功后的回调函数
   */
  onConnectionEstablished(callback: () => void): void {
    this.onConnectionEstablishedCallback = callback;
  }

  // === Internal Helper Methods ===

  private setStatus(status: ConnectionStatus): void {
    if (this.status !== status) {
      this.status = status;
      this.statusHandlers.forEach((handler) => {
        try {
          handler(status);
        } catch (error) {
          console.error("[WebSocketService] Error in status handler:", error);
        }
      });
    }
  }

  private handleDisconnection(): void {
    this.stopHeartbeat();

    if (this.status === "connected") {
      this.setStatus("disconnected");

      if (
        this.config.reconnect &&
        this.reconnectAttempts < (this.config.max_reconnect_attempts || 5)
      ) {
        this.scheduleReconnect();
      }
    }
  }

  private scheduleReconnect(): void {
    if (this.reconnectTimer) {
      return;
    }

    this.reconnectAttempts++;
    this.setStatus("reconnecting");

    console.log(
      `[WebSocketService] Scheduling reconnect attempt ${this.reconnectAttempts}/${this.config.max_reconnect_attempts} in ${this.config.reconnect_interval}ms`,
    );

    this.reconnectTimer = setTimeout(async () => {
      this.reconnectTimer = null;

      try {
        await this.connect();
        // Note: Auto-subscription is already handled in connect() method
        // Restore any additional subscriptions that were created manually
        await this.restoreSubscriptions();
      } catch (error) {
        console.error("[WebSocketService] Reconnect failed:", error);
      }
    }, this.config.reconnect_interval);
  }

  private async restoreSubscriptions(): Promise<void> {
    const subscriptions = Array.from(this.subscriptions.entries());
    this.subscriptions.clear();

    for (const [, config] of subscriptions) {
      try {
        await this.subscribe(config);
        console.log(
          "[WebSocketService] Restored subscription:",
          config.channels,
        );
      } catch (error) {
        console.error(
          "[WebSocketService] Failed to restore subscription:",
          error,
        );
      }
    }
  }

  private startHeartbeat(): void {
    if (!this.config.heartbeat_interval || this.heartbeatTimer) {
      return;
    }

    this.heartbeatTimer = setInterval(() => {
      if (this.isConnected()) {
        this.sendRequest("ping").catch((error) => {
          console.error("[WebSocketService] Heartbeat failed:", error);
        });
      }
    }, this.config.heartbeat_interval);
  }

  private stopHeartbeat(): void {
    if (this.heartbeatTimer) {
      clearInterval(this.heartbeatTimer);
      this.heartbeatTimer = null;
    }
  }

  private clearReconnectTimer(): void {
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer);
      this.reconnectTimer = null;
    }
  }

  private clearPendingRequests(): void {
    for (const [, pending] of this.pendingRequests) {
      clearTimeout(pending.timeout);
      pending.reject(new Error("Connection closed"));
    }
    this.pendingRequests.clear();
  }

  private generateId(): string {
    return `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
  }

  /**
   * 处理自动订阅逻辑
   */
  private async handleAutoSubscription(): Promise<void> {
    try {
      // 执行自动订阅
      if (this.autoSubscriptionConfig) {
        const subscriptionId = await this.subscribe(
          this.autoSubscriptionConfig,
        );
        console.log(
          "[WebSocketService] Auto-subscribed to channels:",
          this.autoSubscriptionConfig.channels,
          "with ID:",
          subscriptionId,
        );
      }

      // 调用连接建立回调
      if (this.onConnectionEstablishedCallback) {
        this.onConnectionEstablishedCallback();
      }
    } catch (error) {
      console.error("[WebSocketService] Auto-subscription failed:", error);
    }
  }
}

// Export singleton instance
export const webSocketService = new WebSocketService();
