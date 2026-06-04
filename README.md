# QD-200 Diagnostic Dashboard

QD-200 Diagnostic Dashboard is a simulated desktop interface for a cartridge-based diagnostic analyzer. The project is built with PyQt6 and models a biotech-style instrument workflow with live telemetry, assay phases, QC monitoring, cartridge controls, alerts, graphing, and persistent system logs.

The goal of this project is to practice software patterns used in diagnostic instrumentation: device state management, sensor simulation, quality-control checks, operator-facing UI design, and structured communication parsing.

## Features

- PyQt6 desktop dashboard for a simulated diagnostic analyzer
- Threaded device simulator using Qt signals
- Device lifecycle states including idle, initializing, ready, running, complete, stopped, and error
- Biotech-style assay phase tracking
- Current assay phases:
  - Warmup
  - Cartridge check
  - Sample mix
  - Incubation
  - Optical read
  - Analysis
  - Complete
- Live telemetry for:
  - Temperature
  - Pressure
  - Voltage
  - Current
  - Cartridge status
- Realtime pyqtgraph sensor chart
- QC rules engine for checking instrument operating ranges
- QC warning alerts for failed sensor conditions
- Manual cartridge insert and eject controls
- Operator start and stop controls
- Alert banner for info, warning, and critical messages
- System log console inside the dashboard
- Persistent log file written to `assets/system.log`
- Basic serial protocol parser and simulated serial transport stubs

## Why This Project Matters

Diagnostic analyzers need to do more than display data. They must track instrument state, monitor sensor readings, detect invalid operating conditions, protect the user from unsafe actions, and keep a clear record of what happened during a run.

This project simulates those ideas in a smaller Python application. It is designed as a learning project for biotech, diagnostics, medical device software, and instrument control concepts.

## Project Structure

```text
communication/      protocol parsing and simulated serial transport
logging_system/     persistent application logging
simulation/         assay timeline, QC checks, sensors, and device state
ui/                 main window, dashboard layout, and graph widget
main.py             application entry point
requirements.txt    Python dependencies
```

## Key Modules

```text
simulation/assay.py
```

Defines the simulated assay phases and maps elapsed run time to the current phase.

```text
simulation/qc.py
```

Contains the QC engine that checks sensor readings against expected operating ranges.

```text
simulation/sensors.py
```

Generates simulated temperature, pressure, voltage, current, cartridge, and assay phase readings.

```text
simulation/device_simulator.py
```

Runs the simulated analyzer in a background thread and emits updates to the UI.

```text
ui/dashboard_widget.py
```

Builds the main dashboard layout, metric cards, controls, alert banner, and log console.

```text
ui/graph_widget.py
```

Displays live sensor data using pyqtgraph.

## Install

Create and activate a virtual environment, then install the dependencies.

### Windows

```bash
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### macOS / Linux

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

## Current Simulated Workflow

1. The operator loads a cartridge.
2. The operator starts the analyzer.
3. The simulator enters initialization and warmup.
4. The assay moves through cartridge check, sample mix, incubation, optical read, and analysis phases.
5. The dashboard updates live sensor metrics and graphs.
6. The QC engine checks sensor values during the run.
7. Alerts and system events are written to the on-screen log and persistent log file.
8. The run completes with a simulated result.

## Future Build Ideas

- Export run telemetry and QC results to CSV
- Add sample ID, operator ID, cartridge lot, and assay type fields
- Add cartridge expiration checks
- Add fault injection controls for overheating, pressure leaks, and voltage instability
- Add a run summary screen
- Add unit tests for QC rules, assay phases, state transitions, and protocol parsing
- Add a more realistic serial message format with checksums
- Add settings persistence for operator preferences
- Add separate service/debug mode for instrument diagnostics

## Skills Practiced

- Python application structure
- PyQt6 UI development
- Qt signals and threaded background work
- Sensor simulation
- State machines
- QC rule design
- Diagnostic workflow modeling
- Logging and traceability
- Basic communication protocol parsing

