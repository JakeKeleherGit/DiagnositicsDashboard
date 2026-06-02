import random
import time

from PyQt6.QtCore import QThread, pyqtSignal

from simulation.sensors import SensorModel, SensorSnapshot
from simulation.state_machine import DeviceState, DeviceStateMachine
from simulation.assay import phase_for_elapsed
from simulation.qc import QcEngine

# define the simulator thread and its emitted signals
class DeviceSimulator(QThread):
    sensor_updated = pyqtSignal(object)
    status_updated = pyqtSignal(str)
    log_updated = pyqtSignal(str)
    alert_updated = pyqtSignal(str, str)

    # initialize the thread with _active = False, a state machine, and a sensor model
    def __init__(self) -> None:
        super().__init__()
        self._active = False
        self._state_machine = DeviceStateMachine()
        self._sensors = SensorModel()
        self._qc_engine = QcEngine()

    # the threaded loop
    # marks active, records start time, emits INITIALIZING
    # then every second computes a new snapshot, emits it, checks alerts, and sleeps
    def run(self) -> None:
        self._active = True
        started_at = time.monotonic()

        self._set_state(DeviceState.INITIALIZING)
        self.log_updated.emit("Startup self-test started.")

        while self._active:
            elapsed = int(time.monotonic() - started_at)
            snapshot = self._next_snapshot(elapsed)

            self.sensor_updated.emit(snapshot)

            qc_summary = self._qc_engine.evaluate(snapshot)

            #iif any rule fails, show a warning in the dashboard
            if not qc_summary.passed:
                failed = ", ".join(result.name for result in qc_summary.failed_results)
                self.alert_updated.emit("warning", f"QC warning: {failed}")

            self._check_alerts(snapshot)
            time.sleep(1)

        if self._state_machine.state not in {DeviceState.COMPLETE, DeviceState.ERROR}:
            self._set_state(DeviceState.STOPPED)
            self.log_updated.emit("Device stopped by operator.")

    def stop(self) -> None:
        self._active = False

    # fake analzyer lifecycle because we are not hooked up to anything
    def _next_snapshot(self, elapsed: int) -> SensorSnapshot:
        # figure out which assay phase we are currently in
        phase = phase_for_elapsed(elapsed)

        if elapsed < 5:
            return self._sensors.update_warmup(elapsed, phase.value)

        if elapsed == 5:
            self._set_state(DeviceState.READY)
            self.log_updated.emit("Cartridge detected. Analyzer ready.")

        if elapsed < 8:
            return self._sensors.update_warmup(elapsed, phase.value)

        if elapsed == 8:
            self._set_state(DeviceState.RUNNING_TEST)
            self.log_updated.emit("Sample processing started.")

        if elapsed < 24:
            return self._sensors.update_run(elapsed, phase.value)

        if elapsed >= 24 and self._state_machine.state != DeviceState.COMPLETE:
            self._set_state(DeviceState.COMPLETE)
            self.log_updated.emit("Test complete. Result: NEGATIVE.")

        if elapsed >= 28:
            self._active = False

        return self._sensors.update_complete(elapsed, phase.value)

    # update the internal state and emir the new status to the UI
    def _set_state(self, state: DeviceState) -> None:
        self._state_machine.transition_to(state)
        self.status_updated.emit(state.value)

    # check for alert conditions: missing cartridge, overheating, voltage instability,
    # and occasional informational calibration messages
    def _check_alerts(self, snapshot: SensorSnapshot) -> None:
        if not snapshot.cartridge_loaded:
            self.alert_updated.emit("warning", "Cartridge missing.")
            return

        if snapshot.temperature_c >= 39.0:
            self.alert_updated.emit("critical", "Temperature exceeds operating range.")
            self._set_state(DeviceState.ERROR)
            self._active = False
            return

        if snapshot.voltage_v < 11.75 or snapshot.voltage_v > 12.25:
            self.alert_updated.emit("warning", "Voltage instability detected.")
            return

        if random.random() < 0.03:
            self.alert_updated.emit("info", "Sensor baseline adjusted.")
