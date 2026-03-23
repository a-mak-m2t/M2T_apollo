import type { StateCreator } from "zustand";
import { webSocketService } from "../../services/WebSocketService";
import type {
  ConnectionStatus,
  SubscriptionConfig,
} from "../../services/websocketTypes";

export interface WebSocketState {
  websocket: {
    connectionStatus: ConnectionStatus;
    subscriptionId: string | null;
    lastUpdate: number;
    isAutoSending: boolean;
    reconnectAttempts: number;
  };
}

export interface WebSocketActions {
  connectWebSocket: () => Promise<void>;
  disconnectWebSocket: () => Promise<void>;
  sendControlCommand: () => Promise<void>;
  setAutoSending: (enabled: boolean) => void;
  updateConnectionStatus: (status: ConnectionStatus) => void;
  resetWebSocketState: () => void;
}

const defaultWebSocketState: WebSocketState = {
  websocket: {
    connectionStatus: "disconnected",
    subscriptionId: null,
    lastUpdate: 0,
    isAutoSending: false,
    reconnectAttempts: 0,
  },
};

export const createWebSocketSlice: StateCreator<
  WebSocketState & WebSocketActions,
  [],
  [],
  WebSocketState & WebSocketActions
> = (set, get) => ({
  ...defaultWebSocketState,

  connectWebSocket: async () => {
    try {
      set((state) => ({
        websocket: {
          ...state.websocket,
          connectionStatus: "connecting",
          reconnectAttempts: 0,
        },
      }));

      webSocketService.configure({
        url: "ws://localhost:8080/ws",
        reconnect: true,
        reconnect_interval: 3000,
        max_reconnect_attempts: 5,
        heartbeat_interval: 30000,
      });

      webSocketService.onStatusChange((status: ConnectionStatus) => {
        get().updateConnectionStatus(status);
      });

      webSocketService.onMessage("chassis", (data) => {
        if (data.chassis) {
          // Access controlSlice method through the combined store
          (get() as any).updateFromChassisData?.(data.chassis);
        }
      });

      webSocketService.onMessage("localization", (data) => {
        if (data.localization) {
          // Access positionSlice method through the combined store
          (get() as any).updateFromLocalizationData?.(data.localization);
          set((state) => ({
            websocket: { ...state.websocket, lastUpdate: Date.now() },
          }));
        }
      });

      webSocketService.onMessage("control", (data) => {
        if (data.control) {
          // Access controlSlice method through the combined store
          (get() as any).updateFromControlData?.(data.control);
          set((state) => ({
            websocket: { ...state.websocket, lastUpdate: Date.now() },
          }));
        }
      });

      webSocketService.onError((error) => {
        console.error("[WebSocketSlice] WebSocket error:", error);
      });

      await webSocketService.connect();

      const subscriptionConfig: SubscriptionConfig = {
        channels: ["chassis", "localization", "control"],
        frequency: 30,
        buffer_size: 1000,
        priority: "high",
      };

      const subscriptionId =
        await webSocketService.subscribe(subscriptionConfig);

      set((state) => ({
        websocket: { ...state.websocket, subscriptionId },
      }));

      console.log("[WebSocketSlice] WebSocket connected and subscribed");
    } catch (error) {
      console.error("[WebSocketSlice] Failed to connect WebSocket:", error);
      set((state) => ({
        websocket: { ...state.websocket, connectionStatus: "error" },
      }));
      throw error;
    }
  },

  disconnectWebSocket: async () => {
    try {
      await webSocketService.disconnect();
      set((state) => ({
        websocket: {
          ...state.websocket,
          connectionStatus: "disconnected",
          subscriptionId: null,
        },
      }));
      console.log("[WebSocketSlice] WebSocket disconnected");
    } catch (error) {
      console.error("[WebSocketSlice] Failed to disconnect WebSocket:", error);
    }
  },

  sendControlCommand: async () => {
    const state = get();
    if (state.websocket.connectionStatus !== "connected") {
      console.warn(
        "[WebSocketSlice] WebSocket not connected, cannot send control command",
      );
      return;
    }

    try {
      // Get control data from controlSlice through the combined store
      const controlCommand = (get() as any).getControlCommand?.() || {
        throttle: 0,
        speed: 0,
        steering_target: 0,
        gear_location: 1,
        brake: 0,
        parking_brake: true,
        driving_mode: 0,
        action: 0,
        turn_signal: 0,
        high_beam: false,
        low_beam: false,
        horn: false,
        emergency_light: false,
      };

      await webSocketService.sendControlCommand(controlCommand);
      console.log("[WebSocketSlice] Control command sent:", controlCommand);
    } catch (error) {
      console.error("[WebSocketSlice] Failed to send control command:", error);
    }
  },

  setAutoSending: (enabled: boolean) => {
    set((state) => ({
      websocket: { ...state.websocket, isAutoSending: enabled },
    }));

    if (enabled) {
      console.log("[WebSocketSlice] Auto-sending enabled");
      setTimeout(() => {
        get().sendControlCommand();
      }, 100);
    } else {
      console.log("[WebSocketSlice] Auto-sending disabled");
    }
  },

  updateConnectionStatus: (status: ConnectionStatus) => {
    set((state) => {
      const reconnectAttempts =
        status === "reconnecting"
          ? state.websocket.reconnectAttempts + 1
          : status === "connected"
            ? 0
            : state.websocket.reconnectAttempts;

      return {
        websocket: {
          ...state.websocket,
          connectionStatus: status,
          reconnectAttempts,
        },
      };
    });
    console.log(`[WebSocketSlice] Connection status updated: ${status}`);
  },

  resetWebSocketState: () => set(defaultWebSocketState),
});
