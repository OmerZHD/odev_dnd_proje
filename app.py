import os
import secrets
import sqlite3
from pathlib import Path

from flask import Flask, flash, g, jsonify, redirect, render_template, request, url_for


BASE_DIR = Path(__file__).resolve().parent

app = Flask(__name__)
app.config.update(
    DATABASE=str(BASE_DIR / "data" / "site.db"),
    SECRET_KEY=os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32),
)

EVENTS = (
    {
        "slug": "tanisma-gecesi",
        "category": "Tanışma",
        "date": "2026-12-05T19:00",
        "day": "05",
        "month": "ARALIK",
        "title": "Yeni Başlayanlar İçin Tanışma Gecesi",
        "description": "D&D'nin temellerini öğren, karakterini tanı ve ilk maceran için ekibini bul.",
        "time": "19.00",
        "capacity": 8,
        "image": "tanismagecesi.webp",
        "image_alt": "Maceracıların bir handa harita etrafında tanışması",
    },
    {
        "slug": "kayip-maden",
        "category": "Tek gecelik oyun",
        "date": "2026-12-12T18:30",
        "day": "12",
        "month": "ARALIK",
        "title": "Tek Gecelik Macera: Kayıp Maden",
        "description": "Unutulmuş bir madenin derinliklerinde tehlikelerle yüzleş ve kayıp sırrı ortaya çıkar.",
        "time": "18.30",
        "capacity": 5,
        "image": "kayipmaden.webp",
        "image_alt": "Bir mağarada ejderhayla karşılaşan maceracılar",
    },
    {
        "slug": "zar-boyama",
        "category": "Atölye",
        "date": "2026-12-19T14:00",
        "day": "19",
        "month": "ARALIK",
        "title": "Zar Boyama ve Karakter Yaratım Atölyesi",
        "description": "Kendi zar setine renk kat, ardından sana özel bir kahraman oluştur.",
        "time": "14.00",
        "capacity": 10,
        "image": "zarboyama.webp",
        "image_alt": "Zarlar ve karakter kâğıtlarıyla hazırlanmış bir oyun masası",
    },
    {
        "slug": "kahramanini-yarat",
        "category": "Karakter atölyesi",
        "date": "2027-01-09T15:00",
        "day": "09",
        "month": "OCAK",
        "title": "Kahramanını Yarat",
        "description": "Irk, sınıf ve geçmiş seçimini yap; karakterinin hikâyesine ilk satırı ekle.",
        "time": "15.00",
        "capacity": 8,
        "image": "kahramaniniyarat.webp",
        "image_alt": "Masa başında karakterinin büyülerini yazan bir büyücü",
    },
    {
        "slug": "fener-tepesi",
        "category": "Yeni başlayanlar",
        "date": "2027-01-16T18:00",
        "day": "16",
        "month": "OCAK",
        "title": "İlk Görev: Fener Tepesi",
        "description": "Yeni oyunculara özel, seçimlerin ve takım çalışmasının öne çıktığı kısa bir oyun.",
        "time": "18.00",
        "capacity": 5,
        "image": "fenertepesi.webp",
        "image_alt": "Harita ve zarlarla hazırlanmış fantastik bir görev planı",
    },
    {
        "slug": "kis-gecesi",
        "category": "Topluluk oyunu",
        "date": "2027-01-23T18:30",
        "day": "23",
        "month": "OCAK",
        "title": "Kış Gecesi Tek Oturum Macerası",
        "description": "Karlarla örtülü bir kasabayı kurtarmak için ekibinle gizemli bir yolculuğa çık.",
        "time": "18.30",
        "capacity": 6,
        "image": "kismacerasi.webp",
        "image_alt": "Bir handa macera planlayan oyuncular",
    },
)
EVENT_SLUGS = {event["slug"] for event in EVENTS}
CLASS_OPTIONS = (
    ("fighter", "Savaşçı"),
    ("wizard", "Büyücü"),
    ("rogue", "Hırsız"),
    ("cleric", "Rahip"),
    ("bard", "Ozan"),
    ("ranger", "Korucu"),
    ("barbarian", "Barbar"),
    ("paladin", "Paladin"),
)
CLASS_CHOICES = {value for value, _label in CLASS_OPTIONS} | {"undecided"}


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_error=None):
    database = g.pop("db", None)
    if database is not None:
        database.close()


def init_db():
    database_path = Path(app.config["DATABASE"])
    database_path.parent.mkdir(parents=True, exist_ok=True)
    schema = (BASE_DIR / "schema.sql").read_text(encoding="utf-8")
    with sqlite3.connect(database_path) as database:
        database.executescript(schema)
        registration_columns = {
            column[1] for column in database.execute("PRAGMA table_info(registrations)")
        }
        if "event_choice" not in registration_columns:
            database.execute(
                "ALTER TABLE registrations ADD COLUMN event_choice TEXT NOT NULL DEFAULT ''"
            )
        registration_schema = database.execute(
            "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'registrations'"
        ).fetchone()[0]
        if not all(
            f"'{choice}'" in registration_schema for choice in CLASS_CHOICES
        ):
            database.execute(
                """
                CREATE TABLE registrations_new (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL CHECK (
                        length(trim(full_name)) BETWEEN 1 AND 100
                    ),
                    event_choice TEXT NOT NULL DEFAULT '',
                    experience TEXT NOT NULL CHECK (
                        experience IN ('beginner', 'experienced')
                    ),
                    class_choice TEXT NOT NULL CHECK (
                        class_choice IN (
                            'fighter', 'wizard', 'rogue', 'cleric',
                            'bard', 'ranger', 'barbarian', 'paladin', 'undecided'
                        )
                    ),
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            database.execute(
                """
                INSERT INTO registrations_new (
                    id, full_name, event_choice, experience, class_choice, created_at
                )
                SELECT id, full_name, event_choice, experience, class_choice, created_at
                FROM registrations
                """
            )
            database.execute("DROP TABLE registrations")
            database.execute(
                "ALTER TABLE registrations_new RENAME TO registrations"
            )


app.teardown_appcontext(close_db)


@app.get("/")
def index():
    total_content = get_db().execute("SELECT COUNT(*) FROM icerik").fetchone()[0]
    return render_template("index.html", toplam_icerik=total_content)


@app.get("/icerikler")
def icerikler():
    return render_template("icerikler.html", events=EVENTS)


@app.get("/api/icerikler")
def api_icerikleri_listele():
    rows = get_db().execute(
        "SELECT * FROM icerik ORDER BY id"
    ).fetchall()
    return jsonify([dict(row) for row in rows])


@app.post("/api/icerikler")
def api_icerik_ekle():
    content = request.get_json(silent=True)
    if not isinstance(content, dict):
        return jsonify(error="Geçerli bir JSON gövdesi gönderilmelidir."), 400

    title = content.get("baslik")
    if not isinstance(title, str) or not title.strip():
        return jsonify(error="Başlık alanı boş olamaz."), 400

    description = content.get("aciklama", "")
    information = content.get("bilgi")
    if description is None:
        description = ""
    if not isinstance(description, str) or (
        information is not None and not isinstance(information, str)
    ):
        return jsonify(error="Açıklama ve bilgi metin olmalıdır."), 400

    database = get_db()
    cursor = database.execute(
        "INSERT INTO icerik (baslik, aciklama, bilgi) VALUES (?, ?, ?)",
        (title.strip(), description, information),
    )
    database.commit()

    return jsonify(
        id=cursor.lastrowid,
        baslik=title.strip(),
        aciklama=description,
        bilgi=information,
    ), 201


@app.route("/ekle", methods=["GET", "POST"])
def ekle():
    if request.method == "POST":
        full_name = request.form.get("fullName", "").strip()
        event_choice = request.form.get("eventChoice", "")
        experience = request.form.get("experience", "")
        class_choice = request.form.get("classChoice", "")

        if (
            not full_name
            or len(full_name) > 100
            or event_choice not in EVENT_SLUGS
            or experience not in {"beginner", "experienced"}
            or class_choice not in CLASS_CHOICES
        ):
            flash("Lütfen formdaki bilgileri kontrol edip yeniden deneyin.", "error")
            return render_template(
                "ekle.html",
                events=EVENTS,
                class_options=CLASS_OPTIONS,
                form_data=request.form,
            ), 400

        database = get_db()
        database.execute(
            """
            INSERT INTO registrations (full_name, event_choice, experience, class_choice)
            VALUES (?, ?, ?, ?)
            """,
            (full_name, event_choice, experience, class_choice),
        )
        database.commit()
        flash("Etkinlik katılımınız kaydedildi!", "success")
        return redirect(url_for("ekle"))

    selected_event = request.args.get("etkinlik", "")
    form_data = {"eventChoice": selected_event if selected_event in EVENT_SLUGS else ""}
    return render_template(
        "ekle.html",
        events=EVENTS,
        class_options=CLASS_OPTIONS,
        form_data=form_data,
    )


@app.get("/hakkinda")
def hakkinda():
    return render_template("hakkinda.html")


@app.get("/sinif-detay")
def sinif_detay():
    return render_template("sinif_detay.html")


if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=8080, debug=True)
