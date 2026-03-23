import { useRef, useEffect } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";
import { useVehicleStore } from "@/stores";
import { PHYSICS_CONSTANTS } from "@/components/utils/componentUtils";

interface CarSteeringWheelProps {
  carModel: THREE.Object3D;
}

export function CarSteeringWheel({ carModel }: CarSteeringWheelProps) {
  const steeringWheelRef = useRef<THREE.Object3D | null>(null);
  const steeringTarget = useVehicleStore((s) => s.steering_target);
  const updateSteeringWheelRotation = useVehicleStore(
    (s) => s.updateSteeringWheelRotation,
  );

  // 查找并绑定方向盘对象
  useEffect(() => {
    if (!carModel) return;

    const steeringWheelObject = carModel.getObjectByName("steering_wheel");
    if (steeringWheelObject) {
      steeringWheelRef.current = steeringWheelObject;
    }
  }, [carModel]);

  // 每帧更新方向盘旋转
  useFrame(() => {
    // steering_target范围: -100到100，映射到左右最大打两圈（-2π到2π）
    const steeringWheelRotation =
      (-steeringTarget / 100) * PHYSICS_CONSTANTS.MAX_STEERING_WHEEL_ROTATION;
    updateSteeringWheelRotation(steeringWheelRotation);

    // 应用方向盘旋转到3D模型
    if (steeringWheelRef.current) {
      steeringWheelRef.current.rotation.y = steeringWheelRotation;
    }
  });

  return null;
}
