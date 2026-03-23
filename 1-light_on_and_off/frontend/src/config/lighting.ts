// Lighting and postprocessing configuration

export const LightingConfig = {
  // 前大灯 (lights) - 白色 有光锥可视化
  headlight: {
    // 近光灯配置
    lowBeam: {
      onIntensity: 4.0,
      offIntensity: 0.0,
      emissiveIntensity: 2.0,
      pointLightMultiplier: 1.8,
      spotLightMultiplier: 1.6,
      spotAngleDeg: 25,
      spotPenumbra: 0.4,
      spotDecay: 1.8,
      spotDistanceMin: 12,
      spotDistanceScale: 8,
      // 方向：近光向下俯仰、左右略向外偏
      pitchDeg: -6,
      yawOutwardDeg: 4,
      targetDistance: 6,
    },
    // 远光灯配置
    highBeam: {
      onIntensity: 6.0,
      offIntensity: 0.0,
      emissiveIntensity: 3.0,
      pointLightMultiplier: 2.5,
      spotLightMultiplier: 2.8,
      spotAngleDeg: 12,
      spotPenumbra: 0.25,
      spotDecay: 1.5,
      spotDistanceMin: 25,
      spotDistanceScale: 15,
      // 方向：远光接近平视、基本不外偏
      pitchDeg: -1.5,
      yawOutwardDeg: 0.5,
      targetDistance: 14,
    },
    // 光锥可视化配置
    cone: {
      opacity: 0.15,
      emissiveIntensity: 0.8,
      length: 10,
      radiusLow: 0.8,
      radiusHigh: 1.2,
    },
    color: 0xffffff,
    forwardSign: -1, // 车头朝向 -Z 方向
  },

  // 前转向灯 (leds_l, leds_r) - 白色
  frontTurnSignal: {
    onIntensity: 3.5,
    offIntensity: 0.0,
    emissiveIntensity: 2.0,
    pointLightMultiplier: 1.2,
    blinkRate: 1.0, // 每秒闪烁次数
    color: 0xffffff,
  },

  // 车身转向灯 (leds_turn_fl, leds_turn_fr, leds_turn_rl, leds_turn_rr) - 黄色
  bodyTurnSignal: {
    onIntensity: 3.0,
    offIntensity: 0.0,
    emissiveIntensity: 1.8,
    pointLightMultiplier: 1.0,
    blinkRate: 1.0,
    color: 0xffa500,
  },

  // 后刹车灯 (lights_red) - 红色
  brake: {
    onIntensity: 4.5,
    idleIntensity: 0,
    emissiveIntensity: 2.5,
    pointLightMultiplier: 1.2,
    color: 0xff2020,
    // 位置与几何相关配置
    edgeMarginX: 0.1, // 左右两端向内收的边距（米）
    zOutOffset: -0.05, // 相对包围盒后表面的外凸偏移
  },

  // 动画和平滑配置
  smoothing: {
    lerpRatePerSec: 2.0,
    blinkSmoothRate: 8.0,
  },

  // 后处理效果
  bloom: {
    enabled: true,
    strength: 0.2,
    radius: 0.25,
    threshold: 0.45,
  },
} as const;

export type LightingConfigType = typeof LightingConfig;
