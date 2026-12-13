import sys, time, random, serial

# Програмний емулятор мікроконтролера ESP32 + барометра BMP280 для тестування без фізичної плати
port = sys.argv[1] if len(sys.argv) > 1 else "/tmp/ttyV0"
ser = serial.Serial(port, 115200)
seq = 0
try:
    while True:
        seq += 1
        t = round(23.5 + random.uniform(-0.2, 0.2), 2)
        p = round(1008.4 + random.uniform(-0.5, 0.5), 2)
        a = round(140.2 + random.uniform(-0.3, 0.3), 2)
        ser.write(f"{{\"seq\":{seq},\"status\":\"OK\",\"temp_c\":{t},\"press_hpa\":{p},\"alt_m\":{a}}}\n".encode())
        time.sleep(0.2)
except KeyboardInterrupt:
    ser.close()
