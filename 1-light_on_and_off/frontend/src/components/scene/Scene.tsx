import { Suspense } from "react";
import { Canvas } from "@react-three/fiber";
import { OrbitControls, Environment } from "@react-three/drei";
import { EffectComposer } from "@react-three/postprocessing";
import { Car } from "@/components/car/Car";
import { Lights } from "@/components/lights/Lights";
import { Effects } from "./Effects";
import { GroundScroller } from "./GroundScroller";

interface SceneProps {
  className?: string;
}

export function Scene({ className }: SceneProps) {
  return (
    <div className={className} style={{ width: "100%", height: "100%" }}>
      <Canvas
        camera={{
          position: [4.25, 1.4, -4.5],
          fov: 40,
          near: 0.1,
          far: 100,
        }}
        gl={{
          antialias: true,
          toneMapping: 2, // ACESFilmicToneMapping
          toneMappingExposure: 0.6,
        }}
        style={{ background: "#0a1020" }}
      >
        {/* 控制器 */}
        <OrbitControls
          maxDistance={9}
          maxPolarAngle={Math.PI / 2}
          target={[0, 0.5, 0]}
        />

        {/* 环境和背景 */}
        <color attach="background" args={["#0a1020"]} />
        <fog attach="fog" args={["#0a1020", 8, 18]} />

        {/* HDR环境贴图 */}
        <Suspense fallback={null}>
          <Environment
            files="/textures/rural_evening_road_4k.hdr"
            background={false}
          />
        </Suspense>

        {/* 滚动地面：根据速度向后移动 */}
        <GroundScroller
          args={[20, 20]}
          sectionSize={1}
          cellSize={0.5}
          speedMultiplier={1.0}
        />

        {/* 场景灯光 */}
        <Lights />

        {/* 车辆模型 */}
        <Suspense fallback={null}>
          <Car />
        </Suspense>

        {/* 后处理效果 */}
        <EffectComposer>
          <Effects />
        </EffectComposer>
      </Canvas>
    </div>
  );
}
