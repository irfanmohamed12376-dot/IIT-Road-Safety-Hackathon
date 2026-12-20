import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "Source_Code"))

import pytest
from serial_communication import validate_command, VALID_COMMANDS


@pytest.mark.parametrize("cmd", VALID_COMMANDS)
def test_protocol_commands_accepted(cmd):
    assert validate_command(cmd) == cmd


@pytest.mark.parametrize("bad", ["", "red", "GREEN ", "ON", "L", "RED\nRED"])
def test_invalid_commands_rejected(bad):
    with pytest.raises(ValueError):
        validate_command(bad)
