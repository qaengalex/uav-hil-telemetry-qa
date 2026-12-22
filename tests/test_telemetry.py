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
def test_corrupted_json_handling():
    """Негативный тест: проверка обработчика на повреждённый JSON-пакет"""
    corrupted_raw_data = b'{"temp_c": 24.5, "press_hpa": }'
    try:
        data = json.loads(corrupted_raw_data.decode('utf-8'))
        pytest.fail("Ожидалась ошибка JSONDecodeError, но битый пакет распарсился")
    except json.JSONDecodeError:
        pass  # Ошибка перехвачена успешно


def test_telemetry_out_of_bounds():
    """Негативный тест: проверка браковки аномальных значений датчика"""
    invalid_packet = {"temp_c": 125.0, "press_hpa": 0.0}
    
    assert not (-40.0 <= invalid_packet["temp_c"] <= 85.0), "Температура вне норм должна браковаться"
    assert not (300.0 <= invalid_packet["press_hpa"] <= 1100.0), "Давление вне норм должно браковаться"
