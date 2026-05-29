from dataclasses import dataclass


@dataclass(frozen=True)
class ProtocolMessage:
    key: str
    value: str

# parses strings into structured messages
class ProtocolParser:
    @staticmethod
    def parse(line: str) -> ProtocolMessage:
        if ":" not in line:
            raise ValueError(f"Invalid protocol message: {line!r}")

        key, value = line.strip().split(":", 1)
        key = key.strip().upper()
        value = value.strip()

        if not key or not value:
            raise ValueError(f"Invalid protocol message: {line!r}")

        return ProtocolMessage(key=key, value=value)

    @staticmethod
    def encode(key: str, value: object) -> str:
        return f"{key.upper()}:{value}"
