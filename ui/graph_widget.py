from collections import deque

import pyqtgraph as pg
from PyQt6.QtWidgets import QVBoxLayout, QWidget

from simulation.sensors import SensorSnapshot

# initialize the graph and circular buffers for time, temperature, and pressure
class GraphWidget(QWidget):
    def __init__(self, max_points: int = 90) -> None:
        super().__init__()
        self._max_points = max_points
        self._times = deque(maxlen=max_points)
        self._temperatures = deque(maxlen=max_points)
        self._pressures = deque(maxlen=max_points)

        self._build_ui()

    # builds the pyqtgraph plot, labels, and two colored curves.
    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        pg.setConfigOptions(antialias=True)
        self.plot = pg.PlotWidget()
        self.plot.setBackground("#111827")
        self.plot.showGrid(x=True, y=True, alpha=0.25)
        self.plot.setLabel("left", "Sensor Value")
        self.plot.setLabel("bottom", "Elapsed Time", units="s")
        self.plot.addLegend(offset=(12, 12))

        self.temperature_curve = self.plot.plot(
            pen=pg.mkPen("#f97316", width=2),
            name="Temperature C",
        )
        self.pressure_curve = self.plot.plot(
            pen=pg.mkPen("#38bdf8", width=2),
            name="Pressure PSI",
        )

        layout.addWidget(self.plot)

    # append the latest sensor values and redraw curves
    def update_snapshot(self, snapshot: SensorSnapshot) -> None:
        self._times.append(snapshot.elapsed_seconds)
        self._temperatures.append(snapshot.temperature_c)
        self._pressures.append(snapshot.pressure_psi)

        self.temperature_curve.setData(list(self._times), list(self._temperatures))
        self.pressure_curve.setData(list(self._times), list(self._pressures))
