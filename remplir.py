"""Remplit la base avec le contenu du portfolio : À PERSONNALISER.

Les données ci-dessous sont celles d'une personne FICTIVE, Camille Martin.
Remplacez-les par les vôtres (votre CV, vos vrais projets), puis :

    flask --app app init-db       # recrée des tables vides
    python remplir.py             # les remplit

Ce script efface le contenu des tables avant de les remplir : vous pouvez
le relancer autant de fois que vous voulez. Il n'efface PAS le compte
administrateur.

Fichier fourni, mais c'est VOTRE contenu : modifiez-le librement.
"""
import sqlite3

from config import Config

PROFIL = {
    "nom": "Jules Viennot",
    "titre": "Étudiant ingénieur en alternance — Génie Thermique, Énergétique et Environnement",
    "bio": "J'ai suivis un parcours par la pratique : CAP et bac pro en alternance "
           "dans le chauffage et les énergies renouvelables, suivi d'un BUT MT2E, "
           "et aujourd'hui je suis en école d'ingénieurs à l'INSA de Strasbourg en alternance "
           "dans l'entreprise UEM à Metz. J'aime comprendre comment fonctionne une "
           "installation, du chantier jusqu'au calcul.",
    "email": "viennotjules@gmail.com",
    "ville": "Strasbourg",
    "github": "https://github.com/jules-bee/Portfolio",
    "linkedin": "https://fr.linkedin.com/in/jules-viennot-6b5357372",
}

# (categorie, titre, organisation, lieu, debut, fin, description)
EXPERIENCES = [
    ("pro", "Alternance — cycle ingénieur", "UEM", "Metz",
     "2026-09", None,
     "Alternance en parallèle de ma première année de formation GT2E. "
     "À COMPLÉTER : vos missions."),
    ("pro", "Alternance — BUT 2e année", "UEM", "Metz",
     "2025-09", "2026-08",
     "Alternance pendant la deuxième année de BUT MT2E. "
     "À COMPLÉTER : vos missions."),
    ("pro", "Stages en entreprise — bac pro ICCER", "Duritherm",
     "Villers-la-Montagne", "2022-09", "2024-06",
     "Périodes de formation en entreprise pendant le bac pro."),
    ("pro", "Alternance — CAP MIT", "Duritherm", "Villers-la-Montagne",
     "2020-09", "2022-06",
     "Deux ans d'alternance en installation thermique, avec la formation "
     "au CFA BTP de Pont-à-Mousson. CAP obtenu avec mention très bien."),
    ("pro", "Employé", "La Poste", "À COMPLÉTER", "2024-07", "2024-07",
     "Emploi d'un mois."),
    ("formation", "Cycle ingénieur GT2E (en alternance)", "INSA Strasbourg",
     "Strasbourg", "2026-09", None,
     "Génie Thermique, Énergétique et Environnement. Cours de programmation "
     "Python et C."),
    ("formation", "BUT MT2E", "IUT de Longwy", "Longwy",
     "2024-09", "2026-06",
     "Métiers de la Transition et de l'Efficacité Énergétiques. "
     "Deuxième année en alternance."),
    ("formation", "Bac pro ICCER", "À COMPLÉTER (lycée)", "À COMPLÉTER",
     "2022-09", "2024-06",
     "Installateur en Chauffage, Climatisation et Énergies Renouvelables. "
     "Mention très bien."),
    ("formation", "CAP MIT", "CFA BTP de Pont-à-Mousson", "Pont-à-Mousson",
     "2020-09", "2022-06",
     "Monteur en installations thermiques, en alternance. "
     "Mention très bien."),
]

# (nom, categorie, niveau de 1 à 5)
COMPETENCES = [
    ("Python", "Langages", 1),("Anglais", "Langues", 4), ("Allemand", "Langues", 2),
]

# (titre, slug, resume, description, technologies, lien_code, lien_demo, date)
PROJETS = [
    ("Mon portfolio", "mon-portfolio",
     "Ce site : un portfolio écrit en Python avec Flask et SQLite.",
     "Le site que vous lisez. Le serveur est écrit en Python avec Flask ; "
     "les données sont rangées dans une base SQLite.\n\n"
     "Il comporte un blog, un formulaire de contact, un espace "
     "d'administration protégé par mot de passe et une API JSON.",
     "Python, Flask, SQLite, HTML",
     "https://github.com/jules-bee/Portfolio", None, "2026-12"),
]

# (titre, slug, contenu, publie, cree_le)
ARTICLES = [
    ("Du CAP à l'école d'ingénieurs", "du-cap-a-l-ecole-d-ingenieurs",
     "J'ai commencé par un CAP en alternance dans une entreprise de "
     "chauffage, puis un bac pro, un BUT et aujourd'hui un cycle ingénieur, "
     "toujours en alternance.\n\n"
     "Ce parcours m'a appris à relier le travail sur le terrain et les "
     "calculs en bureau d'études. C'est cette double vision que je veux "
     "garder dans mon métier.", 1, "2026-12-10 18:30"),
    ("Pourquoi un portfolio ?", "pourquoi-un-portfolio",
     "Un CV tient sur une page. Un portfolio montre ce que l'on sait faire.\n\n"
     "Dans cet article, j'explique comment j'ai conçu ce site, et pourquoi "
     "j'ai choisi d'écrire moi-même le serveur plutôt que d'utiliser un "
     "générateur de site tout prêt.", 1, "2026-10-20 18:30"),
    ("Ce que j'ai appris sur SQL", "appris-sur-sql",
     "SELECT, INSERT, UPDATE, DELETE : quatre mots suffisent pour commencer.\n\n"
     "Le plus important : ne jamais coller une valeur dans une requête, "
     "toujours utiliser des paramètres.", 1, "2026-10-27 09:15"),
    ("Brouillon : mon stage", "brouillon-stage",
     "Article pas encore terminé.", 0, "2026-11-02 10:00"),
]


def remplir(chemin_bdd):
    bdd = sqlite3.connect(chemin_bdd)
    for table in ("profil", "experiences", "competences", "projets"):
        bdd.execute(f"DELETE FROM {table}")
    bdd.execute(
        "INSERT INTO profil (id, nom, titre, bio, email, ville, github, linkedin) "
        "VALUES (1, :nom, :titre, :bio, :email, :ville, :github, :linkedin)", PROFIL)
    bdd.executemany(
        "INSERT INTO experiences (categorie, titre, organisation, lieu, debut, fin, description) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)", EXPERIENCES)
    bdd.executemany("INSERT INTO competences (nom, categorie, niveau) VALUES (?, ?, ?)",
                    COMPETENCES)
    bdd.executemany(
        "INSERT INTO projets (titre, slug, resume, description, technologies, lien_code, "
        "lien_demo, date) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", PROJETS)
    try:
        bdd.execute("DELETE FROM articles")
        bdd.executemany(
            "INSERT INTO articles (titre, slug, contenu, publie, cree_le) VALUES (?, ?, ?, ?, ?)",
            ARTICLES)
    except sqlite3.OperationalError:
        print("Table articles absente (étape 2, schema.sql) : articles non insérés.")
    bdd.commit()
    bdd.close()


if __name__ == "__main__":
    remplir(Config.BASE_DE_DONNEES)
    print(f"Base remplie : {Config.BASE_DE_DONNEES}")
