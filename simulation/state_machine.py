from enum import Enum


class DeviceState(str, Enum):
    IDLE = "IDLE"
    INITIALIZING = "INITIALIZING"
    READY = "READY"
    RUNNING_TEST = "RUNNING_TEST"
    COMPLETE = "COMPLETE"
    ERROR = "ERROR"
    STOPPED = "STOPPED"


class DeviceStateMachine:
    def __init__(self) -> None:
        self.state = DeviceState.IDLE

    def transition_to(self, state: DeviceState) -> DeviceState:
        self.state = state
        return self.state

    def can_start(self) -> bool:
        return self.state in {
            DeviceState.IDLE,
            DeviceState.READY,
            DeviceState.COMPLETE,
            DeviceState.STOPPED,
        }
