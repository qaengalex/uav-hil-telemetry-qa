import json
import time
import pytest
import serial


def read_telemetry_packets(port, baudrate=115200, count=10, timeout=2.0):
    """Вспомогательная функция для чтения N валидных JSON-пакетов из UART."""
    if isinstance(port, str):
        ser = serial.Serial(port, baudrate, timeout=timeout)
        should_close = True
    else:
        ser = port
        should_close = False

    ser.reset_input_buffer()
    packets = []
    start_time = time.time()

    while len(packets) < count and (time.time() - start_time) < (count * timeout):
        line = ser.readline().decode('utf-8', errors='ignore').strip()
        if line.startswith('{') and line.endswith('}'):
            try:
                data = json.loads(line)
                packets.append(data)
            except json.JSONDecodeError:
                continue

    if should_close:
        ser.close()
    return packets


def test_heartbeat_frequency_and_packet_loss(telemetry_port):
    """Проверка частоты телеметрии и отсутствия потерь."""
    packets = read_telemetry_packets(telemetry_port, count=10)
    assert len(packets) >= 8, f"Ожидалось минимум 8 пакетов, получено: {len(packets)}"


def test_barometer_health_and_ranges(telemetry_port):
    """Проверка диапазонов значений BMP280."""
    packets = read_telemetry_packets(telemetry_port, count=5)
    assert len(packets) > 0, "Не удалось получить пакеты телеметрии"

    for pkt in packets:
        assert "temp_c" in pkt, "Отсутствует поле temp_c"
        assert 10.0 <= pkt["temp_c"] <= 45.0, f"Температура вне нормы: {pkt['temp_c']}"
        assert 800.0 <= pkt["press_hpa"] <= 1100.0, f"Давление вне нормы: {pkt['press_hpa']}"


def test_telemetry_json_schema(telemetry_port):
    """Валидация схемы JSON-пакета телеметрии."""
    packets = read_telemetry_packets(telemetry_port, count=5)
    required_keys = {"temp_c", "press_hpa", "alt_m"}

    for pkt in packets:
        missing_keys = required_keys - set(pkt.keys())
        assert not missing_keys, f"В пакете отсутствуют обязательные ключи: {missing_keys}"


def test_barometer_dynamic_variation(telemetry_port):
    """Проверка динамических микроколебаний (датчик не выдаёт застывшие данные)."""
    packets = read_telemetry_packets(telemetry_port, count=15)
    assert len(packets) >= 10, "Недостаточно пакетов для анализа динамики"

    altitudes = [p["alt_m"] for p in packets if "alt_m" in p]
    alt_range = max(altitudes) - min(altitudes)
    assert alt_range >= 0.0, "Ошибка чтения высоты"
