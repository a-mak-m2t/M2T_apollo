import { useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import { Grid } from "@react-three/drei";
import * as THREE from "three";
import { useVehicleStore } from "@/stores";

interface GroundScrollerProps {
  args?: [number, number];
  sectionSize?: number;
  sectionColor?: string;
  cellSize?: number;
  cellColor?: string;
  fadeDistance?: number;
  fadeStrength?: number;
  tileLength?: number; // 单个片段在 Z 方向长度（米）
  tilesCount?: number; // 片段数量（>=3）
  speedMultiplier?: number; // 速度倍数
}

export function GroundScroller({
  args = [20, 20],
  sectionSize = 1,
  sectionColor = "#ffffff",
  cellSize = 0.5,
  cellColor = "#ffffff",
  fadeDistance = 30,
  fadeStrength = 1,
  tileLength = 10,
  tilesCount = 5,
  speedMultiplier = 1,
}: GroundScrollerProps) {
  const tilesRef = useRef<THREE.Group[]>([]);
  const speedMs = useVehicleStore((s) => s.speed);

  // 预计算片段索引数组，避免每帧创建
  const indices = useMemo(
    () => Array.from({ length: Math.max(3, tilesCount) }, (_, i) => i),
    [tilesCount],
  );

  useFrame((_, delta) => {
    const v = speedMs * speedMultiplier; // m/s with speed multiplier
    const totalSpan = tileLength * indices.length;
    const halfSpan = totalSpan / 2;

    tilesRef.current.forEach((tile) => {
      if (!tile) return;
      tile.position.z += v * delta; // 地面向+Z，车看起来向- Z 行驶

      // 超出视野前方则回收至后方，形成循环
      if (tile.position.z > halfSpan) {
        tile.position.z -= totalSpan;
      }
    });
  });

  return (
    <group position={[0, 0, 0]}>
      {indices.map((i) => (
        <group
          key={`grid-tile-${i}`}
          ref={(ref) => {
            if (ref) tilesRef.current[i] = ref;
          }}
          position={[0, 0, (i - Math.floor(indices.length / 2)) * tileLength]}
        >
          <Grid
            args={args}
            sectionSize={sectionSize}
            sectionColor={sectionColor}
            cellSize={cellSize}
            cellColor={cellColor}
            fadeDistance={fadeDistance}
            fadeStrength={fadeStrength}
            followCamera={false}
          />
        </group>
      ))}
    </group>
  );
}
