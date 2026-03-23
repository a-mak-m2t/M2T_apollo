import type { StateCreator } from "zustand";
import type { ControlMessage } from "../../services/websocketTypes";

export interface ControlState {
  throttle: number;
  speed: number; // Speed in m/s
  steering_target: number;
  gear_location: number;
  brake: number;
  parking_brake: boolean;
  driving_mode: number;
  action: number;
  signals: {
    turn_signal: number;
    high_beam: boolean;
    low_beam: boolean;
    horn: boolean;
    emergency_light: boolean;
  };
}

export interface ControlActions {
  setThrottle: (value: number) => void;
  setSpeed: (value: number) => void;
  setSteering: (value: number) => void;
  setGear: (gear: number) => void;
  setBrake: (value: number) => void;
  setParkingBrake: (enabled: boolean) => void;
  setDrivingMode: (mode: number) => void;
  setAction: (action: number) => void;
  setTurnSignal: (signal: number) => void;
  setHighBeam: (enabled: boolean) => void;
  setLowBeam: (enabled: boolean) => void;
  setHorn: (enabled: boolean) => void;
  setEmergencyLight: (enabled: boolean) => void;
  emergencyStop: () => void;
  resetControlState: () => void;
  updateFromChassisData: (data: any) => void;
  updateFromControlData: (data: ControlMessage) => void;
  getControlCommand: () => ControlMessage;
}

const defaultControlState: ControlState = {
  throttle: 0,
  speed: 0,
  steering_target: 0,
  gear_location: 1,
  brake: 0,
  parking_brake: true,
  driving_mode: 0,
  action: 0,
  signals: {
    turn_signal: 0,
    high_beam: false,
    low_beam: false,
    horn: false,
    emergency_light: false,
  },
};

export const createControlSlice: StateCreator<
  ControlState & ControlActions,
  [],
  [],
  ControlState & ControlActions
> = (set, get) => ({
  ...defaultControlState,

  setThrottle: (value: number) => {
    set({ throttle: Math.max(0, Math.min(100, value)) });
    (get() as any)._sendControlIfAuto?.();
  },

  setSpeed: (value: number) => {
    set({ speed: Math.max(0, value) });
    (get() as any)._sendControlIfAuto?.();
  },

  setSteering: (value: number) => {
    set({ steering_target: Math.max(-100, Math.min(100, value)) });
    (get() as any)._sendControlIfAuto?.();
  },

  setGear: (gear: number) => {
    set({ gear_location: gear });
    (get() as any)._sendControlIfAuto?.();
  },

  setBrake: (value: number) => {
    const brakeValue = Math.max(0, Math.min(100, value));
    set({ brake: brakeValue });
    // Update scene brake light state through cross-slice communication
    const store = get() as any;
    store.setBrakeLight?.(brakeValue > 0);
    store._sendControlIfAuto?.();
  },

  setParkingBrake: (enabled: boolean) => {
    set({ parking_brake: enabled });
    (get() as any)._sendControlIfAuto?.();
  },

  setDrivingMode: (mode: number) => set({ driving_mode: mode }),

  setAction: (action: number) => set({ action }),

  setTurnSignal: (signal: number) => {
    set((state) => ({
      signals: { ...state.signals, turn_signal: signal },
    }));
    (get() as any)._sendControlIfAuto?.();
  },

  setHighBeam: (enabled: boolean) => {
    set((state) => ({
      signals: { ...state.signals, high_beam: enabled },
    }));
    (get() as any)._sendControlIfAuto?.();
  },

  setLowBeam: (enabled: boolean) => {
    set((state) => ({
      signals: { ...state.signals, low_beam: enabled },
    }));
    // Update scene headlight state through cross-slice communication
    const store = get() as any;
    store.setHeadlight?.(enabled);
    store._sendControlIfAuto?.();
  },

  setHorn: (enabled: boolean) => {
    set((state) => ({
      signals: { ...state.signals, horn: enabled },
    }));
    (get() as any)._sendControlIfAuto?.();
  },

  setEmergencyLight: (enabled: boolean) => {
    set((state) => ({
      signals: { ...state.signals, emergency_light: enabled },
    }));
    (get() as any)._sendControlIfAuto?.();
  },

  emergencyStop: () => {
    set({ throttle: 0, speed: 0, brake: 100 });
    // Update scene brake light state through cross-slice communication
    const store = get() as any;
    store.setBrakeLight?.(true);
    store._sendControlIfAuto?.();
  },

  resetControlState: () => set(defaultControlState),

  updateFromChassisData: (data: any) => {
    set({
      speed: data.speed_mps,
      steering_target: data.steering_percentage,
      gear_location: data.gear_location,
      throttle: data.throttle_percentage,
      brake: data.brake_percentage,
    });
  },

  updateFromControlData: (data: ControlMessage) => {
    set((state) => ({
      speed: data.speed,
      steering_target: data.steering_target * 100,
      throttle: data.throttle * 100,
      brake: data.brake * 100,
      gear_location: data.gear_location,
      parking_brake: data.parking_brake,
      signals: {
        ...state.signals,
        turn_signal: data.turn_signal,
        high_beam: data.high_beam,
        low_beam: data.low_beam,
        horn: data.horn,
        emergency_light: data.emergency_light,
      },
    }));
    // Update scene states through cross-slice communication
    const store = get() as any;
    store.setBrakeLight?.(data.brake > 0);
    store.setHeadlight?.(data.low_beam);
  },

  getControlCommand: () => {
    const state = get();
    return {
      throttle: state.throttle / 100,
      speed: state.speed,
      steering_target: state.steering_target / 100,
      gear_location: state.gear_location,
      brake: state.brake / 100,
      parking_brake: state.parking_brake,
      driving_mode: state.driving_mode,
      action: state.action,
      turn_signal: state.signals.turn_signal,
      high_beam: state.signals.high_beam,
      low_beam: state.signals.low_beam,
      horn: state.signals.horn,
      emergency_light: state.signals.emergency_light,
    };
  },
});
