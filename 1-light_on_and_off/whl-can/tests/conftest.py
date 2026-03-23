import sys
import time
import types

import pytest


# Install a stateful fake cyber package tree before tests import modules
def _install_fake_cyber():
    if "cyber.python.cyber_py3.cyber" in sys.modules:
        return sys.modules["cyber.python.cyber_py3.cyber"]

    cyber_pkg = types.ModuleType("cyber")
    python_pkg = types.ModuleType("cyber.python")
    cyber_py3_pkg = types.ModuleType("cyber.python.cyber_py3")
    fake_cyber_mod = types.ModuleType("cyber.python.cyber_py3.cyber")

    # mark as packages
    cyber_pkg.__path__ = []  # type: ignore[attr-defined]
    python_pkg.__path__ = []  # type: ignore[attr-defined]
    cyber_py3_pkg.__path__ = []  # type: ignore[attr-defined]

    class FakeWriter:
        def __init__(self, store):
            self._store = store

        def write(self, message):
            self._store.append(message)

    class FakeReader:
        def __init__(self):
            self._queue = []

        def push(self, message):
            self._queue.append(message)

        def read(self):
            if self._queue:
                return self._queue.pop(0)
            return None

    class _Node:
        def __init__(self, name):
            self._name = name
            self._writers = {}  # topic -> list[message]
            self._readers = {}  # topic -> FakeReader

        def create_writer(self, topic, message_type):
            store = self._writers.setdefault(topic, [])
            return FakeWriter(store)

        def create_reader(self, topic, message_type, callback=None):
            reader = self._readers.get(topic)
            if reader is None:
                reader = FakeReader()
                self._readers[topic] = reader
            return reader

    # attach API and state helpers
    fake_cyber_mod.Node = _Node
    fake_cyber_mod._inited_count = 0
    fake_cyber_mod._shutdown_count = 0

    def _init():
        fake_cyber_mod._inited_count += 1
        return None

    def _shutdown():
        fake_cyber_mod._shutdown_count += 1
        return None

    def _publish_to(node: _Node, topic, message):
        reader = node._readers.get(topic)
        if reader is not None and hasattr(reader, "push"):
            reader.push(message)

    fake_cyber_mod.init = _init
    fake_cyber_mod.shutdown = _shutdown
    fake_cyber_mod._publish_to_reader = _publish_to

    # attach and register
    cyber_py3_pkg.cyber = fake_cyber_mod  # type: ignore[attr-defined]
    sys.modules["cyber"] = cyber_pkg
    sys.modules["cyber.python"] = python_pkg
    sys.modules["cyber.python.cyber_py3"] = cyber_py3_pkg
    sys.modules["cyber.python.cyber_py3.cyber"] = fake_cyber_mod

    return fake_cyber_mod


# Install once at import time so modules imported during collection see the fake
FAKE_CYBER = _install_fake_cyber()


class _Header:
    def __init__(self):
        self.timestamp_sec = time.time()
        self.module_name = "whl_can"
        self.sequence_num = 0


class _PadMsg:
    def __init__(self):
        self.driving_mode = 0
        self.action = 0


class _Signal:
    def __init__(self):
        self.turn_signal = 0
        self.high_beam = False
        self.low_beam = False
        self.horn = False
        self.emergency_light = False


class _ControlCommand:
    def __init__(self):
        self.header = _Header()
        self.throttle = 0.0
        self.speed = 0.0
        self.steering_target = 0.0
        self.gear_location = 0
        self.brake = 0.0
        self.parking_brake = False
        self.pad_msg = _PadMsg()
        self.signal = _Signal()


@pytest.fixture(autouse=True)
def mock_apollo_protos(monkeypatch):
    """Mock Apollo proto import helpers to return fake pb2 module."""
    fake_module = types.SimpleNamespace(ControlCommand=_ControlCommand)

    def _import_control_cmd():
        return fake_module

    def _import_vehicle_signal():
        # Not strictly needed for current tests, keep placeholder
        return types.SimpleNamespace()  # minimal non-None

    monkeypatch.setattr(
        "whl_can.config.apollo_config.import_control_cmd",
        _import_control_cmd,
        raising=True,
    )
    monkeypatch.setattr(
        "whl_can.config.apollo_config.import_vehicle_signal",
        _import_vehicle_signal,
        raising=True,
    )
    # Also for modules that import via package-level import
    monkeypatch.setenv("APOLLO_BAZEL_BIN", "/apollo/bazel-bin", prepend=False)


@pytest.fixture(autouse=True)
def mock_cyber(monkeypatch):
    """Expose the already-installed fake cyber and patch the module reference if needed."""
    fake_cyber_mod = FAKE_CYBER

    # Also patch attribute inside our module if it's already imported
    try:
        import whl_can.communication.cyber as cyber_mod

        monkeypatch.setattr(cyber_mod, "cyber", fake_cyber_mod, raising=False)
    except Exception:
        pass

    return fake_cyber_mod
