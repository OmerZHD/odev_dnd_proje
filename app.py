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


app.teardown_appcontext(close_db)


@app.get("/")
def index():
    total_content = get_db().execute("SELECT COUNT(*) FROM icerik").fetchone()[0]
    return render_template("index.html", toplam_icerik=total_content)


@app.get("/icerikler")
def icerikler():
    return render_template("icerikler.html")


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
        experience = request.form.get("experience", "")
        class_choice = request.form.get("classChoice", "")

        if (
            not full_name
            or len(full_name) > 100
            or experience not in {"beginner", "experienced"}
            or class_choice not in {"fighter", "wizard", "rogue", "cleric", "undecided"}
        ):
            flash("Lütfen formdaki bilgileri kontrol edip yeniden deneyin.", "error")
            return render_template("ekle.html", form_data=request.form), 400

        database = get_db()
        database.execute(
            """
            INSERT INTO registrations (full_name, experience, class_choice)
            VALUES (?, ?, ?)
            """,
            (full_name, experience, class_choice),
        )
        database.commit()
        flash("Maceraya kaydınız alındı!", "success")
        return redirect(url_for("ekle"))

    return render_template("ekle.html", form_data={})


@app.get("/hakkinda")
def hakkinda():
    return render_template("hakkinda.html")


@app.get("/sinif-detay")
def sinif_detay():
    return render_template("sinif_detay.html")


if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=8080, debug=True)
