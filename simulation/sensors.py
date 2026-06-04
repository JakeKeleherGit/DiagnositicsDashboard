from dataclasses import dataclass
import random

# define Sensor Snapshot, an immutable packet of sensor data sent from simulator to UI
@dataclass(frozen=True)
class SensorSnapshot:
    temperature_c: float
    pressure_psi: float
    voltage_v: float
    current_ma: float
    cartridge_loaded: bool
    elapsed_seconds: int

    # this tells the UI which assay the analyzer is currently in
    assay_phase: str = "IDLE"

# initialize realistic baseline sensor values
class SensorModel:
    def __init__(self) -> None:
        self.temperature_c = 25.0
        self.pressure_psi = 0.0
        self.voltage_v = 12.0
        self.current_ma = 120.0
        self.cartridge_loaded = True

    def update_idle(self, elapsed_seconds: int, assay_phase: str = "IDLE") -> SensorSnapshot:
        self.temperature_c = self._move_toward(self.temperature_c, 25.0, 0.12)
        self.pressure_psi = self._move_toward(self.pressure_psi, 0.1, 0.08)
        self.current_ma = self._move_toward(self.current_ma, 125.0, 2.0)
        return self._snapshot(elapsed_seconds, assay_phase)

    def update_warmup(self, elapsed_seconds: int, assay_phase: str = "WARMUP") -> SensorSnapshot:
        self.temperature_c = self._move_toward(self.temperature_c, 37.0, 2.4)
        self.pressure_psi = self._move_toward(self.pressure_psi, 0.8, 0.12)
        self.current_ma = self._move_toward(self.current_ma, 180.0, 4.0)
        return self._snapshot(elapsed_seconds, assay_phase)

    def update_run(self, elapsed_seconds: int, assay_phase: str = "RUNNING") -> SensorSnapshot:
        self.temperature_c = self._move_toward(self.temperature_c, 37.2, 0.22)
        self.pressure_psi = self._move_toward(self.pressure_psi, 1.45, 0.16)
        self.current_ma = self._move_toward(self.current_ma, 235.0, 5.0)
        return self._snapshot(elapsed_seconds, assay_phase)

    def update_complete(self, elapsed_seconds: int, assay_phase: str = "COMPLETE") -> SensorSnapshot:
        self.temperature_c = self._move_toward(self.temperature_c, 33.0, 0.2)
        self.pressure_psi = self._move_toward(self.pressure_psi, 0.35, 0.12)
        self.current_ma = self._move_toward(self.current_ma, 145.0, 3.0)
        return self._snapshot(elapsed_seconds, assay_phase)

    # adds random values so the dashboard feels alive
    def _snapshot(self, elapsed_seconds: int, assay_phase: str = "IDLE") -> SensorSnapshot:
        # add a tiny amount of random noise so the readings look realistic
        self.voltage_v = 12.0 + random.uniform(-0.08, 0.08)

        return SensorSnapshot(
            temperature_c=round(self.temperature_c + random.uniform(-0.08, 0.08), 2),
            pressure_psi=round(max(0.0, self.pressure_psi + random.uniform(-0.03, 0.03)), 2),
            voltage_v=round(self.voltage_v, 2),
            current_ma=round(max(0.0, self.current_ma + random.uniform(-3.0, 3.0)), 1),
            cartridge_loaded=self.cartridge_loaded,
            elapsed_seconds=elapsed_seconds,

            # store the current assay phase inside the snapshot
            assay_phase=assay_phase,
        )

    # adds a move_towad which gradually moves a sensor value toward a target without jumping instantly
    @staticmethod
    def _move_toward(current: float, target: float, max_delta: float) -> float:
        delta = target - current
        if abs(delta) <= max_delta:
            return target
        return current + max_delta if delta > 0 else current - max_delta
