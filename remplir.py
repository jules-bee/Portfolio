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
    "bio": "J'ai suivi un parcours par la pratique : CAP et bac pro en alternance "
           "dans le chauffage et les énergies renouvelables, suivi d'un BUT MT2E, "
           "et aujourd'hui je suis en école d'ingénieurs à l'INSA de Strasbourg en alternance "
           "dans l'entreprise UEM à Metz en temps que chargé d'étude thermique. "
           "Cette double expérience, du chantier au bureau d'études, me permet de "
           "concevoir des solutions réalistes pour la transition énergétique. "
           "J'aime comprendre comment fonctionne une "
           "installation, du chantier jusqu'au calcul.",
    "email": "viennotjules@gmail.com",
    "ville": "Strasbourg",
    "github": "https://github.com/jules-bee/Portfolio",
    "linkedin": "https://fr.linkedin.com/in/jules-viennot-6b5357372",
}

# (categorie, titre, organisation, lieu, debut, fin, description)
EXPERIENCES = [
    ("pro", "Chargé d'études thermiques (alternance)", "UEM", "Metz",
     "2025-09", None,
     "Études de déperditions thermiques et conseil en rénovation et sobriété énergétique."
     "Études de faisabilité technique pour le raccordement de chaufferies au "
     "réseau de chaleur urbain. Rédaction de rapports techniques."),
    ("pro", "Stages en entreprise (bac pro ICCER)", "Duritherm",
     "Villers-la-Montagne", "2023-09", "2024-06",          # VÉRIFIER les dates
     "Périodes de formation en entreprise pendant le bac pro."),
    ("pro", "Employé", "La Poste", None, "2024-07", "2024-07",   # VÉRIFIER le mois, ou supprimer
     "Emploi d'un mois."),
    ("pro", "Monteur installateur thermique (apprentissage)", "Duritherm",
     "Villers-la-Montagne", "2020-09", "2022-07",
     "Installation complète de systèmes CVC (chauffage, ventilation, "
     "climatisation). Maintenance préventive et curative : dépannage et entretien."),
    ("formation", "Cycle ingénieur GT2E (alternance)", "INSA Strasbourg",
     "Strasbourg", "2026-09", None,
     "Génie Thermique, Énergétique et Environnement, en alternance chez UEM."),
    ("formation", "BUT MT2E", "IUT Henri Poincaré, Université de Lorraine", "Longwy",
     "2024-09", "2026-06",                                  # VÉRIFIER : votre CV indique 2024–2027
     "Métiers de la Transition et de l’Efficacité Énergétique. "
     "Deuxième année en alternance chez UEM."),
    ("formation", "Bac pro ICCER", "Lycée Emanuel Héré", "Laxou",
     "2023-09", "2024-06",
     "Installateur en Chauffage, Climatisation et Énergies Renouvelables. "
     "Mention très bien."),
    ("formation", "CAP MIT", "CFA BTP de Pont-à-Mousson", "Pont-à-Mousson",
     "2020-09", "2022-06",
     "Monteur Installateur Thermique, en alternance chez Duritherm. "
     "Mention très bien."),
]

# (nom, categorie, niveau de 1 à 5)   — VÉRIFIER chaque niveau : soyez honnête
COMPETENCES = [
    ("Revit (BIM)", "Logiciels techniques", 3),
    ("Pleiades", "Logiciels techniques", 3),
    ("ClimaWin", "Logiciels techniques", 3),
    ("AutoCAD", "Logiciels techniques", 3),
    ("Matlab", "Logiciels techniques", 2),
    ("Suite Office", "Logiciels techniques", 4),
    ("Python", "Programmation", 1),
    ("Installation CVC", "Métier", 4),
    ("Maintenance CVC", "Métier", 4),
    ("Études de déperditions", "Métier", 3),
    ("Anglais", "Langues", 3),
    ("Allemand", "Langues", 1),  
]

# (titre, slug, resume, description, technologies, ien_code, lien_demo, date)
PROJETS = [
    ("Mon portfolio", "mon-portfolio",
     "Ce site : un portfolio écrit en Python avec Flask et SQLite.",
     "Le site que vous lisez. Le serveur est écrit en Python avec Flask ; "
     "les données sont rangées dans une base SQLite.\n\n"
     "Il comporte un blog, un formulaire de contact, un espace "
     "d'administration protégé par mot de passe et une API JSON.",
     "Python, Flask, SQLite, HTML",
     "https://github.com/jules-bee/Portfolio", None, "2026-12"),
    ("Études de déperditions thermiques", "etudes-deperditions",
     "Calcul des déperditions de bâtiments pour optimiser leur performance énergétique.",
     "Dans le cadre de mon alternance chez UEM, je réalise des études de "
     "déperditions thermiques : je calcule la chaleur perdue par un bâtiment "
     "afin de dimensionner correctement son chauffage et d'optimiser sa "
     "performance énergétique.\n\n"
     "Les résultats sont présentés dans des rapports techniques. Pour des "
     "raisons de confidentialité, je ne détaille pas ici les dossiers des clients.",
     "ClimaWin, Pleiades, Revit",              # VÉRIFIER : logiciels réellement utilisés
     None, None, "2025-09"),
    ("Raccordement au réseau de chaleur urbain", "raccordement-reseau-de-chaleur",
     "Études de faisabilité technique pour raccorder des chaufferies à un réseau de chaleur.",
     "Toujours chez UEM, j'étudie la faisabilité technique du raccordement de "
     "chaufferies existantes au réseau de chaleur urbain : puissance à fournir, "
     "contraintes techniques, compatibilité avec l'installation en place.\n\n"
     "Chaque étude donne lieu à un rapport technique. Les données des clients "
     "restent confidentielles.",
     "Réseau de chaleur, Rapports techniques",
     None, None, "2026-01"),                   # VÉRIFIER la date
    ("Installation et maintenance de systèmes CVC", "installation-cvc",
     "Installation complète, dépannage et entretien de systèmes de chauffage, "
     "ventilation et climatisation.",
     "Pendant mon apprentissage chez Duritherm, à Villers-la-Montagne, j'ai "
     "installé des systèmes CVC complets et assuré leur maintenance, préventive "
     "comme curative (dépannage et entretien).\n\n"
     "Cette expérience de chantier me sert aujourd'hui en bureau d'études : je "
     "sais comment une installation est réellement posée et entretenue.",
     "CVC, Chauffage, Ventilation, Climatisation",
     None, None, "2022-06"),
]

# (titre, slug, contenu, publie, cree_le)
# Le contenu accepte le Markdown (listes avec « - », gras avec **mot**).
ARTICLES = [
    ("Du CAP à l'école d'ingénieurs", "du-cap-a-l-ecole-d-ingenieurs",
     "J'ai commencé par un CAP de monteur installateur thermique en alternance "
     "chez Duritherm, puis un bac pro ICCER, un BUT MT2E et aujourd'hui un cycle "
     "ingénieur, toujours en alternance.\n\n"
     "Ce parcours m'a appris à relier le travail sur le terrain et les calculs "
     "en bureau d'études. Quand j'étudie une installation, je sais comment elle "
     "est posée, entretenue et dépannée, et cela m'aide à juger si un résultat "
     "de calcul est réaliste.\n\n"
     "C'est cette double vision que je veux garder dans mon futur métier "
     "d'ingénieur.", 1, "2026-12-12 10:00"),
    ("Comprendre une étude de déperditions thermiques",
     "comprendre-deperditions-thermiques",
     "Un bâtiment perd de la chaleur quand il fait froid dehors : ce sont les "
     "déperditions thermiques. Une étude de déperditions calcule ces pertes pour "
     "savoir quelle puissance de chauffage est nécessaire.\n\n"
     "Les pertes viennent de trois sources principales :\n\n"
     "- les **parois** : murs, toiture, plancher bas ;\n"
     "- les **fenêtres** et portes ;\n"
     "- le **renouvellement de l'air** : ventilation et infiltrations.\n\n"
     "Sans cette étude, on risque de surdimensionner l'installation, ce qui coûte "
     "plus cher et réduit le rendement, ou de la sous-dimensionner, ce qui crée de "
     "l'inconfort.\n\n"
     "Les logiciels de calcul thermique font le travail, mais il faut savoir "
     "vérifier que le résultat est cohérent. C'est là que l'expérience de "
     "chantier est utile.", 1, "2026-12-12 10:30"),
    ("Le réseau de chaleur urbain, comment ça marche ?",
     "reseau-de-chaleur-urbain",
     "Un réseau de chaleur produit la chaleur à un endroit, dans une chaufferie "
     "centrale, et la distribue par des canalisations souterraines à plusieurs "
     "bâtiments.\n\n"
     "Chaque bâtiment raccordé a une **sous-station** : elle transfère la chaleur "
     "du réseau vers son propre circuit de chauffage. Le réseau peut utiliser des "
     "énergies renouvelables ou de récupération, et remplace de nombreuses "
     "chaudières individuelles.\n\n"
     "Avant un raccordement, on étudie sa faisabilité technique. On regarde par "
     "exemple :\n\n"
     "- la puissance à fournir ;\n"
     "- la distance jusqu'au réseau ;\n"
     "- la compatibilité de l'installation de chauffage existante.\n\n"
     "C'est le type d'étude que je réalise en alternance.", 1, "2026-12-12 11:00"),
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
