export function Lights() {
  const lightingEnabled = true;
  const lightingIntensity = 1.0;

  if (!lightingEnabled) {
    return null;
  }

  return (
    <>
      {/* 黄昏环境光：半球光 + 暖色太阳光 */}
      <hemisphereLight args={[0x335577, 0x080b12, 0.35 * lightingIntensity]} />
      <directionalLight
        args={[0xffb37a, 0.2 * lightingIntensity]}
        position={[-6, 3, -2]}
      />
    </>
  );
}
