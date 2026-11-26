import asyncio
import logging
import yaml
import time
from flask import Flask, Response, render_template_string
from pytapo import Tapo
from pytapo.media_stream.snapshot import getSnapshot, getRecordingSnapshot

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("tapo-live-view")

app = Flask(__name__)

def load_config(path="config.yaml"):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

CFG = load_config()
CAMERA_NAME = CFG["camera"].get("name", CFG["camera"]["host"])

# Global değişkenler
TAPO = None
CONNECTION_ERROR_MSG = ""

def ensure_connection():
    """Kamera bağlantısını güvenli bir şekilde kurar. Hata olursa site çökmez, sadece hata mesajı döner."""
    global TAPO, CONNECTION_ERROR_MSG
    if TAPO is not None:
        return True
    
    try:
        cam = CFG["camera"]
        log.info("Kameraya bağlanılmaya çalışılıyor...")
        TAPO = Tapo(
            cam["host"],
            cam.get("username", "admin"),
            cam["password"],
            cloudPassword=cam.get("cloud_password", cam["password"])
        )
        CONNECTION_ERROR_MSG = ""
        log.info("Kamera bağlantısı başarılı.")
        return True
    except Exception as e:
        # Teknik ayrıntı (host, kimlik bilgisi vb. içerebilir) SADECE sunucu
        # logunda tutulur; istemciye (tarayıcıya) asla ham exception metni
        # gönderilmez. Bu, kimlik bilgisi/iç sistem bilgisi sızıntısını önler.
        log.error("Kamera bağlantı hatası: %s", e)
        CONNECTION_ERROR_MSG = "Kameraya bağlanılamadı. Terminaldeki günlük kayıtlarını kontrol edin."
        return False

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>{{ name }} - Canli Izleme</title>
    <style>
        body { background:#111; color:#eee; font-family:sans-serif; text-align:center; margin-top: 20px;}
        #cam-container { position: relative; display: inline-flex; justify-content: center; align-items: center; width: 640px; height: 360px; background: #000; border: 2px solid #333; border-radius:8px; overflow: hidden;}
        #cam { width: 100%; height: 100%; object-fit: cover; display: none; }
        #status { margin-top: 15px; font-size: 16px; font-weight: bold; padding: 10px; border-radius: 5px; display: inline-block;}
        .error { color: #ff5555; background: #330000; border: 1px solid #ff5555;}
        .loading { color: #f1c40f; background: #333300; }
        .success { color: #2ecc71; background: #003300; }
        .spinner { border: 4px solid #333; border-top: 4px solid #f1c40f; border-radius: 50%; width: 40px; height: 40px; animation: spin 1s linear infinite; position: absolute;}
        @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
    </style>
</head>
<body>
    <h2>{{ name }}</h2>
    <div id="cam-container">
        <div id="spinner" class="spinner"></div>
        <img id="cam" src="" alt="Kamera Görüntüsü">
    </div>
    <div id="status" class="loading">Sunucuya bağlanılıyor...</div>

    <script>
        const img = document.getElementById('cam');
        const statusDiv = document.getElementById('status');
        const spinner = document.getElementById('spinner');
        let isFetching = false;

        async function updateImage() {
            if (isFetching) return;
            isFetching = true;

            try {
                const response = await fetch('/snapshot.jpg?t=' + Date.now());
                
                if (response.ok) {
                    const blob = await response.blob();
                    const objectURL = URL.createObjectURL(blob);
                    
                    if (img.src) URL.revokeObjectURL(img.src);
                    
                    img.src = objectURL;
                    img.style.display = 'block';
                    spinner.style.display = 'none';
                    
                    statusDiv.innerText = 'Canlı Görüntü Aktif';
                    statusDiv.className = 'success';
                } else {
                    const errorText = await response.text();
                    statusDiv.innerText = 'Hata: ' + errorText;
                    statusDiv.className = 'error';
                    spinner.style.display = 'block';
                }
            } catch (e) {
                statusDiv.innerText = 'Sunucu kapalı veya ulaşılamıyor. Terminali kontrol edin.';
                statusDiv.className = 'error';
                spinner.style.display = 'block';
            } finally {
                isFetching = false;
            }
        }

        updateImage();
        setInterval(updateImage, 4000);
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE, name=CAMERA_NAME)

@app.route("/snapshot.jpg")
def snapshot():
    # 1. Bağlantı yoksa kurmayı dene
    if not ensure_connection():
        return CONNECTION_ERROR_MSG, 500

    # 2. Görüntü almayı dene
    for attempt in range(3):
        try:
            log.info(f"Snapshot isteniyor... (Deneme {attempt + 1}/3)")
            
            try:
                jpeg_bytes = asyncio.run(getSnapshot(TAPO))
                if jpeg_bytes:
                    return Response(jpeg_bytes, mimetype="image/jpeg")
            except Exception as e:
                # Hata detayı yalnızca terminale yazılır, istemciye sızdırılmaz.
                log.warning("Canlı görüntü denemesi başarısız: %s", e)

            try:
                recordings = TAPO.getRecordings()
                if recordings and len(recordings) > 0:
                    last_recording_time = recordings[0]["startTime"]
                    jpeg_bytes = asyncio.run(getRecordingSnapshot(TAPO, last_recording_time))
                    if jpeg_bytes:
                        return Response(jpeg_bytes, mimetype="image/jpeg")
            except Exception as e:
                log.warning("SD Kart denemesi başarısız: %s", e)

            time.sleep(2)
        except Exception as global_e:
            log.error("Beklenmeyen Hata: %s", global_e)

    return "Kamera yanıt vermiyor. Tapo uygulamasından kamerayı uyandırın.", 503

if __name__ == "__main__":
    # Portu 8080 yaptık. 5000 portu Windows'ta sıkıntı çıkarabilir.
    PORT = 8080
    print("\n" + "="*60)
    print(f"SİSTEM BAŞLATILDI: {CAMERA_NAME}")
    print(f"Lütfen tarayıcınızdan şu adrese gidin: http://127.0.0.1:{PORT}")
    print("NOT: Kameraya bağlanılamazsa bile site açılacak ve hatayı ekranda gösterecektir.")
    print("="*60 + "\n")
    
    # Kamera bağlantısını arka planda başlatmayı dene (siteyi kilitlemeden)
    ensure_connection()
    
    app.run(host="127.0.0.1", port=PORT, debug=False, threaded=True)