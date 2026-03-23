import { useRef } from "react";
import { useFrame } from "@react-three/fiber";
import { useGLTF, useTexture } from "@react-three/drei";
import * as THREE from "three";
import { useVehicleAnimation } from "@/hooks/useVehicleAnimation";
import { VehicleLights } from "@/components/lights/VehicleLights";
import { CarMaterials } from "./CarMaterials";
import { CarWheels } from "./CarWheels";
import { CarSteeringWheel } from "./CarSteeringWheel";
import { useVehicleStore } from "@/stores";
import { PHYSICS_CONSTANTS } from "@/components/utils/componentUtils";

const MODEL_PATH = "/models/gltf/ferrari.glb";
const SHADOW_TEXTURE_PATH = "/models/gltf/ferrari_ao.png";

export function Car() {
  const { scene } = useGLTF(MODEL_PATH);
  const shadowTexture = useTexture(SHADOW_TEXTURE_PATH);
  const carRef = useRef<THREE.Group>(null);

  // 状态和更新函数
  const speedMs = useVehicleStore((s) => s.speed);
  const steeringTarget = useVehicleStore((s) => s.steering_target);
  const updateWheelRotation = useVehicleStore((s) => s.updateWheelRotation);
  const updateDistanceTraveled = useVehicleStore(
    (s) => s.updateDistanceTraveled,
  );
  const updateFrontWheelAngle = useVehicleStore((s) => s.updateFrontWheelAngle);

  // 本地累计量（避免每帧读取全局状态）
  const accumulatedDistanceRef = useRef(0);
  const wheelRotationRef = useRef(0);

  useVehicleAnimation();

  // 车辆物理模拟
  useFrame((_, delta) => {
    const velocityMs = speedMs; // 速度已经是 m/s

    // 更新里程
    accumulatedDistanceRef.current += velocityMs * delta;
    updateDistanceTraveled(accumulatedDistanceRef.current);

    // 更新轮胎旋转
    const angularVelocity = velocityMs / PHYSICS_CONSTANTS.WHEEL_RADIUS_M;
    wheelRotationRef.current -= angularVelocity * delta;
    updateWheelRotation(wheelRotationRef.current);

    // 更新前轮转角
    // steering_target范围: -100到100，映射到前轮最大转角（±30度）
    const frontWheelAngle =
      (steeringTarget / 10000) * PHYSICS_CONSTANTS.MAX_FRONT_WHEEL_ANGLE;
    // console.log("frontWheelAngle", frontWheelAngle);
    updateFrontWheelAngle(frontWheelAngle);

    // 车辆保持原地，由地面滚动呈现相对运动
  });

  if (!scene) return null;

  const carModel = scene.clone();
  if (!carModel) return null;

  const ShadowPlane = () => (
    <mesh
      position={[0, 0.01, 0]}
      rotation={[-Math.PI / 2, 0, 0]}
      renderOrder={2}
    >
      <planeGeometry args={[0.655 * 4, 1.3 * 4]} />
      <meshBasicMaterial
        map={shadowTexture}
        blending={THREE.MultiplyBlending}
        toneMapped={false}
        transparent
        premultipliedAlpha
      />
    </mesh>
  );

  return (
    <group ref={carRef}>
      <primitive object={carModel}>
        <ShadowPlane />
      </primitive>

      <CarMaterials carModel={carModel} />
      <CarWheels carModel={carModel} />
      <CarSteeringWheel carModel={carModel} />
      <VehicleLights carModel={carModel} />
    </group>
  );
}

// 预加载资源
useGLTF.preload(MODEL_PATH);
