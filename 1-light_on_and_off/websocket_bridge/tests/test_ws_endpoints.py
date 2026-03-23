import json
from typing import AsyncIterator, Optional

import anyio
import pytest
from fastapi.testclient import TestClient
from websocket_bridge.app import create_app


class DummyCanService:
    def __init__(self) -> None:
        self.started = False
        self.stopped = False
        self.sent_frames: list[tuple[int, list[int], bool, Optional[str]]] = []
        self.control_payloads: list[dict] = []
        self.control_ok: bool = True

    async def start(self) -> None:
        self.started = True

    async def stop(self) -> None:
        self.stopped = True

    async def send_frame(
        self,
        frame_id: int,
        data: list[int],
        extended: bool = False,
        channel: Optional[str] = None,
    ) -> None:
        self.sent_frames.append((frame_id, data, extended, channel))
        await anyio.sleep(0)

    async def send_control(self, control: dict) -> bool:
        self.control_payloads.append(control)
        await anyio.sleep(0)
        return self.control_ok

    async def frames(self) -> AsyncIterator[list[int]]:
        # Emit a couple of frames quickly so tests don't block
        for _ in range(2):
            await anyio.sleep(0)
            yield [1, 2, 3]
        # Then idle a bit
        while True:
            await anyio.sleep(0.05)


@pytest.fixture()
def patched_can_service(monkeypatch: pytest.MonkeyPatch) -> DummyCanService:
    dummy = DummyCanService()

    # Patch the CanService class at its defining module so any import path uses the dummy
    def _factory() -> DummyCanService:
        return dummy

    monkeypatch.setattr("websocket_bridge.can_service.CanService", _factory)  # type: ignore[arg-type]
    return dummy


@pytest.fixture()
def client(patched_can_service: DummyCanService) -> TestClient:  # noqa: ARG001
    application = create_app()
    return TestClient(application)


def test_ws_invalid_json_sends_error(client: TestClient) -> None:
    with client.websocket_connect("/ws") as ws:
        ws.send_text("{not-json}")
        r = ws.receive_json()
        assert r["type"] == "error"
        assert r["message"]


def test_ws_subscribe_and_unsubscribe_stream(client: TestClient) -> None:
    with client.websocket_connect("/ws") as ws:
        ws.send_text(
            json.dumps({"type": "subscribe", "request_id": "s1", "payload": {}})
        )
        r1 = ws.receive_json()
        assert r1["type"] == "ack"
        assert r1["request_id"] == "s1"

        # Receive at least one streamed CAN frame
        frame_msg = ws.receive_json()
        assert frame_msg["type"] == "can_frame"
        assert frame_msg["data"] == [1, 2, 3]

        # Now unsubscribe and expect ack (allow in-flight can_frame before ack)
        ws.send_text(
            json.dumps({"type": "unsubscribe", "request_id": "u1", "payload": {}})
        )
        for _ in range(5):
            r2 = ws.receive_json()
            if r2.get("type") == "ack":
                assert r2["payload"]["subscribed"] is False
                break
            assert r2["type"] == "can_frame"
        else:
            raise AssertionError("did not receive ack after unsubscribe")


def test_ws_send_can_ack_and_records_payload(
    client: TestClient, patched_can_service: DummyCanService
) -> None:
    with client.websocket_connect("/ws") as ws:
        payload = {"id": 123, "data": [10, 11], "extended": True, "channel": "ch0"}
        ws.send_text(
            json.dumps(
                {
                    "type": "send_can",
                    "request_id": "c1",
                    "payload": payload,
                }
            )
        )
        r = ws.receive_json()
        assert r["type"] == "ack"
        assert r["request_id"] == "c1"
        assert r["payload"]["sent"] is True

    # Verify DummyCanService captured the frame
    assert patched_can_service.sent_frames == [(123, [10, 11], True, "ch0")]


def test_ws_send_control_success_and_failure(
    client: TestClient, patched_can_service: DummyCanService
) -> None:
    with client.websocket_connect("/ws") as ws:
        # Success branch
        patched_can_service.control_ok = True
        ws.send_text(
            json.dumps(
                {
                    "type": "send_control",
                    "request_id": "k1",
                    "payload": {"speed": 3.5},
                }
            )
        )
        r1 = ws.receive_json()
        assert r1["type"] == "ack"
        assert r1["payload"]["sent"] is True

        # Failure branch
        patched_can_service.control_ok = False
        ws.send_text(
            json.dumps(
                {
                    "type": "send_control",
                    "request_id": "k2",
                    "payload": {"speed": 7.0},
                }
            )
        )
        r2 = ws.receive_json()
        assert r2["type"] == "ack"
        assert r2["payload"]["sent"] is False

    # Ensure control payloads recorded
    assert {"speed": 3.5} in patched_can_service.control_payloads
    assert {"speed": 7.0} in patched_can_service.control_payloads


def test_ws_get_status(client: TestClient) -> None:
    with client.websocket_connect("/ws") as ws:
        ws.send_text(
            json.dumps({"type": "get_status", "request_id": "g1", "payload": {}})
        )
        r = ws.receive_json()
        assert r["type"] == "ack"
        assert r["payload"]["can_running"] is True
