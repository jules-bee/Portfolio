import sqlite3
import sys

chemin = sys.argv[1] if len(sys.argv) > 1 else "instance/portfolio.db"
bdd = sqlite3.connect(chemin)
try:
    bdd.execute("ALTER TABLE articles ADD COLUMN vues INTEGER NOT NULL DEFAULT 0")
except sqlite3.OperationalError:
    print("La colonne vues existe déjà.")
bdd.executescript("""
CREATE TABLE IF NOT EXISTS etiquettes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL UNIQUE COLLATE NOCASE
);
CREATE TABLE IF NOT EXISTS article_etiquette (
    article_id INTEGER NOT NULL REFERENCES articles(id) ON DELETE CASCADE,
    etiquette_id INTEGER NOT NULL REFERENCES etiquettes(id) ON DELETE CASCADE,
    PRIMARY KEY (article_id, etiquette_id)
);
""")
bdd.commit()
print("Migration terminée.")
