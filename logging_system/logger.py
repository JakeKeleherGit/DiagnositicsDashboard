from datetime import datetime
from pathlib import Path

# writes persistent logs to assets/system.log
class AppLogger:
    def __init__(self, log_path: Path | None = None) -> None:
        self.log_path = log_path or Path("assets") / "system.log"
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def write(self, message: str) -> str:
        line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}"
        with self.log_path.open("a", encoding="utf-8") as handle:
            handle.write(f"{line}\n")
        return line
