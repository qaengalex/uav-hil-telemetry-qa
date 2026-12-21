import os
import pty
import time
import json
import random


def run_emulator():
    """Создаёт виртуальный UART-порт и генерирует телеметрию БПЛА (5 Гц)."""
    master, slave = pty.openpty()
    port_name = os.ttyname(slave)
    
    print("=" * 60)
    print("🚀 Эмулятор телеметрии БПЛА запущен!")
    print(f"📡 Виртуальный порт: {port_name}")
    print("Для остановки нажмите Ctrl+C")
    print("=" * 60)

    counter = 0
    try:
        while True:
            # Генерация реалистичных данных с микроколебаниями
            temp_c = round(random.uniform(21.5, 23.5), 2)
            press_hpa = round(random.uniform(998.0, 1002.0), 2)
            alt_m = round(150.0 + random.uniform(-0.5, 0.5), 2)

            packet = {
                "temp_c": temp_c,
                "press_hpa": press_hpa,
                "alt_m": alt_m,
                "counter": counter
            }

            line = json.dumps(packet) + "\n"
            os.write(master, line.encode("utf-8"))
            
            counter += 1
            time.sleep(0.2)  # Частота 5 Гц (5 пакетов в секунду)
    except KeyboardInterrupt:
        print("\n🛑 Эмулятор остановлен.")
    finally:
        os.close(master)
        os.close(slave)


if __name__ == "__main__":
    run_emulator()
