import { useRef } from "react";
import { useFrame } from "@react-three/fiber";
import { useVehicleStore } from "@/stores";
import { LightingConfig } from "@/config/lighting";

export function useVehicleAnimation() {
  const vehicleStore = useVehicleStore();
  const lastTimeRef = useRef(performance.now() / 1000);
  const averageWheelRadius = 0.72 / 2; // Ferrari模型的轮胎半径

  useFrame(() => {
    const nowSec = performance.now() / 1000;
    const deltaSec = Math.min(0.05, Math.max(0, nowSec - lastTimeRef.current));
    lastTimeRef.current = nowSec;

    const state = useVehicleStore.getState();
    const sceneState = state.scene;

    // 计算距离移动（基于车辆速度）
    const speedMs = Math.abs(state.speed); // 速度已经是 m/s
    const distanceIncrement = speedMs * deltaSec;
    const newDistance = sceneState.distanceTraveled + distanceIncrement;

    // 计算车轮旋转角度 s = r * angle => angle = s / r
    const wheelAngle =
      averageWheelRadius > 0 ? -newDistance / averageWheelRadius : 0;

    // 更新车辆状态
    vehicleStore.updateDistanceTraveled(newDistance);
    vehicleStore.updateWheelRotation(wheelAngle);

    // 平滑灯光强度变化
    const signals = state.signals;

    // 前大灯强度（根据远近光模式）
    const headlightConfig = signals.high_beam
      ? LightingConfig.headlight.highBeam
      : LightingConfig.headlight.lowBeam;
    const targetHeadlightIntensity = sceneState.isHeadlightOn
      ? headlightConfig.onIntensity
      : headlightConfig.offIntensity;

    // 刹车灯强度
    const targetBrakelightIntensity = sceneState.isBrakeOn
      ? LightingConfig.brake.onIntensity
      : LightingConfig.brake.idleIntensity;

    // 前转向灯强度（只在转向或双闪时启用）
    const targetFrontTurnSignalIntensity =
      signals.turn_signal > 0 || signals.emergency_light
        ? LightingConfig.frontTurnSignal.onIntensity
        : LightingConfig.frontTurnSignal.offIntensity;

    // 车身转向灯强度（只在转向或双闪时启用）
    const targetBodyTurnSignalIntensity =
      signals.turn_signal > 0 || signals.emergency_light
        ? LightingConfig.bodyTurnSignal.onIntensity
        : LightingConfig.bodyTurnSignal.offIntensity;

    const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
    const smoothing = LightingConfig.smoothing.lerpRatePerSec * deltaSec;

    // 平滑过渡所有灯光强度
    const newHeadlightIntensity = lerp(
      sceneState.currentHeadlightIntensity,
      targetHeadlightIntensity,
      Math.min(1, smoothing),
    );

    const newBrakelightIntensity = lerp(
      sceneState.currentBrakelightIntensity,
      targetBrakelightIntensity,
      Math.min(1, smoothing),
    );

    const newFrontTurnSignalIntensity = lerp(
      sceneState.currentFrontTurnSignalIntensity,
      targetFrontTurnSignalIntensity,
      Math.min(1, smoothing),
    );

    const newBodyTurnSignalIntensity = lerp(
      sceneState.currentBodyTurnSignalIntensity,
      targetBodyTurnSignalIntensity,
      Math.min(1, smoothing),
    );

    // 更新所有灯光强度
    vehicleStore.updateHeadlightIntensity(newHeadlightIntensity);
    vehicleStore.updateBrakelightIntensity(newBrakelightIntensity);
    vehicleStore.updateFrontTurnSignalIntensity(newFrontTurnSignalIntensity);
    vehicleStore.updateBodyTurnSignalIntensity(newBodyTurnSignalIntensity);
  });

  return {
    averageWheelRadius,
  };
}
