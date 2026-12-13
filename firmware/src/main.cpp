#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_BMP280.h>

Adafruit_BMP280 bmp;
bool sensor_ok = false;
uint32_t packet_seq = 0;

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22); // Ініціалізація шини I2C: SDA = GPIO21, SCL = GPIO22

  // Перевірка підключення барометра BMP280 за стандартними адресами 0x76 або 0x77
  if (bmp.begin(0x76) || bmp.begin(0x77)) {
    sensor_ok = true;
    bmp.setSampling(Adafruit_BMP280::MODE_NORMAL, Adafruit_BMP280::SAMPLING_X2,
                    Adafruit_BMP280::SAMPLING_X16, Adafruit_BMP280::FILTER_X16,
                    Adafruit_BMP280::STANDBY_MS_500);
  }
}

void loop() {
  packet_seq++;

  // Перевірка наявності відгуку від сенсора на шині I2C (захист від фізичного відключення)
  Wire.beginTransmission(0x76);
  byte e1 = Wire.endTransmission();
  Wire.beginTransmission(0x77);
  byte e2 = Wire.endTransmission();

  if (e1 != 0 && e2 != 0) sensor_ok = false;
  else if (!sensor_ok) sensor_ok = (bmp.begin(0x76) || bmp.begin(0x77));

  if (sensor_ok) {
    // Відправка валідного пакета телеметрії у форматі JSON по UART
    Serial.printf("{\"seq\":%lu,\"status\":\"OK\",\"temp_c\":%.2f,\"press_hpa\":%.2f,\"alt_m\":%.2f}\n",
                  packet_seq, bmp.readTemperature(), bmp.readPressure() / 100.0F, bmp.readAltitude(1013.25));
  } else {
    // Фіксація апаратної помилки сенсора на шині I2C
    Serial.printf("{\"seq\":%lu,\"status\":\"I2C_SENSOR_ERROR\",\"temp_c\":null,\"press_hpa\":null,\"alt_m\":null}\n",
                  packet_seq);
  }
  delay(200); // Частота передачі телеметрії 5 Гц
}
