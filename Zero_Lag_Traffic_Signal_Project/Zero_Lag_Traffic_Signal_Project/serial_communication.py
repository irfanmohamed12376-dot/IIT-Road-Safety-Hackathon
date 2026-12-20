"""
USB serial link between Python and the Arduino Uno.

Protocol (ASCII, one command per line, terminated by '\\n'):

  Python -> Arduino          Arduino -> Python
  -----------------          -----------------
  PING                       PONG
  RED                        OK RED
  GREEN                      OK GREEN
  (any other text)           ERR UNKNOWN_COMMAND

Arduino also prints READY once after startup.

Only the commands in VALID_COMMANDS are ever written to the port. The link is
fail-safe: if the port is missing or a write fails, send() returns False and
the rest of the program keeps running (the Arduino watchdog then forces red).
"""

import time
from typing import Optional

import serial

import config

VALID_COMMANDS = ("PING", "RED", "GREEN")


def validate_command(command: str) -> str:
    """Return the command if it is in the protocol, otherwise raise ValueError."""
    if command not in VALID_COMMANDS:
        raise ValueError(f"Invalid serial command: {command!r}")
    return command


class ArduinoLink:
    def __init__(self, port: str = config.SERIAL_PORT, baud: int = config.SERIAL_BAUD_RATE):
        self._port = port
        self._baud = baud
        self._conn: Optional[serial.Serial] = None
        self.last_error: str = ""

    @property
    def connected(self) -> bool:
        return self._conn is not None and self._conn.is_open

    def connect(self) -> bool:
        """Open the port, wait for the Arduino reset, and confirm with PING/PONG."""
        self.close(send_red=False)
        try:
            self._conn = serial.Serial(self._port, self._baud, timeout=config.SERIAL_TIMEOUT_S)
        except (serial.SerialException, OSError) as exc:
            self._conn = None
            self.last_error = f"Could not open {self._port}: {exc}"
            return False

        time.sleep(config.SERIAL_RESET_DELAY_S)   # Uno resets on port open
        self._conn.reset_input_buffer()
        reply = self.request("PING")
        if reply != "PONG":
            self.last_error = f"No PONG from Arduino on {self._port} (got {reply!r})"
            self.close(send_red=False)
            return False
        self.last_error = ""
        return True

    def send(self, command: str) -> bool:
        """Send a validated command and return True only if the Arduino acknowledged it."""
        validate_command(command)
        if not self.connected:
            return False
        reply = self.request(command)
        expected = {"RED": "OK RED", "GREEN": "OK GREEN"}.get(command)
        if expected is None:
            return reply == "PONG"
        if reply != expected:
            self.last_error = f"Unexpected reply to {command}: {reply!r}"
            return False
        return True

    def request(self, command: str) -> str:
        """Write one command and read one reply line. Returns '' on timeout or error."""
        validate_command(command)
        try:
            self._conn.write((command + "\n").encode("ascii"))
            self._conn.flush()
            line = self._conn.readline().decode("ascii", errors="replace").strip()
            return line
        except (serial.SerialException, OSError, AttributeError) as exc:
            self.last_error = f"Serial error: {exc}"
            self._drop()
            return ""

    def close(self, send_red: bool = True) -> None:
        """Put the signal in red (if connected) and release the port."""
        if self.connected and send_red:
            try:
                self._conn.write(b"RED\n")
                self._conn.flush()
            except (serial.SerialException, OSError):
                pass
        self._drop()

    def _drop(self) -> None:
        if self._conn is not None:
            try:
                self._conn.close()
            except (serial.SerialException, OSError):
                pass
        self._conn = None
