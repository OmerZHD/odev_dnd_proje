CREATE TABLE IF NOT EXISTS icerik (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    baslik TEXT NOT NULL,
    aciklama TEXT NOT NULL,
    bilgi TEXT,
    olusturma TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS registrations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL CHECK (length(trim(full_name)) BETWEEN 1 AND 100),
    event_choice TEXT NOT NULL DEFAULT '',
    experience TEXT NOT NULL CHECK (experience IN ('beginner', 'experienced')),
    class_choice TEXT NOT NULL CHECK (
        class_choice IN (
            'fighter', 'wizard', 'rogue', 'cleric',
            'bard', 'ranger', 'barbarian', 'paladin', 'undecided'
        )
    ),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
