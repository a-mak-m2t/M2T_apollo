import { memo } from "react";
import { Scene } from "./scene/Scene";

const CONTAINER_STYLES = {
  position: "fixed" as const,
  inset: 0,
  width: "100vw",
  height: "100vh",
  overflow: "hidden" as const,
  background: "#0a1020",
};

const ModernCarScene = memo(() => {
  return (
    <div style={CONTAINER_STYLES}>
      <Scene />
    </div>
  );
});

ModernCarScene.displayName = "ModernCarScene";

export default ModernCarScene;
