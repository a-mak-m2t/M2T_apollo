import { useVehicleStore } from "../stores";

// Individual domain hooks for specific state slices
export const useVehicleControls = () =>
  useVehicleStore((state) => ({
    throttle: state.throttle,
    speed: state.speed,
    steering_target: state.steering_target,
    gear: state.gear_location,
    brake: state.brake,
    parking_brake: state.parking_brake,
  }));

export const useVehicleSignals = () =>
  useVehicleStore((state) => state.signals);

export const useSceneState = () => useVehicleStore((state) => state.scene);

export const useWebSocketState = () =>
  useVehicleStore((state) => state.websocket);

export const useVehiclePosition = () =>
  useVehicleStore((state) => state.position);

// Re-export the main composite hook
export { useVehicle } from "./useVehicle";
