[![UAV HIL Telemetry CI](https://github.com/qaengalex/uav-hil-telemetry-qa/actions/workflows/ci-tests.yml/badge.svg)](https://github.com/qaengalex/uav-hil-telemetry-qa/actions/workflows/ci-tests.yml)

# UAV Hardware-in-the-Loop (HIL) Telemetry QA Bench

Automated hardware and telemetry verification framework for embedded UAV systems based on **ESP32**, **BMP280** (I2C barometric sensor), and **Python (`pytest` + `pyserial`)**.

## Architecture
```text
+-------------------+       I2C        +-------------------+

|   BMP280 Sensor   | <--------------> |   ESP32 DevKit    |
| (Temp / Pressure) |  SDA:21 / SCL:22 |  (C++ Firmware)   |
+-------------------+                  +---------+---------+
                                                 |
                                        UART / USB (115200)
                                                 |
                                       +---------v---------+

                                       |  Ubuntu QA Host   |
                                       | pytest + pyserial |
                                       +-------------------+
```

## Hardware Setup (No-Solder Breadboard)
* **BMP280 `VCC`** -> **ESP32 `3V3`**
* **BMP280 `GND`** -> **ESP32 `GND`**
* **BMP280 `SCL`** -> **ESP32 `GPIO 22` (`D22`)**
* **BMP280 `SDA`** -> **ESP32 `GPIO 21` (`D21`)**

## Quick Start

### 1. Run Automated Hardware Tests (Physical Board)
```bash
source venv/bin/activate
pytest -v --port=/dev/ttyUSB0 --html=reports/report.html --self-contained-html
```

### 2. Run in Software Emulation Mode (Virtual Serial Port)
```bash
socat -d -d pty,raw,echo=0,link=/tmp/ttyV0 pty,raw,echo=0,link=/tmp/ttyV1 &
python3 utils/mock_drone.py /tmp/ttyV0 &
pytest -v --port=/tmp/ttyV1 --html=reports/report.html --self-contained-html
```
