import type { StateCreator } from "zustand";
import type { LocalizationMessage } from "../../services/websocketTypes";

export interface PositionState {
  position: {
    x: number;
    y: number;
    z: number;
    heading: number;
  };
}

export interface PositionActions {
  updatePosition: (x: number, y: number, z: number, heading: number) => void;
  updateFromLocalizationData: (data: LocalizationMessage) => void;
  resetPosition: () => void;
}

const defaultPositionState: PositionState = {
  position: {
    x: 0,
    y: 0,
    z: 0,
    heading: 0,
  },
};

export const createPositionSlice: StateCreator<
  PositionState & PositionActions,
  [],
  [],
  PositionState & PositionActions
> = (set) => ({
  ...defaultPositionState,

  updatePosition: (x: number, y: number, z: number, heading: number) =>
    set({ position: { x, y, z, heading } }),

  updateFromLocalizationData: (data: LocalizationMessage) => {
    set({
      position: {
        x: data.position_x,
        y: data.position_y,
        z: data.position_z,
        heading: data.heading,
      },
    });
  },

  resetPosition: () => set(defaultPositionState),
});
