![tests](https://img.shields.io/badge/tests-6%20passed-brightgreen)

# UAV HIL Telemetry QA Framework

![Build Status]([suspicious link removed])
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Framework]([suspicious link removed])
![Hardware]([suspicious link removed])

Hardware-in-the-Loop (HIL) automated quality assurance framework for validating embedded UAV telemetry streams, barometric sensor readings, and protocol resilience over UART/I2C interfaces.

---

## 🏗️ Architecture Overview

```
 [ BMP280 Sensor ] --(I2C: SDA=21, SCL=22)--> [ ESP32 Microcontroller ]
                                                        |
                                            (UART @ 115200 baud)
                                                        |
                                                        v
                                       [ Host System / CI Environment ]
                                                        |
                                         (pytest + pyserial / mock_drone)
```

---

## 🚀 Key Features & Test Suite

- **Telemetry Protocol Parsing**: JSON schema verification and timestamp/sequence validation.
- **Sensor Data Bounds Checking**: Barometric pressure (300-1100 hPa) & temperature (-40 to +85°C) limits.
- **Negative Test Scenarios**: Robustness checks against corrupted JSON payloads and out-of-bounds metrics.
- **Mock Emulator Support**: Pure software HIL simulation mode via `socat` virtual serial ports for CI/CD pipelines.

---

## 🛠️ Quick Start

### 1. Clone & Setup Environment
```bash
git clone [suspicious link removed]
cd uav-hil-telemetry-qa
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Run Tests (Mock / Emulation Mode)
```bash
# Start virtual COM ports & mock telemetry generator
socat -d -d pty,raw,echo=0,link=/tmp/ttyV0 pty,raw,echo=0,link=/tmp/ttyV1 &
python3 utils/mock_drone.py /tmp/ttyV0 &

# Execute pytest suite against virtual port
pytest -v --port=/tmp/ttyV1
```

### 3. Run Tests (Real Hardware Mode)
```bash
pytest -v --port=/dev/ttyUSB0
```

---

## 📊 CI/CD Integration

Automated test execution is handled via **GitHub Actions** on every push to `main`. Tests run inside a virtual serial environment using `socat` without requiring physical hardware attached to the CI runner.
