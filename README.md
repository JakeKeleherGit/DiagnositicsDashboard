# QD-200 Diagnostic Dashboard

Simulated diagnostic device dashboard for a cartridge-based analyzer. The app is built as a PyQt6 desktop UI with a threaded device simulator, live sensor telemetry, state updates, alerts, graphing, and persistent logs.


# Remember to install dependencies
```bash
pip install -r requirements.txt
```

## Run for mac

```bash
source venv/bin/activate
python main.py
```

## Run for windows
```bash
py -m venv venv
venv\Scripts\activate
python main.py
```


## Current Features

- Responsive PyQt6 dashboard shell
- QD-200 analyzer state lifecycle
- Threaded simulator using Qt signals
- Live temperature, pressure, voltage, current, and cartridge telemetry
- Realtime pyqtgraph sensor chart
- Operator start/stop controls
- Alert banner and system log console
- Persistent log file at `assets/system.log`
- Serial protocol parser and queue-backed serial simulation stubs

## Project Structure

```text
communication/      protocol parsing and simulated serial transport
logging_system/     persistent application logging
simulation/         device state machine and sensor model
ui/                 main window, dashboard, and graph widgets
main.py             application entry point
```

## Next Build Targets

- Add manual cartridge load/eject controls
- Add fault injection toggles for overheating and voltage instability
- Export run logs to CSV
- Add settings persistence
- Add unit tests around state transitions and protocol parsing
