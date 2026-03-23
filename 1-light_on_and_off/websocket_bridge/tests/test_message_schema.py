import pytest
import time

from websocket_bridge.message_schema import (
    PROTOCOL_VERSION,
    BaseMessage,
    ClientRequest,
    ResponseMessage,
    DataMessage,
    ErrorMessage,
    EventMessage,
    Point3D,
    Vector3D,
    Dimensions3D,
    ChassisData,
    LocalizationData,
    ControlData,
    Obstacle,
    TrafficLight,
    RoadBoundary,
    PerceptionData,
    TrajectoryPoint,
    PlanningData,
    VehicleData,
    FilterCondition,
    DataFilter,
    SubscriptionConfig,
    SubscriptionInfo,
    ChannelStatus,
    SystemStatus,
)


class TestBaseMessage:
    """Test BaseMessage model"""

    def test_base_message_creation(self):
        """Test basic BaseMessage creation"""
        message = BaseMessage(id="test-id", timestamp=time.time())
        assert message.id == "test-id"
        assert message.version == PROTOCOL_VERSION

    def test_base_message_with_custom_version(self):
        """Test BaseMessage with custom version"""
        message = BaseMessage(id="test-id", timestamp=time.time(), version="1.0.0")
        assert message.version == "1.0.0"


class TestClientRequest:
    """Test ClientRequest model"""

    def test_connect_request(self):
        """Test connect request creation"""
        request = ClientRequest(
            id="req-1",
            timestamp=time.time(),
            action="connect",
            data={"client_id": "test-client"},
        )
        assert request.type == "request"
        assert request.action == "connect"
        assert request.data["client_id"] == "test-client"

    def test_subscribe_request(self):
        """Test subscribe request creation"""
        request = ClientRequest(
            id="req-2",
            timestamp=time.time(),
            action="subscribe",
            data={"channels": ["chassis", "localization"], "frequency": 10},
        )
        assert request.action == "subscribe"
        assert "chassis" in request.data["channels"]

    def test_send_control_request(self):
        """Test send control request creation"""
        request = ClientRequest(
            id="req-3",
            timestamp=time.time(),
            action="send_control",
            data={"throttle": 0.5, "brake": 0.0, "steering_target": 0.1},
        )
        assert request.action == "send_control"
        assert request.data["throttle"] == 0.5

    def test_ping_request(self):
        """Test ping request creation"""
        request = ClientRequest(id="req-4", timestamp=time.time(), action="ping")
        assert request.action == "ping"
        assert request.data is None

    def test_invalid_action(self):
        """Test invalid action raises validation error"""
        with pytest.raises(ValueError):
            ClientRequest(id="req-5", timestamp=time.time(), action="invalid_action")


class TestServerResponse:
    """Test ServerResponse models"""

    def test_response_message_success(self):
        """Test successful response message"""
        response = ResponseMessage(
            id="resp-1",
            timestamp=time.time(),
            request_id="req-1",
            success=True,
            data={"result": "connected"},
        )
        assert response.type == "response"
        assert response.success is True
        assert response.data["result"] == "connected"

    def test_response_message_error(self):
        """Test error response message"""
        response = ResponseMessage(
            id="resp-2",
            timestamp=time.time(),
            request_id="req-2",
            success=False,
            error="Connection failed",
        )
        assert response.success is False
        assert response.error == "Connection failed"

    def test_error_message(self):
        """Test ErrorMessage creation"""
        error = ErrorMessage(
            id="err-1",
            timestamp=time.time(),
            request_id="req-1",
            code="CONN_FAILED",
            message="Connection to CAN service failed",
            details={"retry_after": 5},
        )
        assert error.type == "error"
        assert error.code == "CONN_FAILED"
        assert error.details["retry_after"] == 5

    def test_event_message(self):
        """Test EventMessage creation"""
        event = EventMessage(
            id="evt-1",
            timestamp=time.time(),
            event="connection_established",
            data={"client_id": "test-client"},
        )
        assert event.type == "event"
        assert event.event == "connection_established"


class TestGeometricTypes:
    """Test geometric data types"""

    def test_point3d(self):
        """Test Point3D creation"""
        point = Point3D(x=1.0, y=2.5, z=-0.5)
        assert point.x == 1.0
        assert point.y == 2.5
        assert point.z == -0.5

    def test_vector3d(self):
        """Test Vector3D creation"""
        vector = Vector3D(x=0.5, y=1.0, z=0.0)
        assert vector.x == 0.5
        assert vector.y == 1.0
        assert vector.z == 0.0

    def test_dimensions3d(self):
        """Test Dimensions3D creation"""
        dims = Dimensions3D(length=4.5, width=2.0, height=1.5)
        assert dims.length == 4.5
        assert dims.width == 2.0
        assert dims.height == 1.5


class TestVehicleDataTypes:
    """Test vehicle data types"""

    def test_chassis_data(self):
        """Test ChassisData creation"""
        chassis = ChassisData(
            speed_mps=15.5,
            steering_percentage=10.0,
            gear_location=3,
            throttle_percentage=50.0,
            brake_percentage=0.0,
            engine_rpm=2500.0,
            fuel_level=75.5,
        )
        assert chassis.speed_mps == 15.5
        assert chassis.steering_percentage == 10.0
        assert chassis.gear_location == 3
        assert chassis.engine_rpm == 2500.0

    def test_localization_data(self):
        """Test LocalizationData creation"""
        localization = LocalizationData(
            position_x=100.0,
            position_y=200.0,
            position_z=0.5,
            heading=1.57,
            linear_velocity_x=10.0,
            linear_velocity_y=0.0,
            angular_velocity_z=0.1,
            accuracy=0.95,
        )
        assert localization.position_x == 100.0
        assert localization.heading == 1.57
        assert localization.accuracy == 0.95

    def test_control_data(self):
        """Test ControlData creation"""
        control = ControlData(
            throttle=0.5,
            speed=15.0,
            steering_target=0.1,
            brake=0.0,
            gear_location=3,
            parking_brake=False,
            driving_mode=1,
            action=0,
            turn_signal=0,
            high_beam=False,
            low_beam=True,
            horn=False,
            emergency_light=False,
        )
        assert control.throttle == 0.5
        assert control.speed == 15.0
        assert control.parking_brake is False
        assert control.low_beam is True

    def test_obstacle(self):
        """Test Obstacle creation"""
        obstacle = Obstacle(
            id="obs-1",
            type="vehicle",
            position=Point3D(x=50.0, y=10.0, z=0.0),
            velocity=Vector3D(x=5.0, y=0.0, z=0.0),
            dimensions=Dimensions3D(length=4.0, width=2.0, height=1.5),
            confidence=0.95,
        )
        assert obstacle.id == "obs-1"
        assert obstacle.type == "vehicle"
        assert obstacle.confidence == 0.95

    def test_traffic_light(self):
        """Test TrafficLight creation"""
        traffic_light = TrafficLight(
            id="tl-1",
            color="green",
            position=Point3D(x=100.0, y=50.0, z=5.0),
            remaining_time=15.5,
        )
        assert traffic_light.id == "tl-1"
        assert traffic_light.color == "green"
        assert traffic_light.remaining_time == 15.5

    def test_road_boundary(self):
        """Test RoadBoundary creation"""
        boundary = RoadBoundary(
            points=[
                Point3D(x=0.0, y=0.0, z=0.0),
                Point3D(x=10.0, y=0.0, z=0.0),
                Point3D(x=20.0, y=5.0, z=0.0),
            ],
            type="solid",
        )
        assert len(boundary.points) == 3
        assert boundary.type == "solid"

    def test_trajectory_point(self):
        """Test TrajectoryPoint creation"""
        traj_point = TrajectoryPoint(
            position=Point3D(x=10.0, y=5.0, z=0.0),
            velocity=15.0,
            acceleration=0.5,
            timestamp=time.time(),
        )
        assert traj_point.velocity == 15.0
        assert traj_point.acceleration == 0.5


class TestComplexDataTypes:
    """Test complex data aggregation types"""

    def test_perception_data(self):
        """Test PerceptionData creation"""
        perception = PerceptionData(
            obstacles=[
                Obstacle(
                    id="obs-1",
                    type="vehicle",
                    position=Point3D(x=50.0, y=10.0, z=0.0),
                    velocity=Vector3D(x=5.0, y=0.0, z=0.0),
                    dimensions=Dimensions3D(length=4.0, width=2.0, height=1.5),
                    confidence=0.95,
                )
            ],
            traffic_lights=[
                TrafficLight(
                    id="tl-1", color="green", position=Point3D(x=100.0, y=50.0, z=5.0)
                )
            ],
        )
        assert len(perception.obstacles) == 1
        assert len(perception.traffic_lights) == 1
        assert perception.obstacles[0].id == "obs-1"

    def test_planning_data(self):
        """Test PlanningData creation"""
        planning = PlanningData(
            trajectory=[
                TrajectoryPoint(
                    position=Point3D(x=10.0, y=5.0, z=0.0),
                    velocity=15.0,
                    acceleration=0.5,
                    timestamp=time.time(),
                )
            ],
            target_speed=20.0,
            target_lane=1,
        )
        assert len(planning.trajectory) == 1
        assert planning.target_speed == 20.0
        assert planning.target_lane == 1

    def test_vehicle_data(self):
        """Test VehicleData creation"""
        vehicle_data = VehicleData(
            chassis=ChassisData(
                speed_mps=15.5,
                steering_percentage=10.0,
                gear_location=3,
                throttle_percentage=50.0,
                brake_percentage=0.0,
            ),
            localization=LocalizationData(
                position_x=100.0,
                position_y=200.0,
                position_z=0.5,
                heading=1.57,
                linear_velocity_x=10.0,
                linear_velocity_y=0.0,
                angular_velocity_z=0.1,
            ),
        )
        assert vehicle_data.chassis.speed_mps == 15.5
        assert vehicle_data.localization.position_x == 100.0

    def test_data_message_with_vehicle_data(self):
        """Test DataMessage with VehicleData"""
        vehicle_data = VehicleData(
            chassis=ChassisData(
                speed_mps=15.5,
                steering_percentage=10.0,
                gear_location=3,
                throttle_percentage=50.0,
                brake_percentage=0.0,
            )
        )

        data_msg = DataMessage(
            id="data-1", timestamp=time.time(), channel="chassis", data=vehicle_data
        )
        assert data_msg.type == "data"
        assert data_msg.channel == "chassis"
        assert data_msg.data.chassis.speed_mps == 15.5


class TestSubscriptionAndFiltering:
    """Test subscription configuration and filtering"""

    def test_filter_condition(self):
        """Test FilterCondition creation"""
        condition = FilterCondition(field="speed_mps", operator=">", value=10.0)
        assert condition.field == "speed_mps"
        assert condition.operator == ">"
        assert condition.value == 10.0

    def test_data_filter(self):
        """Test DataFilter creation"""
        data_filter = DataFilter(
            channel="chassis",
            conditions=[
                FilterCondition(field="speed_mps", operator=">", value=5.0),
                FilterCondition(field="gear_location", operator="=", value=3),
            ],
        )
        assert data_filter.channel == "chassis"
        assert len(data_filter.conditions) == 2

    def test_subscription_config(self):
        """Test SubscriptionConfig creation"""
        config = SubscriptionConfig(
            subscription_id="sub-1",
            channels=["chassis", "localization"],
            frequency=10,
            buffer_size=100,
            priority="high",
            filters=[
                DataFilter(
                    channel="chassis",
                    conditions=[
                        FilterCondition(field="speed_mps", operator=">", value=0.0)
                    ],
                )
            ],
        )
        assert config.subscription_id == "sub-1"
        assert len(config.channels) == 2
        assert config.frequency == 10
        assert config.priority == "high"
        assert len(config.filters) == 1


class TestStatusTypes:
    """Test status and monitoring types"""

    def test_subscription_info(self):
        """Test SubscriptionInfo creation"""
        info = SubscriptionInfo(
            id="sub-1",
            channels=["chassis", "localization"],
            created_at=time.time(),
            last_activity=time.time(),
            message_count=150,
        )
        assert info.id == "sub-1"
        assert len(info.channels) == 2
        assert info.message_count == 150

    def test_channel_status(self):
        """Test ChannelStatus creation"""
        status = ChannelStatus(
            channel="chassis",
            status="active",
            message_rate=10.5,
            last_message_time=time.time(),
            error_count=0,
        )
        assert status.channel == "chassis"
        assert status.status == "active"
        assert status.message_rate == 10.5
        assert status.error_count == 0

    def test_system_status(self):
        """Test SystemStatus creation"""
        system_status = SystemStatus(
            server_time=time.time(),
            connections=5,
            subscriptions=[
                SubscriptionInfo(
                    id="sub-1",
                    channels=["chassis"],
                    created_at=time.time(),
                    last_activity=time.time(),
                    message_count=100,
                )
            ],
            system_health="healthy",
            data_channels=[
                ChannelStatus(
                    channel="chassis",
                    status="active",
                    message_rate=10.0,
                    last_message_time=time.time(),
                    error_count=0,
                )
            ],
        )
        assert system_status.connections == 5
        assert system_status.system_health == "healthy"
        assert len(system_status.subscriptions) == 1
        assert len(system_status.data_channels) == 1


class TestModelValidation:
    """Test model validation and error handling"""

    def test_invalid_channel_type(self):
        """Test invalid channel type in DataMessage"""
        with pytest.raises(ValueError):
            DataMessage(
                id="data-1",
                timestamp=time.time(),
                channel="invalid_channel",
                data=VehicleData(),
            )

    def test_invalid_event_type(self):
        """Test invalid event type in EventMessage"""
        with pytest.raises(ValueError):
            EventMessage(id="evt-1", timestamp=time.time(), event="invalid_event")

    def test_invalid_obstacle_type(self):
        """Test invalid obstacle type"""
        with pytest.raises(ValueError):
            Obstacle(
                id="obs-1",
                type="invalid_type",
                position=Point3D(x=0.0, y=0.0, z=0.0),
                velocity=Vector3D(x=0.0, y=0.0, z=0.0),
                dimensions=Dimensions3D(length=1.0, width=1.0, height=1.0),
                confidence=0.5,
            )

    def test_invalid_filter_operator(self):
        """Test invalid filter operator"""
        with pytest.raises(ValueError):
            FilterCondition(field="speed", operator="invalid_op", value=10.0)


class TestSerialization:
    """Test model serialization and deserialization"""

    def test_client_request_serialization(self):
        """Test ClientRequest JSON serialization"""
        request = ClientRequest(
            id="req-1",
            timestamp=time.time(),
            action="connect",
            data={"client_id": "test"},
        )
        json_data = request.model_dump()
        assert json_data["type"] == "request"
        assert json_data["action"] == "connect"
        assert json_data["data"]["client_id"] == "test"

    def test_vehicle_data_serialization(self):
        """Test VehicleData JSON serialization"""
        vehicle_data = VehicleData(
            chassis=ChassisData(
                speed_mps=15.5,
                steering_percentage=10.0,
                gear_location=3,
                throttle_percentage=50.0,
                brake_percentage=0.0,
            )
        )
        json_data = vehicle_data.model_dump()
        assert json_data["chassis"]["speed_mps"] == 15.5
        assert json_data["chassis"]["gear_location"] == 3

    def test_model_reconstruction(self):
        """Test model reconstruction from JSON"""
        original = ClientRequest(
            id="req-1",
            timestamp=time.time(),
            action="subscribe",
            data={"channels": ["chassis"]},
        )
        json_data = original.model_dump()
        reconstructed = ClientRequest(**json_data)

        assert reconstructed.id == original.id
        assert reconstructed.action == original.action
        assert reconstructed.data == original.data
