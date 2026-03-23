import { create } from "zustand";
import { createControlSlice } from "./slices/controlSlice";
import type { ControlState, ControlActions } from "./slices/controlSlice";
import { createSceneSlice } from "./slices/sceneSlice";
import type { SceneState, SceneActions } from "./slices/sceneSlice";
import { createWebSocketSlice } from "./slices/websocketSlice";
import type { WebSocketState, WebSocketActions } from "./slices/websocketSlice";
import { createPositionSlice } from "./slices/positionSlice";
import type { PositionState, PositionActions } from "./slices/positionSlice";

export type VehicleStore = ControlState &
  ControlActions &
  SceneState &
  SceneActions &
  WebSocketState &
  WebSocketActions &
  PositionState &
  PositionActions & {
    // Composite operations that need access to multiple slices
    resetVehicle: () => void;
    _sendControlIfAuto: () => void;
  };

export const useVehicleStore = create<VehicleStore>()((set, get, ...a) => ({
  ...createControlSlice(set, get, ...a),
  ...createSceneSlice(set, get, ...a),
  ...createWebSocketSlice(set, get, ...a),
  ...createPositionSlice(set, get, ...a),

  // Composite operations that require access to multiple slices
  resetVehicle: () => {
    get().resetControlState();
    get().resetSceneState();
    get().resetWebSocketState();
    get().resetPosition();
  },

  _sendControlIfAuto: () => {
    const state = get();
    if (
      state.websocket.isAutoSending &&
      state.websocket.connectionStatus === "connected"
    ) {
      setTimeout(() => {
        state.sendControlCommand();
      }, 50);
    }
  },
}));

// Re-export slice types for convenience
export type { ControlState, ControlActions } from "./slices/controlSlice";
export type { SceneState, SceneActions } from "./slices/sceneSlice";
export type { WebSocketState, WebSocketActions } from "./slices/websocketSlice";
export type { PositionState, PositionActions } from "./slices/positionSlice";
