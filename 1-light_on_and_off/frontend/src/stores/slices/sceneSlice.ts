import type { StateCreator } from "zustand";

export interface SceneState {
  scene: {
    isHeadlightOn: boolean;
    isBrakeOn: boolean;
    currentHeadlightIntensity: number;
    currentBrakelightIntensity: number;
    currentFrontTurnSignalIntensity: number;
    currentBodyTurnSignalIntensity: number;
    wheelRotation: number;
    distanceTraveled: number;
    steeringWheelRotation: number;
    frontWheelAngle: number;
  };
}

export interface SceneActions {
  setHeadlight: (enabled: boolean) => void;
  setBrakeLight: (enabled: boolean) => void;
  updateHeadlightIntensity: (intensity: number) => void;
  updateBrakelightIntensity: (intensity: number) => void;
  updateFrontTurnSignalIntensity: (intensity: number) => void;
  updateBodyTurnSignalIntensity: (intensity: number) => void;
  updateWheelRotation: (rotation: number) => void;
  updateDistanceTraveled: (distance: number) => void;
  updateSteeringWheelRotation: (rotation: number) => void;
  updateFrontWheelAngle: (angle: number) => void;
  resetSceneState: () => void;
}

const defaultSceneState: SceneState = {
  scene: {
    isHeadlightOn: false,
    isBrakeOn: false,
    currentHeadlightIntensity: 0,
    currentBrakelightIntensity: 0,
    currentFrontTurnSignalIntensity: 0,
    currentBodyTurnSignalIntensity: 0,
    wheelRotation: 0,
    distanceTraveled: 0,
    steeringWheelRotation: 0,
    frontWheelAngle: 0,
  },
};

export const createSceneSlice: StateCreator<
  SceneState & SceneActions,
  [],
  [],
  SceneState & SceneActions
> = (set) => ({
  ...defaultSceneState,

  setHeadlight: (enabled: boolean) =>
    set((state) => ({
      scene: { ...state.scene, isHeadlightOn: enabled },
    })),

  setBrakeLight: (enabled: boolean) =>
    set((state) => ({
      scene: { ...state.scene, isBrakeOn: enabled },
    })),

  updateHeadlightIntensity: (intensity: number) =>
    set((state) => ({
      scene: { ...state.scene, currentHeadlightIntensity: intensity },
    })),

  updateBrakelightIntensity: (intensity: number) =>
    set((state) => ({
      scene: { ...state.scene, currentBrakelightIntensity: intensity },
    })),

  updateFrontTurnSignalIntensity: (intensity: number) =>
    set((state) => ({
      scene: { ...state.scene, currentFrontTurnSignalIntensity: intensity },
    })),

  updateBodyTurnSignalIntensity: (intensity: number) =>
    set((state) => ({
      scene: { ...state.scene, currentBodyTurnSignalIntensity: intensity },
    })),

  updateWheelRotation: (rotation: number) =>
    set((state) => ({
      scene: { ...state.scene, wheelRotation: rotation },
    })),

  updateDistanceTraveled: (distance: number) =>
    set((state) => ({
      scene: { ...state.scene, distanceTraveled: distance },
    })),

  updateSteeringWheelRotation: (rotation: number) =>
    set((state) => ({
      scene: { ...state.scene, steeringWheelRotation: rotation },
    })),

  updateFrontWheelAngle: (angle: number) =>
    set((state) => ({
      scene: { ...state.scene, frontWheelAngle: angle },
    })),

  resetSceneState: () => set(defaultSceneState),
});
