from queue import Empty, Queue

from communication.protocol_parser import ProtocolMessage, ProtocolParser

# queue-bacled fake serial layer we can grow later into actual pyserial or loopback communication
class SimulatedSerialHandler:
    def __init__(self) -> None:
        self._rx_queue: Queue[str] = Queue()
        self._parser = ProtocolParser()

    def write(self, key: str, value: object) -> None:
        self._rx_queue.put(self._parser.encode(key, value))

    def read_message(self, timeout: float = 0.1) -> ProtocolMessage | None:
        try:
            line = self._rx_queue.get(timeout=timeout)
        except Empty:
            return None

        return self._parser.parse(line)
