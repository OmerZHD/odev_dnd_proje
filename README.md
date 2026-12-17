# D&D Tanıtım Kulübü

Dungeons & Dragons tanıtım kulübü için Flask, SQLite, HTML ve CSS kullanan web uygulaması.

## Proje Yapısı

```text
app.py
schema.sql
seed.py
data/
templates/
static/
screenshots/
```

HTML şablonları `templates/`, CSS, JavaScript ve görseller `static/` altındadır. Katılım formu kayıtları SQLite veritabanında tutulur.

## Kurulum ve Çalıştırma

PowerShell'de proje klasörüne gidin ve sanal ortam oluşturup etkinleştirin:

```powershell
cd C:\Users\user\Desktop\odev_dnd_proje\odev_dnd_proje
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Bağımlılıkları yükleyin, veritabanı şemasını hazırlayın ve uygulamayı başlatın:

```powershell
py -m pip install -r requirements.txt
py seed.py
py app.py
```

Uygulamayı `http://127.0.0.1:8080` adresinde açın. Sunucuyu durdurmak için terminalde `Ctrl+C` tuşlarına basın.

İçerik kayıtları ve etkinlik katılım formu verileri `data/site.db` dosyasında saklanır. Etkinlik formu seçilen etkinliği, adı, deneyim seviyesini ve ana sayfadaki sekiz sınıftan birini kaydeder. Uygulama başlatılırken eski veritabanları yeni etkinlik ve sınıf seçimlerini destekleyecek şekilde otomatik güncellenir. `seed.py`, `icerik` tablosu boşsa D&D temalı örnek içerikleri ekler. Üretim ortamında `FLASK_SECRET_KEY` ortam değişkenine gizli ve rastgele bir değer verin; yerel geliştirme anahtarı her uygulama başlangıcında yenilenir.

## İçerik API'si

- `GET /api/icerikler`: `icerik` tablosundaki kayıtları `id` sırasıyla JSON listesi olarak döndürür.
- `POST /api/icerikler`: `baslik`, `aciklama` ve `bilgi` alanlarını içeren JSON gövdesiyle içerik ekler. Boş başlık için `400`, başarılı kayıt için `201` döner.

Örnek gövde:

```json
{
  "baslik": "Yeni içerik",
  "aciklama": "Kısa açıklama",
  "bilgi": "Ek bilgi"
}
```
