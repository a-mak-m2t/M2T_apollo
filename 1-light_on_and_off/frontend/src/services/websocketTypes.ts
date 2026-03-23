// Apollo WebSocket Bridge Protocol Types
// WebSocket communication protocol definitions

export type ConnectionStatus =
  | "disconnected"
  | "connecting"
  | "connected"
  | "error"
  | "reconnecting";

// === Base Message Structure ===
export interface BaseMessage {
  id: string; // 唯一消息ID
  timestamp: number; // 时间戳
  version: string; // 协议版本
}

// === Client to Server Messages ===
export interface ClientRequest extends BaseMessage {
  type: "request";
  action: ClientAction;
  data?: unknown;
}

export type ClientAction =
  | "connect" // Establish connection
  | "subscribe" // Subscribe to data streams
  | "unsubscribe" // Unsubscribe from streams
  | "send_control" // Send control commands
  | "get_status" // Get system status
  | "ping" // Heartbeat check
  | "configure"; // Configure parameters

// === Server to Client Messages ===
export interface ServerResponse extends BaseMessage {
  type: "response" | "data" | "error" | "event";
  request_id?: string; // Corresponding request ID (matches backend naming)
  requestId?: string; // Legacy support for camelCase
}

export interface ResponseMessage extends ServerResponse {
  type: "response";
  success: boolean;
  data?: unknown;
  error?: string;
}

export interface DataMessage extends ServerResponse {
  type: "data";
  channel: DataChannel;
  data: VehicleData;
}

export interface ErrorMessage extends ServerResponse {
  type: "error";
  code: string;
  message: string;
  details?: unknown;
}

export interface EventMessage extends ServerResponse {
  type: "event";
  event: ServerEvent;
  data?: unknown;
}

// === Data Channel Types ===
export type DataChannel =
  | "chassis"
  | "localization"
  | "control"
  | "perception"
  | "planning";

// === Vehicle Data Types ===
export interface VehicleData {
  chassis?: ChassisMessage;
  localization?: LocalizationMessage;
  control?: ControlMessage;
  perception?: PerceptionMessage;
  planning?: PlanningMessage;
}

// === Specific Data Message Types ===
export interface ChassisMessage {
  speed_mps: number; // Speed (m/s)
  steering_percentage: number; // Steering angle percentage
  gear_location: number; // Gear position
  throttle_percentage: number; // Throttle percentage
  brake_percentage: number; // Brake percentage
  engine_rpm?: number; // Engine RPM
  fuel_level?: number; // Fuel level
}

export interface LocalizationMessage {
  position_x: number; // X coordinate
  position_y: number; // Y coordinate
  position_z: number; // Z coordinate
  heading: number; // Heading angle
  linear_velocity_x: number; // Linear velocity in X direction
  linear_velocity_y: number; // Linear velocity in Y direction
  angular_velocity_z: number; // Angular velocity around Z axis
  accuracy?: number; // Positioning accuracy
}

export interface ControlMessage {
  throttle: number; // Throttle (0-1)
  speed: number; // Target speed (m/s)
  steering_target: number; // Target steering (-1 to 1)
  brake: number; // Brake (0-1)
  gear_location: number; // Gear position
  parking_brake: boolean; // Parking brake
  driving_mode: number; // Driving mode
  action: number; // Action type

  // Signal lights
  turn_signal: number; // Turn signal (0=off, 1=left, 2=right)
  high_beam: boolean; // High beam
  low_beam: boolean; // Low beam
  horn: boolean; // Horn
  emergency_light: boolean; // Emergency light
}

export interface PerceptionMessage {
  obstacles?: Obstacle[]; // Obstacle list
  traffic_lights?: TrafficLight[]; // Traffic lights
  road_boundaries?: RoadBoundary[]; // Road boundaries
}

export interface PlanningMessage {
  trajectory?: TrajectoryPoint[]; // Planned trajectory
  target_speed: number; // Target speed
  target_lane: number; // Target lane
}

// === Auxiliary Data Types ===
export interface Obstacle {
  id: string;
  type: "vehicle" | "pedestrian" | "cyclist" | "static";
  position: Point3D;
  velocity: Vector3D;
  dimensions: Dimensions3D;
  confidence: number;
}

export interface TrafficLight {
  id: string;
  color: "red" | "yellow" | "green";
  position: Point3D;
  remaining_time?: number;
}

export interface RoadBoundary {
  points: Point3D[];
  type: "solid" | "dashed" | "double";
}

export interface TrajectoryPoint {
  position: Point3D;
  velocity: number;
  acceleration: number;
  timestamp: number;
}

export interface Point3D {
  x: number;
  y: number;
  z: number;
}

export interface Vector3D {
  x: number;
  y: number;
  z: number;
}

export interface Dimensions3D {
  length: number;
  width: number;
  height: number;
}

// === Server Event Types ===
export type ServerEvent =
  | "connection_established"
  | "subscription_started"
  | "subscription_stopped"
  | "data_channel_error"
  | "system_status_change"
  | "heartbeat";

// === Subscription Configuration ===
export interface SubscriptionConfig {
  channels: DataChannel[]; // Data channels to subscribe
  frequency?: number; // Data frequency (Hz)
  buffer_size?: number; // Buffer size
  priority?: "low" | "medium" | "high"; // Priority
  filters?: DataFilter[]; // Data filters
}

export interface DataFilter {
  channel: DataChannel;
  conditions: FilterCondition[];
}

export interface FilterCondition {
  field: string;
  operator: ">" | "<" | "=" | "!=" | ">=" | "<=";
  value: number | string | boolean;
}

// === Connection Configuration ===
export interface ConnectionConfig {
  url: string; // WebSocket server address
  reconnect?: boolean; // Auto-reconnect enabled
  reconnect_interval?: number; // Reconnect interval (ms)
  max_reconnect_attempts?: number; // Max reconnect attempts
  heartbeat_interval?: number; // Heartbeat interval (ms)
  request_timeout?: number; // Request timeout (ms)
}

// === Status Information ===
export interface SystemStatus {
  server_time: number; // Server time
  connections: number; // Number of connections
  subscriptions: SubscriptionInfo[]; // Active subscriptions
  system_health: "healthy" | "warning" | "error"; // System health status
  data_channels: ChannelStatus[]; // Data channel status
}

export interface SubscriptionInfo {
  id: string;
  channels: DataChannel[];
  created_at: number;
  last_activity: number;
  message_count: number;
}

export interface ChannelStatus {
  channel: DataChannel;
  status: "active" | "inactive" | "error";
  message_rate: number; // Message rate
  last_message_time: number; // Last message time
  error_count: number; // Error count
}

// === WebSocket Service Interface ===
export interface WebSocketServiceInterface {
  // Connection management
  connect(config: ConnectionConfig): Promise<void>;
  disconnect(): Promise<void>;
  isConnected(): boolean;
  getConnectionStatus(): ConnectionStatus;

  // Subscription management
  subscribe(config: SubscriptionConfig): Promise<string>; // Returns subscription ID
  unsubscribe(subscriptionId: string): Promise<void>;
  unsubscribeAll(): Promise<void>;

  // Message sending
  sendControlCommand(command: ControlMessage): Promise<void>;
  sendRequest(action: ClientAction, data?: unknown): Promise<unknown>;

  // Event listeners
  onMessage(channel: DataChannel, handler: (data: VehicleData) => void): void;
  onEvent(event: ServerEvent, handler: (data: unknown) => void): void;
  onStatusChange(handler: (status: ConnectionStatus) => void): void;
  onError(handler: (error: ErrorMessage) => void): void;

  // Status queries
  getStatus(): Promise<SystemStatus>;
  getSubscriptions(): string[];

  // Configuration management
  configure(config: Partial<ConnectionConfig>): void;
}

// === Error Code Definitions ===
export const ErrorCodes = {
  CONNECTION_FAILED: "CONNECTION_FAILED",
  AUTHENTICATION_FAILED: "AUTHENTICATION_FAILED",
  SUBSCRIPTION_FAILED: "SUBSCRIPTION_FAILED",
  INVALID_MESSAGE: "INVALID_MESSAGE",
  CHANNEL_NOT_AVAILABLE: "CHANNEL_NOT_AVAILABLE",
  RATE_LIMIT_EXCEEDED: "RATE_LIMIT_EXCEEDED",
  SYSTEM_OVERLOAD: "SYSTEM_OVERLOAD",
  UNKNOWN_ERROR: "UNKNOWN_ERROR",
} as const;

export type ErrorCode = (typeof ErrorCodes)[keyof typeof ErrorCodes];

// === Protocol Constants ===
export const Protocol = {
  VERSION: "2.0.0",
  DEFAULT_HEARTBEAT_INTERVAL: 30000, // 30 seconds
  DEFAULT_REQUEST_TIMEOUT: 5000, // 5 seconds
  DEFAULT_RECONNECT_INTERVAL: 3000, // 3 seconds
  MAX_RECONNECT_ATTEMPTS: 5,
  DEFAULT_BUFFER_SIZE: 1000,
} as const;
