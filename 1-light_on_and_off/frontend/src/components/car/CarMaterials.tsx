import { useEffect, useMemo } from "react";
import * as THREE from "three";

interface CarMaterialsProps {
  carModel: THREE.Object3D;
}

// 基础材质配置
const BASE_MATERIAL_CONFIGS = {
  details: {
    color: 0xffffff,
    metalness: 1.0,
    roughness: 0.5,
  },
  glass: {
    color: 0xffffff,
    metalness: 0.25,
    roughness: 0,
    transmission: 1.0,
  },
} as const;

// 组件名称映射
const MATERIAL_MAPPINGS = {
  body: ["body"],
  details: ["rim_fl", "rim_fr", "rim_rr", "rim_rl", "trim"],
  glass: ["glass"],
} as const;

export function CarMaterials({ carModel }: CarMaterialsProps) {
  // 使用默认材质参数
  const bodyColor = "#ff0000";
  const metalness = 1.0;
  const roughness = 0.5;
  const scheme = "default" as "default" | "metallic" | "carbon" | "matte";

  // 根据参数动态创建材质
  const materials = useMemo(() => {
    const normalizeColor = (value: string | number): string | number => {
      if (typeof value === "number") return value;
      const trimmed = value.trim();
      // 十进制数字字符串，如 "16777215"
      if (/^\d+$/.test(trimmed)) {
        const asNumber = Number(trimmed);
        if (Number.isFinite(asNumber)) return asNumber;
      }
      // 纯 6/3 位十六进制无前缀，如 "ff0000" 或 "f00"
      if (
        /^[0-9a-fA-F]{3}$/.test(trimmed) ||
        /^[0-9a-fA-F]{6}$/.test(trimmed)
      ) {
        return `#${trimmed}`;
      }
      // 其余情况直接返回（可能已是 "#rrggbb" 或命名色）
      return trimmed;
    };

    // 车身材质配置根据调试参数
    const bodyConfig = {
      color: new THREE.Color(normalizeColor(bodyColor)),
      metalness,
      roughness,
      clearcoat: scheme === "metallic" ? 1.0 : scheme === "carbon" ? 0.8 : 0.5,
      clearcoatRoughness: scheme === "matte" ? 0.8 : 0.03,
    };

    return {
      body: new THREE.MeshPhysicalMaterial(bodyConfig),
      details: new THREE.MeshStandardMaterial(BASE_MATERIAL_CONFIGS.details),
      glass: new THREE.MeshPhysicalMaterial(BASE_MATERIAL_CONFIGS.glass),
    };
  }, [bodyColor, metalness, roughness, scheme]);

  // 应用材质的辅助函数
  const applyMaterialToObjects = (
    carModel: THREE.Object3D,
    objectNames: readonly string[],
    material: THREE.Material,
  ) => {
    objectNames.forEach((name) => {
      const mesh = carModel.getObjectByName(name) as THREE.Mesh | null;
      if (mesh) {
        mesh.material = material;
      }
    });
  };

  useEffect(() => {
    if (!carModel) return;

    // 批量应用材质
    applyMaterialToObjects(carModel, MATERIAL_MAPPINGS.body, materials.body);
    applyMaterialToObjects(
      carModel,
      MATERIAL_MAPPINGS.details,
      materials.details,
    );
    applyMaterialToObjects(carModel, MATERIAL_MAPPINGS.glass, materials.glass);

    // 清理函数：清理旧材质
    return () => {
      Object.values(materials).forEach((material) => {
        material.dispose();
      });
    };
  }, [carModel, materials]);

  return null;
}
