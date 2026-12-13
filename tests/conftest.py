import os, pytest, serial

def pytest_addoption(parser):
    parser.addoption("--port", action="store", default=os.getenv("UAV_PORT", "/dev/ttyUSB0"))
    parser.addoption("--baud", action="store", default=115200, type=int)

@pytest.fixture(scope="session")
def telemetry_port(request):
    ser = serial.Serial(request.config.getoption("--port"), baudrate=request.config.getoption("--baud"), timeout=2.0)
    ser.reset_input_buffer()
    yield ser
    ser.close()
