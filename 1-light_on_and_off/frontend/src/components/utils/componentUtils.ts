import * as THREE from "three";

/**
 * 获取对象组中心点的工具函数
 */
export const getGroupCenter = (
  carModel: THREE.Object3D,
  groupName: string,
): THREE.Vector3 | null => {
  const group = carModel.getObjectByName(groupName) as THREE.Object3D | null;
  return group
    ? new THREE.Box3().setFromObject(group).getCenter(new THREE.Vector3())
    : null;
};

/**
 * 计算闪烁强度的工具函数
 */
export const getBlinkIntensity = (
  baseIntensity: number,
  blinkRate: number,
): number => {
  if (baseIntensity === 0) return 0;
  const time = performance.now() / 1000;
  const blink = Math.sin(time * Math.PI * 2 * blinkRate) > 0 ? 1 : 0;
  return baseIntensity * blink;
};

/**
 * 创建基础点光源的工具函数
 */
export const createPointLightElement = (
  key: string,
  color: string,
  position: THREE.Vector3,
  distance: number,
  ref?: (light: THREE.PointLight) => void,
) => ({
  key,
  type: "pointLight" as const,
  props: {
    ref,
    color,
    intensity: 0,
    distance,
    decay: 2,
    position: [position.x, position.y, position.z] as [number, number, number],
  },
});

/**
 * 应用材质到多个对象的工具函数
 */
export const applyMaterialToObjects = (
  carModel: THREE.Object3D,
  objectNames: readonly string[],
  material: THREE.Material,
): void => {
  objectNames.forEach((name) => {
    const mesh = carModel.getObjectByName(name) as THREE.Mesh | null;
    if (mesh) {
      mesh.material = material;
    }
  });
};

/**
 * 颜色常量
 */
export const COLORS = {
  ACTIVE_GREEN: "#4CAF50",
  ACTIVE_YELLOW: "#FFC107",
  ACTIVE_RED: "#F44336",
  ACTIVE_BLUE: "#2196F3",
  INACTIVE: "#666",
} as const;

/**
 * 物理常量
 */
export const PHYSICS_CONSTANTS = {
  WHEEL_RADIUS_M: 0.33, // 轮胎半径（米）
  MAX_STEERING_WHEEL_ROTATION: 2 * 2 * Math.PI, // 方向盘最大旋转角度（弧度）- 左右各两圈，总共四圈
  MAX_FRONT_WHEEL_ANGLE: Math.PI / 6, // 前轮最大转角（30度）
  // 新增：方向盘转向比例，方向盘转4圈对应前轮转30度
  STEERING_RATIO: (4 * Math.PI) / (Math.PI / 6), // 方向盘转角与前轮转角的比例关系
} as const;
