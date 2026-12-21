[![HIL Telemetry QA Tests](https://github.com/qaengalex/uav-hil-telemetry-qa/actions/workflows/tests.yml/badge.svg)](https://github.com/qaengalex/uav-hil-telemetry-qa/actions/workflows/tests.yml)# 🛸 UAV HIL Telemetry QA Bench

[![HIL Telemetry QA Tests]([suspicious link removed])]([suspicious link removed])

Automated hardware and telemetry verification framework for embedded UAV systems.

## 🏗 Architecture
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
+----------------------------------------------------------+
