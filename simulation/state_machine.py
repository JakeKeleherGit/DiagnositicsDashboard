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
    # start the device in IDLE
    def __init__(self) -> None:
        self.state = DeviceState.IDLE

    # switch to a new state
    def transition_to(self, state: DeviceState) -> DeviceState:
        self.state = state
        return self.state

    # define which states are allowed to start from
    def can_start(self) -> bool:
        return self.state in {
            DeviceState.IDLE,
            DeviceState.READY,
            DeviceState.COMPLETE,
            DeviceState.STOPPED,
        }
