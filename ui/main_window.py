from datetime import datetime

from PyQt6.QtWidgets import QMainWindow

from logging_system.logger import AppLogger
from simulation.device_simulator import DeviceSimulator
from ui.dashboard_widget import DashboardWidget


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("QD-200 Diagnostic Dashboard")
        self.resize(1120, 720)

        self.dashboard = DashboardWidget()
        self.setCentralWidget(self.dashboard)

        self.logger = AppLogger()
        self.simulator: DeviceSimulator | None = None
        self._connect_dashboard()
        self._apply_theme()
        self.dashboard.append_log(self._format_log("Dashboard initialized."))

    def _connect_dashboard(self) -> None:
        self.dashboard.start_requested.connect(self.start_device)
        self.dashboard.stop_requested.connect(self.stop_device)

    def start_device(self) -> None:
        if self.simulator and self.simulator.isRunning():
            return

        self.simulator = DeviceSimulator()
        self.simulator.sensor_updated.connect(self.dashboard.update_snapshot)
        self.simulator.status_updated.connect(self.dashboard.update_status)
        self.simulator.log_updated.connect(self._append_log)
        self.simulator.alert_updated.connect(self._handle_alert)
        self.simulator.start()

    def stop_device(self) -> None:
        if self.simulator and self.simulator.isRunning():
            self.simulator.stop()

    def closeEvent(self, event) -> None:
        if self.simulator and self.simulator.isRunning():
            self.simulator.stop()
            self.simulator.wait(1500)
        super().closeEvent(event)

    def _handle_alert(self, level: str, message: str) -> None:
        self.dashboard.update_alert(level, message)
        self._append_log(f"{level.upper()}: {message}")

    def _append_log(self, message: str) -> None:
        self.logger.write(message)
        self.dashboard.append_log(self._format_log(message))

    @staticmethod
    def _format_log(message: str) -> str:
        timestamp = datetime.now().strftime("%H:%M:%S")
        return f"[{timestamp}] {message}"

    def _apply_theme(self) -> None:
        self.setStyleSheet(
            """
            QMainWindow, QWidget {
                background: #0f172a;
                color: #e5e7eb;
                font-family: Arial;
                font-size: 14px;
            }

            QLabel#appTitle {
                font-size: 28px;
                font-weight: 700;
                color: #f8fafc;
            }

            QLabel#subtitle, QLabel#metricTitle {
                color: #94a3b8;
            }

            QLabel#clockLabel {
                color: #cbd5e1;
                font-size: 18px;
                font-weight: 600;
            }

            QGroupBox {
                border: 1px solid #334155;
                border-radius: 8px;
                margin-top: 10px;
                padding: 14px;
                font-weight: 700;
                color: #dbeafe;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
            }

            QFrame#metricCard {
                background: #111827;
                border: 1px solid #334155;
                border-radius: 8px;
                min-height: 78px;
            }

            QLabel#metricValue {
                color: #f8fafc;
                font-size: 24px;
                font-weight: 700;
            }

            QPushButton {
                border: 0;
                border-radius: 6px;
                padding: 12px 18px;
                font-weight: 700;
            }

            QPushButton#startButton {
                background: #2563eb;
                color: white;
            }

            QPushButton#stopButton {
                background: #be123c;
                color: white;
            }

            QPushButton:disabled {
                background: #334155;
                color: #94a3b8;
            }

            QLabel#alertInfo {
                background: #0f766e;
                border-radius: 8px;
                padding: 12px;
                color: #ecfeff;
                font-weight: 700;
            }

            QLabel#alertWarning {
                background: #a16207;
                border-radius: 8px;
                padding: 12px;
                color: #fffbeb;
                font-weight: 700;
            }

            QLabel#alertCritical {
                background: #991b1b;
                border-radius: 8px;
                padding: 12px;
                color: #fef2f2;
                font-weight: 700;
            }

            QTextEdit#logConsole {
                background: #020617;
                border: 1px solid #334155;
                border-radius: 8px;
                color: #d1d5db;
                font-family: Menlo;
                font-size: 13px;
                padding: 10px;
            }
            """
        )
