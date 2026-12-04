# Import the temperature classification function
from simulator import get_machine_status


# Verify temperatures below 80 are NORMAL
def test_normal_temperature():
    assert get_machine_status(60) == "NORMAL"
    assert get_machine_status(79) == "NORMAL"


# Verify temperatures from 80 to 99 are WARNING
def test_warning_temperature():
    assert get_machine_status(80) == "WARNING"
    assert get_machine_status(99) == "WARNING"


# Verify temperatures of 100 or higher are CRITICAL
def test_critical_temperature():
    assert get_machine_status(100) == "CRITICAL"
    assert get_machine_status(110) == "CRITICAL"
