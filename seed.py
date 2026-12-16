import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATABASE_PATH = DATA_DIR / "site.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"

SEED_CONTENT = (
    (
        "Savaşçı",
        "Disiplini ve silah ustalığıyla ekibinin ön saflarında savaşır.",
        "Dayanıklılığı ve farklı dövüş stillerine uyumuyla yeni maceracılar için güçlü bir seçimdir.",
    ),
    (
        "Büyücü",
        "Kadim araştırmalarla öğrendiği büyüler sayesinde savaşın seyrini değiştirir.",
        "Zekâsı ve büyü kitabı, karşılaştığı sorunlara yaratıcı çözümler bulmasını sağlar.",
    ),
    (
        "Hırsız",
        "Çevikliği ve keskin dikkatiyle gölgelerde iz sürer, fırsat bulduğunda hızla harekete geçer.",
        "Kilitleri açar, tuzakları fark eder ve ekibine keşif sırasında yol gösterir.",
    ),
    (
        "Rahip",
        "İnancından aldığı güçle yoldaşlarını korur ve yaralarını iyileştirir.",
        "Kutsal yetenekleriyle hem destek sağlar hem de tehlikelere karşı koyar.",
    ),
    (
        "Ozan",
        "Ezgi ve hikâyeleriyle müttefiklerine ilham verir, büyüyle sahnenin akışını değiştirir.",
        "Yaratıcılığı ve güçlü iletişimiyle her maceraya kendine özgü bir renk katar.",
    ),
    (
        "Kayıp Maden",
        "Issız bir dağ geçidinde unutulmuş bir madenin izini süren ekibi tehlikeli sırlar bekler.",
        "Araştırma, takım çalışması ve cesaret gerektiren başlangıç seviyesi macera.",
    ),
    (
        "Fener Tepesi",
        "Kıyıdaki eski fener söndüğünde, kasabanın gecesini aydınlatmak maceracılara kalır.",
        "Yeni oyuncular için keşif ve karar verme odaklı kısa bir görev.",
    ),
    (
        "Kış Gecesi",
        "Kar altında kalan bir handa anlatılan gizemli söylenti, ekibi uzak bir yolculuğa çıkarır.",
        "Rol yapma, ipucu toplama ve birlikte plan yapma üzerine kurulu tek oturumluk macera.",
    ),
)


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    schema = SCHEMA_PATH.read_text(encoding="utf-8")

    with sqlite3.connect(DATABASE_PATH) as database:
        database.executescript(schema)
        content_count = database.execute("SELECT COUNT(*) FROM icerik").fetchone()[0]

        if content_count == 0:
            database.executemany(
                "INSERT INTO icerik (baslik, aciklama, bilgi) VALUES (?, ?, ?)",
                SEED_CONTENT,
            )

    print(f"Veritabanı hazır: {DATABASE_PATH}")


if __name__ == "__main__":
    main()
