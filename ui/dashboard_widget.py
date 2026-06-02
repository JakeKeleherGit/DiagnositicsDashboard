from PyQt6.QtCore import Qt, QTime, QTimer, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from simulation.sensors import SensorSnapshot
from ui.graph_widget import GraphWidget


class MetricCard(QFrame):
    def __init__(self, title: str, value: str) -> None:
        super().__init__()
        self.setObjectName("metricCard")

        layout = QVBoxLayout(self)
        layout.setSpacing(6)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("metricTitle")

        self.value_label = QLabel(value)
        self.value_label.setObjectName("metricValue")

        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)

    def set_value(self, value: str) -> None:
        self.value_label.setText(value)


class DashboardWidget(QWidget):
    start_requested = pyqtSignal()
    stop_requested = pyqtSignal()
    insert_cartridge_requested = pyqtSignal()
    eject_cartridge_requested = pyqtSignal()

    def __init__(self) -> None:
        super().__init__()
        self._build_ui()
        self._start_clock()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(14)

        header = QHBoxLayout()
        title_block = QVBoxLayout()

        self.title_label = QLabel("QD-200 Analyzer")
        self.title_label.setObjectName("appTitle")
        self.subtitle_label = QLabel("Simulated diagnostic device dashboard")
        self.subtitle_label.setObjectName("subtitle")

        title_block.addWidget(self.title_label)
        title_block.addWidget(self.subtitle_label)

        self.clock_label = QLabel("--:--:--")
        self.clock_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.clock_label.setObjectName("clockLabel")

        header.addLayout(title_block)
        header.addStretch()
        header.addWidget(self.clock_label)

        root.addLayout(header)

        content = QGridLayout()
        content.setSpacing(14)

        self.status_card = MetricCard("Device Status", "IDLE")
        self.temperature_card = MetricCard("Temperature", "-- C")
        self.pressure_card = MetricCard("Pressure", "-- PSI")
        self.voltage_card = MetricCard("Voltage", "-- V")
        self.current_card = MetricCard("Current", "-- mA")
        self.cartridge_card = MetricCard("Cartridge", "Loaded")
        # Shows the current phase of the simulated diagnostic assay.
        self.assay_phase_card = MetricCard("Assay Phase", "IDLE")

        metrics = QGridLayout()
        metrics.setSpacing(10)
        for index, card in enumerate(
            [
                self.status_card,
                self.temperature_card,
                self.pressure_card,
                self.voltage_card,
                self.current_card,
                self.cartridge_card,
                self.assay_phase_card,
            ]
        ):
            metrics.addWidget(card, index // 2, index % 2)

        device_panel = QGroupBox("Instrument")
        device_panel.setLayout(metrics)

        controls = QHBoxLayout()
        self.start_button = QPushButton("Start")
        self.start_button.setObjectName("startButton")
        self.stop_button = QPushButton("Stop")
        self.stop_button.setObjectName("stopButton")
        self.stop_button.setEnabled(False)

        controls.addWidget(self.start_button)
        controls.addWidget(self.stop_button)
        self.start_button.clicked.connect(self.start_requested.emit)
        self.stop_button.clicked.connect(self.stop_requested.emit)

        cartridge_controls = QHBoxLayout()

        self.insert_cartridge_button = QPushButton("Insert Cartridge")
        self.eject_cartridge_button = QPushButton("Eject Cartridge")

        cartridge_controls.addWidget(self.insert_cartridge_button)
        cartridge_controls.addWidget(self.eject_cartridge_button)

        self.insert_cartridge_button.clicked.connect(self.insert_cartridge_requested.emit)
        self.eject_cartridge_button.clicked.connect(self.eject_cartridge_requested.emit)

        left_panel = QVBoxLayout()
        left_panel.addWidget(device_panel)
        left_panel.addLayout(controls)
        left_panel.addLayout(cartridge_controls)

        self.alert_label = QLabel("No active alerts")
        self.alert_label.setObjectName("alertInfo")
        self.alert_label.setWordWrap(True)
        left_panel.addWidget(self.alert_label)
        left_panel.addStretch()

        left_widget = QWidget()
        left_widget.setLayout(left_panel)

        self.graph = GraphWidget()
        graph_panel = QGroupBox("Live Sensors")
        graph_layout = QVBoxLayout(graph_panel)
        graph_layout.addWidget(self.graph)

        self.log_console = QTextEdit()
        self.log_console.setReadOnly(True)
        self.log_console.setObjectName("logConsole")

        log_panel = QGroupBox("System Log")
        log_layout = QVBoxLayout(log_panel)
        log_layout.addWidget(self.log_console)

        content.addWidget(left_widget, 0, 0)
        content.addWidget(graph_panel, 0, 1)
        content.addWidget(log_panel, 1, 0, 1, 2)
        content.setColumnStretch(0, 1)
        content.setColumnStretch(1, 2)
        content.setRowStretch(0, 3)
        content.setRowStretch(1, 2)

        root.addLayout(content)

    def _start_clock(self) -> None:
        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self._update_clock)
        self.clock_timer.start(1000)
        self._update_clock()

    def _update_clock(self) -> None:
        self.clock_label.setText(QTime.currentTime().toString("h:mm:ss AP"))

    def update_status(self, status: str) -> None:
        self.status_card.set_value(status)
        self.start_button.setEnabled(status in {"IDLE", "READY", "COMPLETE", "STOPPED", "ERROR"})
        self.stop_button.setEnabled(status not in {"IDLE", "COMPLETE", "STOPPED", "ERROR"})

    def update_snapshot(self, snapshot: SensorSnapshot) -> None:
        self.assay_phase_card.set_value(snapshot.assay_phase)
        self.temperature_card.set_value(f"{snapshot.temperature_c:.2f} C")
        self.pressure_card.set_value(f"{snapshot.pressure_psi:.2f} PSI")
        self.voltage_card.set_value(f"{snapshot.voltage_v:.2f} V")
        self.current_card.set_value(f"{snapshot.current_ma:.1f} mA")
        self.cartridge_card.set_value("Loaded" if snapshot.cartridge_loaded else "Missing")
        self.graph.update_snapshot(snapshot)
        

    def update_cartridge_status(self, loaded:bool) -> None:
        self.cartridge_card.set_value("Loaded" if loaded else "Missing")
        self.start_button.setEnabled(loaded)
        self.insert_cartridge_button.setEnabled(not loaded)
        self.eject_cartridge_button.setEnabled(loaded)

    def update_alert(self, level: str, message: str) -> None:
        self.alert_label.setText(message)
        self.alert_label.setObjectName(f"alert{level.title()}")
        self.alert_label.style().unpolish(self.alert_label)
        self.alert_label.style().polish(self.alert_label)

    def append_log(self, message: str) -> None:
        self.log_console.append(message)
