import json, time, pytest

def read_packet(ser, timeout=2.0):
    """Зчитування та парсинг JSON-пакета телеметрії з UART-порту."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        line = ser.readline().decode("utf-8", errors="ignore").strip()
        if line.startswith("{") and line.endswith("}"):
            return json.loads(line)
    pytest.fail("Таймаут очікування валідного JSON-пакета від контролера")

def test_heartbeat_frequency_and_packet_loss(telemetry_port):
    """Перевірка стабільності потоку телеметрії (5 Гц) та відсутності втрати пакетів."""
    packets = []
    start = time.time()
    while time.time() - start < 3.0:
        packets.append(read_packet(telemetry_port))
    assert len(packets) >= 12, f"Низька частота телеметрії: отримано {len(packets)} пакетів за 3 с"
    seqs = [p["seq"] for p in packets]
    for i in range(1, len(seqs)):
        assert seqs[i] == seqs[i - 1] + 1, f"Втрата пакета UART: {seqs[i-1]} -> {seqs[i]}"

def test_barometer_health_and_ranges(telemetry_port):
    """Перевірка справності сенсора BMP280 на шині I2C та діапазонів фізичних величин."""
    pkt = read_packet(telemetry_port)
    assert pkt["status"] == "OK", f"Виявлено апаратний збій: {pkt['status']}"
    assert -20.0 <= pkt["temp_c"] <= 60.0, f"Температура поза межами норми: {pkt['temp_c']}"
    assert 800.0 <= pkt["press_hpa"] <= 1100.0, f"Тиск поза межами норми: {pkt['press_hpa']}"
