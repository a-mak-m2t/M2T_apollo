import { useRef, useEffect } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";
import { useVehicleStore } from "@/stores";

interface CarWheelsProps {
  carModel: THREE.Object3D;
}

const WHEEL_NAMES = ["wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr"] as const;

export function CarWheels({ carModel }: CarWheelsProps) {
  const wheelsRef = useRef<THREE.Object3D[]>([]);
  const frontWheelsRef = useRef<THREE.Object3D[]>([]);
  const backWheelsRef = useRef<THREE.Object3D[]>([]);
  const sceneState = useVehicleStore((state) => state.scene);

  useEffect(() => {
    if (!carModel) return;

    const wheels = WHEEL_NAMES.map((name) =>
      carModel.getObjectByName(name),
    ).filter(Boolean) as THREE.Object3D[];

    wheelsRef.current = wheels;

    // 分离前轮和后轮
    const frontWheelNames = ["wheel_fl", "wheel_fr"];
    const backWheelNames = ["wheel_rl", "wheel_rr"];

    const frontWheels = frontWheelNames
      .map((name) => carModel.getObjectByName(name))
      .filter(Boolean) as THREE.Object3D[];
    frontWheelsRef.current = frontWheels;

    const backWheels = backWheelNames
      .map((name) => carModel.getObjectByName(name))
      .filter(Boolean) as THREE.Object3D[];
    backWheelsRef.current = backWheels;
  }, [carModel]);

  useFrame(() => {
    const wheelAngle = sceneState.wheelRotation;
    const frontWheelAngle = sceneState.frontWheelAngle;
    // console.log("frontWheelAngle", frontWheelAngle);

    // 用于组合旋转的四元数
    const rollQuaternion = new THREE.Quaternion();
    const steerQuaternion = new THREE.Quaternion();
    const combinedQuaternion = new THREE.Quaternion();

    // 更新后轮（只有滚动旋转，无转向）
    backWheelsRef.current.forEach((wheel) => {
      if (wheel?.rotation) {
        wheel.rotation.x = wheelAngle;
        wheel.rotation.y = 0;
        wheel.rotation.z = 0;
      }
    });

    // 更新前轮（滚动旋转 + 转向旋转）
    frontWheelsRef.current.forEach((wheel) => {
      if (wheel?.quaternion) {
        // 创建滚动旋转（绕x轴）
        rollQuaternion.setFromAxisAngle(new THREE.Vector3(1, 0, 0), wheelAngle);

        // 创建转向旋转（绕y轴）
        steerQuaternion.setFromAxisAngle(
          new THREE.Vector3(0, 1, 0),
          frontWheelAngle,
        );

        // 组合旋转：先转向，再滚动
        combinedQuaternion.multiplyQuaternions(steerQuaternion, rollQuaternion);

        // 应用组合旋转
        wheel.quaternion.copy(combinedQuaternion);
      }
    });
  });

  return null;
}
