import logging
import sys
import time
from datetime import datetime

import yaml
from pytapo import Tapo

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("tapo-local-alert")

try:
    import winsound
    def play_alert_sound():
        for _ in range(5):
            winsound.Beep(1200, 300)
            time.sleep(0.1)
except ImportError:
    def play_alert_sound():
        for _ in range(5):
            sys.stdout.write("\a")
            sys.stdout.flush()
            time.sleep(0.3)

def load_config(path="config.yaml"):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def connect_camera(cfg):
    cam = cfg["camera"]
    return Tapo(
        cam["host"],
        cam.get("username", "admin"),
        cam["password"],
        cloudPassword=cam.get("cloud_password", cam["password"])
    )

def describe_event(event):
    labels = {1: "Hareket", 2: "Hareket", 34: "Kisi tespit edildi"}
    return labels.get(event.get("alarm_type"), f"Olay (tip={event.get('alarm_type')})")

def print_alert_banner(camera_name, descriptions):
    line = "!" * 60
    print("\n" + line)
    print(f"!!! ALARM - {camera_name}")
    print(f"!!! Olay: {', '.join(descriptions)}")
    print(f"!!! Zaman: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(line + "\n")

def main():
    cfg = load_config()
    poll_interval = cfg.get("poll_interval_seconds", 30)
    cooldown = cfg.get("cooldown_seconds", 120)
    camera_name = cfg["camera"].get("name", cfg["camera"]["host"])

    log.info("Kameraya baglaniliyor: %s", cfg["camera"]["host"])
    try:
        tapo = connect_camera(cfg)
        log.info("Baglanti basarili, '%s' izleniyor. Cikmak icin Ctrl+C.", camera_name)
    except Exception as e:
        log.error(f"Kameraya bağlanılamadı: {e}")
        sys.exit(1)

    last_alert_time = 0
    last_check = int(time.time())

    while True:
        try:
            now = int(time.time())
            events = tapo.getEvents(startTime=last_check)
            last_check = now

            if events:
                log.info("%d yeni olay bulundu", len(events))
                if now - last_alert_time >= cooldown:
                    descriptions = sorted({describe_event(e) for e in events})
                    print_alert_banner(camera_name, descriptions)
                    play_alert_sound()
                    last_alert_time = now
                else:
                    log.info("Cooldown suresi dolmadi, uyari atlaniyor")

        except Exception as e:
            log.error("Hata: %s", e)
            try:
                log.info("Yeniden baglanmaya calisiliyor...")
                tapo = connect_camera(cfg)
                log.info("Kameraya yeniden baglanildi")
            except Exception as reconnect_error:
                log.error("Yeniden baglanma basarisiz: %s", reconnect_error)

        time.sleep(poll_interval)

if __name__ == "__main__":
    main()