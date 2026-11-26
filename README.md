# Tapo Yerel Alarm Botu (Ses + Konsol Uyarısı)

Tapo kameranızdaki hareket/alarm olaylarını izler; yeni bir olay algıladığında
bilgisayarınızdan birkaç kez bip sesi çalar ve terminalde büyük, belirgin bir
uyarı yazısı gösterir. **İnternete veya WhatsApp'a ihtiyaç yoktur**, tamamen
yerel ağ üzerinden çalışır.

Bu script'in çalıştığı an bilgisayarınızın açık ve scriptin çalışır durumda
olması gerekir. Bilgisayar kapalıyken veya script durdurulduğunda uyarı gelmez.

## 1. Giriş bilgilerini hazırlayın

**C425 ve diğer pilli Tapo kameralar "Kamera Hesabı" özelliğini desteklemez**
(bu özellik sadece adaptörle çalışan modellerde var). Bu yüzden
`config.yaml`'da:

- `username` alanını `"admin"` olarak bırakın.
- `password` alanına **Tapo uygulamasına giriş yaptığınız TP-Link/Tapo hesap
  şifrenizi** yazın (e-posta adresinizle giriş yaptığınız hesabın şifresi).

Kameranın yerel IP adresini öğrenmek için: Tapo app > kameranıza girin >
**Cihaz Ayarları > Cihaz Bilgisi**.

> Eğer elinizde adaptörle çalışan başka bir Tapo kameranız olursa, o modellerde
> gerçekten **Gelişmiş Ayarlar > Kamera Hesabı** menüsü çıkar ve orada ayrı bir
> kullanıcı adı/şifre oluşturabilirsiniz; o durumda `username`/`password`
> alanlarına o bilgileri yazmanız yeterli olur.

## 2. Kurulum

```bash
cd tapo-whatsapp-alert
python -m venv .venv
.venv\Scripts\activate        # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## 3. Ayarları doldurun

`config.yaml` dosyasını açıp aşağıdakileri kendi bilgilerinizle değiştirin:

- `camera.host` → kameranın yerel IP'si (4 bölümlü, örn. `192.168.1.104`)
- `camera.password` → Tapo hesabınızın şifresi

## 4. Çalıştırın

```bash
python alert.py
```

Başarıyla başladığında terminalde "Bağlantı başarılı, ... izleniyor" yazısı
görünür. Kamera bir hareket algıladığında birkaç saniye içinde bilgisayarınızdan
bip sesleri duyar, terminalde de büyük bir ALARM uyarısı görürsünüz.

## Ayar ipuçları

- **`poll_interval_seconds`**: C425 gibi pille çalışan kameralarda çok sık
  sorgulamak pil ömrünü kısaltır ve kameradan hata dönmesine (rate limit)
  neden olabilir. 20-30 saniye güvenli bir aralıktır.
- **`cooldown_seconds`**: Biri bahçede dolaşırken art arda onlarca uyarı
  verilmesini önlemek için art arda gelen olaylarda minimum bekleme süresi.
- Script, kamera bağlantısı koptuğunda (örn. kırmızı ışık/wifi sorunu) hatayı
  yakalayıp birkaç saniye sonra otomatik yeniden bağlanmayı dener; siz manuel
  müdahale etmek zorunda kalmazsınız.
- Sesin duyulmadığını fark ederseniz bilgisayarın ses seviyesini kontrol edin;
  `winsound.Beep` sistem ses seviyesini kullanır.

## Canlı (yaklaşık) izleme: live_view.py

C425 gerçek RTSP/sürekli video akışını desteklemediği için tam anlamıyla
"canlı" bir yayın yapamıyoruz. Bunun yerine `live_view.py`, kameradan sürekli
anlık görüntü (snapshot) çekip tarayıcınızda ~1.5 saniyede bir otomatik
yeniliyor — gerçek zamanlıya çok yakın, akıcı bir video değil ama bahçe/kapı
izlemek için pratikte işe yarar.

Çalıştırmak için (aynı `config.yaml`'ı kullanır, ek bir ayar gerekmez):

```powershell
python live_view.py
```

Terminalde "Tarayıcıdan açın: http://127.0.0.1:5000" yazısını gördükten sonra
tarayıcınızda bu adresi açın. `alert.py` ile aynı anda da çalıştırabilirsiniz
(ikisi de kameraya ayrı ayrı bağlanır), yani bir yandan izlerken bir yandan
alarm sesi almaya devam edersiniz.

## Daha sonra isterseniz

Bilgisayarınız her zaman açık değilse ve uzaktan (dışarıdayken) bildirim almak
isterseniz, ileride bu yapıyı Telegram botu veya e-posta gibi internete
dayalı bir bildirim yöntemiyle genişletebiliriz.