import React from "react";
import { useVehicleStore } from "../stores";
import type { VehicleStore } from "../stores";

// Stable selectors to prevent infinite loops
const controlsSelector = (state: VehicleStore) => ({
  throttle: state.throttle,
  speed: state.speed,
  steering: state.steering_target,
  gear: state.gear_location,
  brake: state.brake,
  parking_brake: state.parking_brake,
});

export const useVehicle = () => {
  const controls = useVehicleStore(controlsSelector);
  const lights = useVehicleStore((state) => state.signals);
  const scene = useVehicleStore((state) => state.scene);
  const websocket = useVehicleStore((state) => state.websocket);

  // Extract action functions using stable selectors
  const setThrottle = useVehicleStore((state) => state.setThrottle);
  const setSpeed = useVehicleStore((state) => state.setSpeed);
  const setSteering = useVehicleStore((state) => state.setSteering);
  const setGear = useVehicleStore((state) => state.setGear);
  const setBrake = useVehicleStore((state) => state.setBrake);
  const setParkingBrake = useVehicleStore((state) => state.setParkingBrake);

  const setTurnSignal = useVehicleStore((state) => state.setTurnSignal);
  const setHighBeam = useVehicleStore((state) => state.setHighBeam);
  const setLowBeam = useVehicleStore((state) => state.setLowBeam);
  const setHorn = useVehicleStore((state) => state.setHorn);
  const setEmergencyLight = useVehicleStore((state) => state.setEmergencyLight);
  const setHeadlight = useVehicleStore((state) => state.setHeadlight);
  const setBrakeLight = useVehicleStore((state) => state.setBrakeLight);

  const updateHeadlightIntensity = useVehicleStore(
    (state) => state.updateHeadlightIntensity,
  );
  const updateBrakelightIntensity = useVehicleStore(
    (state) => state.updateBrakelightIntensity,
  );
  const updateFrontTurnSignalIntensity = useVehicleStore(
    (state) => state.updateFrontTurnSignalIntensity,
  );
  const updateBodyTurnSignalIntensity = useVehicleStore(
    (state) => state.updateBodyTurnSignalIntensity,
  );
  const updateWheelRotation = useVehicleStore(
    (state) => state.updateWheelRotation,
  );
  const updateDistanceTraveled = useVehicleStore(
    (state) => state.updateDistanceTraveled,
  );
  const updateSteeringWheelRotation = useVehicleStore(
    (state) => state.updateSteeringWheelRotation,
  );
  const updateFrontWheelAngle = useVehicleStore(
    (state) => state.updateFrontWheelAngle,
  );

  const emergencyStop = useVehicleStore((state) => state.emergencyStop);
  const resetVehicle = useVehicleStore((state) => state.resetVehicle);
  const setDrivingMode = useVehicleStore((state) => state.setDrivingMode);
  const setAction = useVehicleStore((state) => state.setAction);

  const connectWebSocket = useVehicleStore((state) => state.connectWebSocket);
  const disconnectWebSocket = useVehicleStore(
    (state) => state.disconnectWebSocket,
  );
  const sendControlCommand = useVehicleStore(
    (state) => state.sendControlCommand,
  );
  const setAutoSending = useVehicleStore((state) => state.setAutoSending);

  // Create stable actions object using useMemo to prevent infinite loops
  const actions = React.useMemo(
    () => ({
      controls: {
        setThrottle,
        setSpeed,
        setSteering,
        setGear,
        setBrake,
        setParkingBrake,
      },
      lights: {
        setTurnSignal,
        setHighBeam,
        setLowBeam,
        setHorn,
        setEmergencyLight,
        setHeadlight,
        setBrakeLight,
      },
      scene: {
        updateHeadlightIntensity,
        updateBrakelightIntensity,
        updateFrontTurnSignalIntensity,
        updateBodyTurnSignalIntensity,
        updateWheelRotation,
        updateDistanceTraveled,
        updateSteeringWheelRotation,
        updateFrontWheelAngle,
      },
      misc: {
        emergencyStop,
        resetVehicle,
        setDrivingMode,
        setAction,
      },
      websocket: {
        connectWebSocket,
        disconnectWebSocket,
        sendControlCommand,
        setAutoSending,
      },
    }),
    [
      setThrottle,
      setSpeed,
      setSteering,
      setGear,
      setBrake,
      setParkingBrake,
      setTurnSignal,
      setHighBeam,
      setLowBeam,
      setHorn,
      setEmergencyLight,
      setHeadlight,
      setBrakeLight,
      updateHeadlightIntensity,
      updateBrakelightIntensity,
      updateFrontTurnSignalIntensity,
      updateBodyTurnSignalIntensity,
      updateWheelRotation,
      updateDistanceTraveled,
      updateSteeringWheelRotation,
      updateFrontWheelAngle,
      emergencyStop,
      resetVehicle,
      setDrivingMode,
      setAction,
      connectWebSocket,
      disconnectWebSocket,
      sendControlCommand,
      setAutoSending,
    ],
  );

  return { controls, lights, scene, websocket, actions };
};
