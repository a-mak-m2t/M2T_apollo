import { useRef, useEffect } from "react";
import { useGLTF } from "@react-three/drei";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";
import { useVehicleStore } from "@/stores";

export function useCarModel() {
  const { scene } = useGLTF("/models/gltf/ferrari.glb");
  // const vehicleStore = useVehicleStore(); // 暂时不需要

  // 材质引用
  const bodyMaterialRef = useRef<THREE.MeshPhysicalMaterial | null>(null);
  const detailsMaterialRef = useRef<THREE.MeshStandardMaterial | null>(null);
  const glassMaterialRef = useRef<THREE.MeshPhysicalMaterial | null>(null);

  // 车轮引用
  const wheelsRef = useRef<THREE.Object3D[]>([]);

  // 灯光网格引用
  const headlightMeshesRef = useRef<THREE.Mesh[]>([]);
  const brakelightMeshesRef = useRef<THREE.Mesh[]>([]);

  useEffect(() => {
    if (!scene) return;

    const carModel = scene.children[0];
    if (!carModel) return;

    // 设置材质
    setupMaterials(carModel);

    // 收集车轮
    collectWheels(carModel);

    // 设置灯光网格
    setupLightMeshes(carModel);
  }, [scene]);

  const setupMaterials = (carModel: THREE.Object3D) => {
    // 车身材质
    const bodyMaterial = new THREE.MeshPhysicalMaterial({
      color: 0xff0000,
      metalness: 1.0,
      roughness: 0.5,
      clearcoat: 1.0,
      clearcoatRoughness: 0.03,
    });
    bodyMaterialRef.current = bodyMaterial;

    // 细节材质
    const detailsMaterial = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      metalness: 1.0,
      roughness: 0.5,
    });
    detailsMaterialRef.current = detailsMaterial;

    // 玻璃材质
    const glassMaterial = new THREE.MeshPhysicalMaterial({
      color: 0xffffff,
      metalness: 0.25,
      roughness: 0,
      transmission: 1.0,
    });
    glassMaterialRef.current = glassMaterial;

    // 应用材质
    const body = carModel.getObjectByName("body") as THREE.Mesh | null;
    if (body) body.material = bodyMaterial;

    const rimNames = ["rim_fl", "rim_fr", "rim_rr", "rim_rl", "trim"];
    rimNames.forEach((name) => {
      const mesh = carModel.getObjectByName(name) as THREE.Mesh | null;
      if (mesh) mesh.material = detailsMaterial;
    });

    const glass = carModel.getObjectByName("glass") as THREE.Mesh | null;
    if (glass) glass.material = glassMaterial;
  };

  const collectWheels = (carModel: THREE.Object3D) => {
    const wheels = [
      carModel.getObjectByName("wheel_fl"),
      carModel.getObjectByName("wheel_fr"),
      carModel.getObjectByName("wheel_rl"),
      carModel.getObjectByName("wheel_rr"),
    ].filter(Boolean) as THREE.Object3D[];

    wheelsRef.current = wheels;
  };

  const setupLightMeshes = (carModel: THREE.Object3D) => {
    const frontGroup = carModel.getObjectByName(
      "lights",
    ) as THREE.Object3D | null;
    const rearGroup = carModel.getObjectByName(
      "lights_red",
    ) as THREE.Object3D | null;

    const ensureEmissive = (
      obj: THREE.Object3D,
      color: THREE.ColorRepresentation,
      meshArray: THREE.Mesh[],
    ) => {
      obj.traverse((child) => {
        const mesh = child as THREE.Mesh;
        if (mesh.isMesh) {
          const material = new THREE.MeshStandardMaterial({
            color: 0xffffff,
            emissive: new THREE.Color(color),
            emissiveIntensity: 0,
            toneMapped: true,
          });
          mesh.material = material;
          meshArray.push(mesh);
        }
      });
    };

    if (frontGroup) {
      ensureEmissive(frontGroup, 0xffffff, headlightMeshesRef.current);
    }
    if (rearGroup) {
      ensureEmissive(rearGroup, 0xff1a1a, brakelightMeshesRef.current);
    }
  };

  // 动画更新
  useFrame(() => {
    const sceneState = useVehicleStore.getState().scene;

    // 注意：车轮旋转逻辑已移至 CarWheels 组件中处理
    // 这里只处理灯光更新

    // 更新灯光强度
    headlightMeshesRef.current.forEach((mesh) => {
      const material = mesh.material as THREE.MeshStandardMaterial;
      material.emissiveIntensity = sceneState.currentHeadlightIntensity;
    });

    brakelightMeshesRef.current.forEach((mesh) => {
      const material = mesh.material as THREE.MeshStandardMaterial;
      material.emissiveIntensity = sceneState.currentBrakelightIntensity;
    });
  });

  return {
    scene,
    materials: {
      body: bodyMaterialRef.current,
      details: detailsMaterialRef.current,
      glass: glassMaterialRef.current,
    },
    meshes: {
      headlights: headlightMeshesRef.current,
      brakelights: brakelightMeshesRef.current,
    },
    wheels: wheelsRef.current,
  };
}

// 预加载模型
useGLTF.preload("/models/gltf/ferrari.glb");
