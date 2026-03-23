import { useRef, useMemo, useCallback } from "react";
import type { JSX } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";
import { useVehicleStore } from "@/stores";
import { LightingConfig } from "@/config/lighting";

interface VehicleLightsProps {
  carModel?: THREE.Object3D;
}

interface LightCone {
  mesh: THREE.Mesh;
  material: THREE.MeshPhysicalMaterial;
  group: THREE.Group;
}

// 通用点光源创建函数
const createPointLight = (
  key: string,
  color: string,
  position: THREE.Vector3,
  distance: number,
  ref?: (light: THREE.PointLight) => void,
) => (
  <pointLight
    key={key}
    ref={ref}
    color={color}
    intensity={0}
    distance={distance}
    decay={2}
    position={[position.x, position.y, position.z]}
  />
);

// 计算闪烁强度的工具函数
const getBlinkIntensity = (baseIntensity: number, blinkRate: number) => {
  if (baseIntensity === 0) return 0;
  const time = performance.now() / 1000;
  const blink = Math.sin(time * Math.PI * 2 * blinkRate) > 0 ? 1 : 0;
  return baseIntensity * blink;
};

export function VehicleLights({ carModel }: VehicleLightsProps) {
  const sceneState = useVehicleStore((state) => state.scene);
  const signals = useVehicleStore((state) => state.signals);

  // 灯光引用
  const headlightPointLights = useRef<THREE.PointLight[]>([]);
  const headlightSpotLights = useRef<THREE.SpotLight[]>([]);
  const brakelightPointLights = useRef<THREE.PointLight[]>([]);
  const frontTurnSignalLights = useRef<THREE.PointLight[]>([]);
  const bodyTurnSignalLights = useRef<THREE.PointLight[]>([]);
  const headlightCones = useRef<LightCone[]>([]);

  // 创建单个光锥的辅助函数
  const createLightCone = (
    isRight: boolean,
    position: THREE.Vector3,
    index: number,
  ) => {
    const coneLength = LightingConfig.headlight.cone.length;
    const coneRadius = LightingConfig.headlight.cone.radiusLow;
    const side = isRight ? "right" : "left";

    return (
      <group
        key={`headlight-cone-group-${side}`}
        ref={(ref) => {
          if (ref) {
            const meshChild = ref.children[0] as THREE.Mesh;
            if (meshChild) {
              const material = meshChild.material as THREE.MeshPhysicalMaterial;
              headlightCones.current[index] = {
                mesh: meshChild,
                material,
                group: ref,
              };
            }
          }
        }}
        position={[position.x, position.y, position.z]}
        rotation={[Math.PI / 2, 0, 0]}
      >
        <mesh position={[0, -coneLength / 2.2, 0]} visible={false}>
          <coneGeometry args={[coneRadius, coneLength, 24, 1, true]} />
          <meshPhysicalMaterial
            color={LightingConfig.headlight.color}
            transparent
            opacity={LightingConfig.headlight.cone.opacity}
            depthWrite={false}
            roughness={1}
            metalness={0}
            emissive={new THREE.Color(LightingConfig.headlight.color)}
            emissiveIntensity={0.5}
            side={THREE.DoubleSide}
            blending={THREE.AdditiveBlending}
          />
        </mesh>
      </group>
    );
  };

  // 创建可视化光锥
  const createLightCones = () => {
    if (!lightPositions) return [];

    return [
      createLightCone(true, lightPositions.headlightRight, 0),
      createLightCone(false, lightPositions.headlightLeft, 1),
    ];
  };

  // 获取组中心点的辅助函数
  const getGroupCenter = (carModel: THREE.Object3D, groupName: string) => {
    const group = carModel.getObjectByName(groupName) as THREE.Object3D | null;
    return group
      ? new THREE.Box3().setFromObject(group).getCenter(new THREE.Vector3())
      : null;
  };

  // 计算前大灯位置
  const calculateHeadlightPositions = useCallback(
    (carModel: THREE.Object3D) => {
      const frontLightsGroup = carModel.getObjectByName(
        "lights",
      ) as THREE.Object3D | null;
      const headlightCenter = new THREE.Vector3(0, 0.5, 2);
      const headlightLeft = new THREE.Vector3(0.3, 0.5, 2);
      const headlightRight = new THREE.Vector3(-0.3, 0.5, 2);

      if (frontLightsGroup) {
        const box = new THREE.Box3().setFromObject(frontLightsGroup);
        const center = box.getCenter(new THREE.Vector3());
        const frontZ = box.min.z;
        const zOffset = -0.04;
        const y = center.y;
        headlightCenter.set(center.x, y, frontZ + zOffset);
        headlightLeft.set(box.min.x, y, frontZ + zOffset);
        headlightRight.set(box.max.x, y, frontZ + zOffset);
      }

      return { headlightCenter, headlightLeft, headlightRight };
    },
    [],
  );

  // 计算刹车灯位置
  const calculateBrakePositions = useCallback((carModel: THREE.Object3D) => {
    const brakesGroup = carModel.getObjectByName(
      "brakes",
    ) as THREE.Object3D | null;
    const brakesCenter =
      getGroupCenter(carModel, "brakes") || new THREE.Vector3(0, 0.5, -2.1);
    const lrMargin = LightingConfig.brake.edgeMarginX;
    const lrZOffset = LightingConfig.brake.zOutOffset;

    const positions = [
      new THREE.Vector3(brakesCenter.x - 0.2, brakesCenter.y, brakesCenter.z),
      new THREE.Vector3(brakesCenter.x, brakesCenter.y, brakesCenter.z),
      new THREE.Vector3(brakesCenter.x + 0.2, brakesCenter.y, brakesCenter.z),
    ];

    if (brakesGroup) {
      const box = new THREE.Box3().setFromObject(brakesGroup);
      const center = box.getCenter(new THREE.Vector3());
      const y = center.y;
      const z = box.max.z + lrZOffset;
      positions[0].set(box.min.x + lrMargin, y, z);
      positions[1].set(center.x, y, z);
      positions[2].set(box.max.x - lrMargin, y, z);
    }

    positions[1].add(new THREE.Vector3(0, 0.05, 0.1)); // 中间刹车灯偏移
    return positions;
  }, []);

  // 计算车身转向灯位置
  const calculateBodyTurnPositions = useCallback((carModel: THREE.Object3D) => {
    const defaultPositions = [
      new THREE.Vector3(0.5, 0.3, 1.5),
      new THREE.Vector3(-0.5, 0.3, 1.5),
      new THREE.Vector3(0.5, 0.3, -1.5),
      new THREE.Vector3(-0.5, 0.3, -1.5),
    ];

    const groupNames = [
      "leds_turn_fl",
      "leds_turn_fr",
      "leds_turn_rl",
      "leds_turn_rr",
    ];
    const biases = [
      new THREE.Vector3(-0.05, 0.0, 0),
      new THREE.Vector3(0.05, 0.0, 0),
      new THREE.Vector3(0, 0.0, 0.05),
      new THREE.Vector3(0, 0.0, 0.05),
    ];

    return groupNames.map((name, index) => {
      const position =
        getGroupCenter(carModel, name) || defaultPositions[index];
      if (index === 0) position.add(new THREE.Vector3(0, 0.05, 0.1));
      return position.add(biases[index]);
    });
  }, []);

  // 计算灯光位置
  const lightPositions = useMemo(() => {
    if (!carModel) return null;

    const { headlightCenter, headlightLeft, headlightRight } =
      calculateHeadlightPositions(carModel);
    const brakelights = calculateBrakePositions(carModel);
    const bodyTurn = calculateBodyTurnPositions(carModel);

    return {
      headlight: headlightCenter,
      headlightLeft,
      headlightRight,
      brakelights,
      frontTurnLeft:
        getGroupCenter(carModel, "leds_l") || new THREE.Vector3(0.4, 0.5, 1.8),
      frontTurnRight:
        getGroupCenter(carModel, "leds_r") || new THREE.Vector3(-0.4, 0.5, 1.8),
      bodyTurn,
    };
  }, [
    carModel,
    calculateHeadlightPositions,
    calculateBrakePositions,
    calculateBodyTurnPositions,
  ]);

  // 创建前大灯点光源和聚光灯
  const createHeadlights = () => {
    if (!lightPositions) return [];

    const isHighBeam = signals.high_beam;
    const config = isHighBeam
      ? LightingConfig.headlight.highBeam
      : LightingConfig.headlight.lowBeam;

    const spotDistance = Math.max(
      config.spotDistanceMin,
      config.spotDistanceScale * 2,
    );
    const spotAngle = THREE.MathUtils.degToRad(config.spotAngleDeg);
    const pitchRad = THREE.MathUtils.degToRad(config.pitchDeg ?? 0);
    const yawOutRad = THREE.MathUtils.degToRad(config.yawOutwardDeg ?? 0);
    const targetDistance = config.targetDistance ?? 8;

    const makeTarget = (isRight: boolean, basePos: THREE.Vector3) => {
      const yaw = (isRight ? -1 : 1) * yawOutRad;
      const dir = new THREE.Vector3(0, 0, -1)
        .applyAxisAngle(new THREE.Vector3(0, 1, 0), yaw)
        .applyAxisAngle(new THREE.Vector3(1, 0, 0), pitchRad);
      return basePos.clone().add(dir.multiplyScalar(targetDistance));
    };

    const headlightData = [
      { position: lightPositions.headlightRight, isRight: true, index: 0 },
      { position: lightPositions.headlightLeft, isRight: false, index: 1 },
    ];

    const lights: JSX.Element[] = [];

    // 创建点光源
    headlightData.forEach(({ position, index }) => {
      lights.push(
        createPointLight(
          `headlight-point-${index + 1}`,
          LightingConfig.headlight.color.toString(),
          position,
          2.5,
          (ref) => {
            headlightPointLights.current[index] = ref;
          },
        ),
      );
    });

    // 创建聚光灯
    headlightData.forEach(({ position, isRight, index }) => {
      const target = makeTarget(isRight, position);
      lights.push(
        <spotLight
          key={`headlight-spot-${index + 1}`}
          ref={(ref) => {
            if (ref) headlightSpotLights.current[index] = ref;
          }}
          color={LightingConfig.headlight.color}
          intensity={0}
          distance={spotDistance}
          angle={spotAngle}
          penumbra={config.spotPenumbra}
          decay={config.spotDecay}
          position={[position.x, position.y + 0.02, position.z]}
          target-position={
            [target.x, target.y, target.z] as unknown as number[]
          }
        />,
      );
    });

    return lights;
  };

  // 创建刹车灯
  const createBrakeLights = () => {
    if (!lightPositions) return [];
    return lightPositions.brakelights.map((position, index) =>
      createPointLight(
        `brakelight-point-${index + 1}`,
        LightingConfig.brake.color.toString(),
        position,
        2.0,
        (ref) => {
          brakelightPointLights.current[index] = ref;
        },
      ),
    );
  };

  // 创建前转向灯
  const createFrontTurnSignals = () => {
    if (!lightPositions) return [];

    const frontTurnData = [
      {
        position: lightPositions.frontTurnLeft,
        key: "front-turn-left",
        index: 0,
      },
      {
        position: lightPositions.frontTurnRight,
        key: "front-turn-right",
        index: 1,
      },
    ];

    return frontTurnData.map(({ position, key, index }) =>
      createPointLight(
        key,
        LightingConfig.frontTurnSignal.color.toString(),
        position,
        1.5,
        (ref) => {
          frontTurnSignalLights.current[index] = ref;
        },
      ),
    );
  };

  // 创建车身转向灯
  const createBodyTurnSignals = () => {
    if (!lightPositions) return [];
    return lightPositions.bodyTurn.map((position, index) =>
      createPointLight(
        `body-turn-${index}`,
        LightingConfig.bodyTurnSignal.color.toString(),
        position,
        1.2,
        (ref) => {
          bodyTurnSignalLights.current[index] = ref;
        },
      ),
    );
  };

  // 动画更新
  useFrame(() => {
    if (!lightPositions) return;
    const isHighBeam = signals.high_beam;
    const headlightConfig = isHighBeam
      ? LightingConfig.headlight.highBeam
      : LightingConfig.headlight.lowBeam;

    // 计算最终前大灯强度
    const finalHeadlightIntensity = sceneState.currentHeadlightIntensity;

    // 更新前大灯点光源强度
    headlightPointLights.current.forEach((light) => {
      if (light) {
        light.intensity =
          finalHeadlightIntensity * headlightConfig.pointLightMultiplier;
      }
    });

    // 更新前大灯聚光灯强度
    headlightSpotLights.current.forEach((light) => {
      if (light) {
        light.intensity =
          finalHeadlightIntensity * headlightConfig.spotLightMultiplier;
        // 更新聚光灯角度（远近光切换）
        light.angle = THREE.MathUtils.degToRad(headlightConfig.spotAngleDeg);
        light.penumbra = headlightConfig.spotPenumbra;
        light.decay = headlightConfig.spotDecay;
        light.distance = Math.max(
          headlightConfig.spotDistanceMin,
          headlightConfig.spotDistanceScale * 2,
        );
        // 更新聚光灯目标方向（包含俯仰与外偏角）
        const pitchRad = THREE.MathUtils.degToRad(
          headlightConfig.pitchDeg ?? 0,
        );
        const yawOutRad = THREE.MathUtils.degToRad(
          headlightConfig.yawOutwardDeg ?? 0,
        );
        const targetDistance = headlightConfig.targetDistance ?? 8;
        const isRight = light === headlightSpotLights.current[0];
        const basePos = isRight
          ? lightPositions.headlightRight
          : lightPositions.headlightLeft;
        const yaw = (isRight ? -1 : 1) * yawOutRad;
        const dir = new THREE.Vector3(0, 0, -1)
          .applyAxisAngle(new THREE.Vector3(0, 1, 0), yaw)
          .applyAxisAngle(new THREE.Vector3(1, 0, 0), pitchRad)
          .multiplyScalar(targetDistance);
        const target = basePos.clone().add(dir);
        light.target.position.set(target.x, target.y, target.z);
        light.target.updateMatrixWorld();
      }
    });

    // 计算最终刹车灯强度
    const finalBrakelightIntensity = sceneState.currentBrakelightIntensity;

    // 更新刹车灯强度
    brakelightPointLights.current.forEach((light) => {
      if (light) {
        light.intensity =
          finalBrakelightIntensity * LightingConfig.brake.pointLightMultiplier;
      }
    });

    // 计算最终转向灯强度
    const finalTurnSignalIntensity = sceneState.currentFrontTurnSignalIntensity;

    // 更新前转向灯强度
    frontTurnSignalLights.current.forEach((light, index) => {
      if (light) {
        let intensity = 0;
        if (signals.turn_signal === 1 && index === 0) {
          // 左转
          intensity = getBlinkIntensity(
            finalTurnSignalIntensity,
            LightingConfig.frontTurnSignal.blinkRate,
          );
        } else if (signals.turn_signal === 2 && index === 1) {
          // 右转
          intensity = getBlinkIntensity(
            finalTurnSignalIntensity,
            LightingConfig.frontTurnSignal.blinkRate,
          );
        }
        light.intensity =
          intensity * LightingConfig.frontTurnSignal.pointLightMultiplier;
      }
    });

    // 更新车身转向灯强度
    const finalBodyTurnIntensity = sceneState.currentBodyTurnSignalIntensity;

    bodyTurnSignalLights.current.forEach((light, index) => {
      if (light) {
        let intensity = 0;

        if (signals.emergency_light) {
          // 双闪模式
          intensity = getBlinkIntensity(
            finalBodyTurnIntensity,
            LightingConfig.bodyTurnSignal.blinkRate,
          );
        } else if (signals.turn_signal === 1) {
          // 左转 - 前左(0)和后左(2)
          if (index === 0 || index === 2) {
            intensity = getBlinkIntensity(
              finalBodyTurnIntensity,
              LightingConfig.bodyTurnSignal.blinkRate,
            );
          }
        } else if (signals.turn_signal === 2) {
          // 右转 - 前右(1)和后右(3)
          if (index === 1 || index === 3) {
            intensity = getBlinkIntensity(
              finalBodyTurnIntensity,
              LightingConfig.bodyTurnSignal.blinkRate,
            );
          }
        }

        light.intensity =
          intensity * LightingConfig.bodyTurnSignal.pointLightMultiplier;
      }
    });

    // 更新光锥可见性、大小和朝向
    headlightCones.current.forEach((coneObj) => {
      if (coneObj && coneObj.mesh && coneObj.material && coneObj.group) {
        const isVisible =
          sceneState.isHeadlightOn && finalHeadlightIntensity > 0.01;
        coneObj.mesh.visible = isVisible;

        if (isVisible) {
          // 更新发光强度
          coneObj.material.emissiveIntensity =
            finalHeadlightIntensity *
            LightingConfig.headlight.cone.emissiveIntensity;
          coneObj.material.opacity = LightingConfig.headlight.cone.opacity;

          // 根据远近光调整锥形大小
          const newRadius = isHighBeam
            ? LightingConfig.headlight.cone.radiusHigh
            : LightingConfig.headlight.cone.radiusLow;

          // 重新创建几何体以改变半径
          coneObj.mesh.geometry.dispose();
          coneObj.mesh.geometry = new THREE.ConeGeometry(
            newRadius,
            LightingConfig.headlight.cone.length,
            24,
            1,
            true,
          );

          // 根据远近光调整朝向角度
          const pitchRad = THREE.MathUtils.degToRad(
            headlightConfig.pitchDeg ?? 0,
          );
          const yawOutRad = THREE.MathUtils.degToRad(
            headlightConfig.yawOutwardDeg ?? 0,
          );
          // 判断左右：通过光锥在数组中的索引（0=右，1=左）
          const index = headlightCones.current.indexOf(coneObj);
          const isRight = index === 0;
          const yaw = (isRight ? -1 : 1) * yawOutRad;

          // 设置group的旋转：基础旋转(Math.PI/2) + 俯仰角 + 偏航角
          coneObj.group.rotation.set(Math.PI / 2 + pitchRad, yaw, 0);
        }
      }
    });
  });

  if (!lightPositions) return null;

  return (
    <>
      {createHeadlights()}
      {createBrakeLights()}
      {createFrontTurnSignals()}
      {createBodyTurnSignals()}
      {createLightCones()}
    </>
  );
}
