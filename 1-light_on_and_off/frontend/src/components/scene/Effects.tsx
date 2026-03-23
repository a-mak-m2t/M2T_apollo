import { Bloom } from "@react-three/postprocessing";
import { LightingConfig } from "@/config/lighting";

export function Effects() {
  const bloomEnabled = true;
  const bloomIntensity = 0.2;
  const bloomThreshold = 0.45;

  if (!bloomEnabled) {
    return null;
  }

  return (
    <Bloom
      intensity={bloomIntensity}
      luminanceThreshold={bloomThreshold}
      luminanceSmoothing={LightingConfig.bloom.radius}
      mipmapBlur
    />
  );
}
