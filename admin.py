"""Étape 5 — L'espace d'administration (adresse /admin/...).

Vous seul(e) devez pouvoir écrire un article ou lire vos messages.
Principe :
  1. /admin/connexion vérifie l'identifiant et le mot de passe ;
  2. s'ils sont bons, on écrit session["admin"] = identifiant. Flask range
     la session dans un cookie SIGNÉ avec la clé secrète : le visiteur peut
     le lire mais pas le falsifier ;
  3. chaque route protégée porte le décorateur @login_requis (fourni), qui
     renvoie vers /admin/connexion si session ne contient pas "admin".

Les routes qui MODIFIENT quelque chose n'acceptent que POST : un simple
lien (GET) ne doit jamais pouvoir supprimer un article.
"""
import secrets
import time
from functools import wraps

from flask import (Blueprint, abort, current_app, flash, redirect,
                   render_template, request, session, url_for)
from werkzeug.security import check_password_hash

import db
from a_faire import AFaire
from outils import liste_technologies, valider_projet

admin = Blueprint("admin", __name__)

# --------------------------------------------------------------------------
# Extensions : jeton CSRF et limite des tentatives de connexion
# --------------------------------------------------------------------------
def jeton_csrf():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]


@admin.app_context_processor
def injecter_csrf():
    return {"csrf_token": jeton_csrf}


@admin.before_request
def verifier_csrf():
    """Chaque POST de l'administration doit porter le jeton de la session."""
    if request.method != "POST":
        return None
    if current_app.testing and not current_app.config.get("CSRF_FORCE"):
        return None   # les tests fournis n'envoient pas de jeton
    attendu = session.get("csrf")
    envoye = request.form.get("csrf", "")
    if not attendu or not secrets.compare_digest(envoye.encode(), attendu.encode()):
        abort(400)


MAX_ECHECS = 5
DUREE_BLOCAGE = 300   # secondes


def _echecs():
    return current_app.extensions.setdefault("echecs_connexion", {})


def est_bloque(adresse):
    info = _echecs().get(adresse)
    if info is None:
        return False
    nombre, dernier = info
    if time.time() - dernier > DUREE_BLOCAGE:
        del _echecs()[adresse]
        return False
    return nombre >= MAX_ECHECS


def noter_echec(adresse):
    nombre = _echecs().get(adresse, (0, 0))[0]
    _echecs()[adresse] = (nombre + 1, time.time())

# --------------------------------------------------------------------------
# Fourni
# --------------------------------------------------------------------------
def login_requis(vue):
    """Décorateur : la route n'est accessible qu'une fois connecté.

    Un décorateur est une fonction qui reçoit une fonction et en renvoie
    une autre, qui « l'enveloppe ». Écrire @login_requis au-dessus d'une
    route revient à écrire  route = login_requis(route).
    """
    @wraps(vue)
    def vue_protegee(*args, **kwargs):
        if "admin" not in session:
            return redirect(url_for("admin.connexion", suivant=request.path))
        return vue(*args, **kwargs)
    return vue_protegee


@admin.route("/deconnexion", methods=["POST"])
def deconnexion():
    session.clear()
    flash("Vous êtes déconnecté(e).", "info")
    return redirect(url_for("pages.accueil"))


@admin.route("/messages")
@login_requis
def messages():
    return render_template("admin/messages.html", messages=db.lister_messages())


# --------------------------------------------------------------------------
# À écrire
# --------------------------------------------------------------------------
def verifier_admin(identifiant, mot_de_passe):
    """True si le couple identifiant / mot de passe est celui de la table
    admin. Le mot de passe stocké est un HACHAGE : on ne le compare pas
    avec ==, on appelle check_password_hash(hachage, mot_de_passe)."""
    # Indice : db.requete(...) renvoie None si la table admin est vide : renvoyez alors False.
    ligne = db.requete("SELECT * FROM admin WHERE id = 1", une=True)
    if ligne is None:
        return False
    if ligne["identifiant"] != identifiant:
        return False
    return check_password_hash(ligne["mot_de_passe_hash"], mot_de_passe)


@admin.route("/connexion", methods=["GET", "POST"])
def connexion():
    if request.method == "GET":
        return render_template("admin/connexion.html")

    adresse = request.remote_addr
    if est_bloque(adresse):
        flash("Trop de tentatives. Réessayez dans quelques minutes.", "erreur")
        return render_template("admin/connexion.html"), 429

    identifiant = request.form.get("identifiant", "")
    mot_de_passe = request.form.get("mot_de_passe", "")

    if verifier_admin(identifiant, mot_de_passe):
        _echecs().pop(adresse, None)
        session["admin"] = identifiant
        flash("Bienvenue !", "succes")
        suivant = request.args.get("suivant", "")
        if suivant.startswith("/admin/"):
            return redirect(suivant)
        return redirect(url_for("admin.tableau"))

    noter_echec(adresse)
    flash("Identifiant ou mot de passe incorrect.", "erreur")
    return render_template("admin/connexion.html"), 401


@admin.route("/")
@login_requis
def tableau():
    """Gabarit admin/tableau.html ; variables : nb_publies, nb_brouillons,
    nb_non_lus (trois entiers)."""
    # Indice : Brouillons = tous les articles moins les publiés.
    nb_publies = db.compter_articles(True)
    nb_total = db.compter_articles(False)
    nb_brouillons = nb_total - nb_publies
    nb_non_lus = db.compter_messages_non_lus()
    return render_template(
        "admin/tableau.html",
        nb_publies=nb_publies,
        nb_brouillons=nb_brouillons,
        nb_non_lus=nb_non_lus,
    )


@admin.route("/articles")
@login_requis
def articles():
    """Gabarit admin/articles.html ; variable : articles (TOUS, brouillons compris)."""
    tous = db.lister_articles(publies_seulement=False)
    return render_template("admin/articles.html", articles=tous)


def lire_formulaire_article(formulaire):
    """Lit le formulaire d'article ; renvoie (valeurs, erreurs).

    valeurs = {"titre": ..., "contenu": ... (sans espaces autour),
               "publie": True si la case "publie" est cochée}
    erreurs : "titre" → "Le titre est obligatoire." si vide ;
              "contenu" → "Le contenu est obligatoire." si vide.
    Une case à cocher non cochée n'est PAS envoyée par le navigateur.
    """
    valeurs = {
        "titre": formulaire.get("titre", "").strip(),
        "contenu": formulaire.get("contenu", "").strip(),
        "publie": "publie" in formulaire,
    }
    erreurs = {}
    if valeurs["titre"] == "":
        erreurs["titre"] = "Le titre est obligatoire."
    if valeurs["contenu"] == "":
        erreurs["contenu"] = "Le contenu est obligatoire."
    return valeurs, erreurs


@admin.route("/articles/nouveau", methods=["GET", "POST"])
@login_requis
def nouvel_article():
    """Gabarit admin/article_form.html ; variables : valeurs, erreurs,
    article (None ici : c'est une création).

    GET : formulaire vide. POST : lire_formulaire_article ; erreurs → même
    gabarit, code 400 ; sinon creer_article, flash("Article créé.", "succes"),
    redirect vers la liste des articles d'administration.
    """
    if request.method == "GET":
        valeurs = {"titre": "", "contenu": "", "publie": False, "etiquettes": ""}
        return render_template(
            "admin/article_form.html", valeurs=valeurs, erreurs={}, article=None
        )

    valeurs, erreurs = lire_formulaire_article(request.form)
    valeurs["etiquettes"] = request.form.get("etiquettes", "")
    if erreurs:
        return render_template(
            "admin/article_form.html", valeurs=valeurs, erreurs=erreurs, article=None
        ), 400

    id_cree = db.creer_article(valeurs["titre"], valeurs["contenu"], valeurs["publie"])
    db.definir_etiquettes(id_cree, liste_technologies(valeurs["etiquettes"]))
    flash("Article créé.", "succes")
    return redirect(url_for("admin.articles"))


@admin.route("/articles/<int:id_article>/modifier", methods=["GET", "POST"])
@login_requis
def modifier_article(id_article):
    """Même gabarit que nouvel_article, avec article = l'article modifié.
    Article inconnu → 404. GET : le formulaire pré-rempli (valeurs = titre,
    contenu, publie de l'article). POST : comme nouvel_article, mais
    modifier_article et flash("Article modifié.", "succes")."""
    cet_article = db.article_par_id(id_article)
    if cet_article is None:
        abort(404)

    if request.method == "GET":
        valeurs = {
            "titre": cet_article["titre"],
            "contenu": cet_article["contenu"],
            "publie": bool(cet_article["publie"]),
            "etiquettes": ", ".join(db.etiquettes_de_article(id_article)),
        }
        return render_template(
            "admin/article_form.html", valeurs=valeurs, erreurs={}, article=cet_article
        )

    valeurs, erreurs = lire_formulaire_article(request.form)
    valeurs["etiquettes"] = request.form.get("etiquettes", "")
    if erreurs:
        return render_template(
            "admin/article_form.html", valeurs=valeurs, erreurs=erreurs, article=cet_article
        ), 400

    db.modifier_article(id_article, valeurs["titre"], valeurs["contenu"], valeurs["publie"])
    db.definir_etiquettes(id_article, liste_technologies(valeurs["etiquettes"]))
    flash("Article modifié.", "succes")
    return redirect(url_for("admin.articles"))


@admin.route("/articles/<int:id_article>/supprimer", methods=["POST"])
@login_requis
def supprimer_article(id_article):
    """POST seulement. Article inconnu → 404 ; sinon supprimer_article,
    flash("Article supprimé.", "succes"), redirect vers la liste."""
    if db.article_par_id(id_article) is None:
        abort(404)
    db.supprimer_article(id_article)
    flash("Article supprimé.", "succes")
    return redirect(url_for("admin.articles"))


@admin.route("/messages/<int:id_message>/lu", methods=["POST"])
@login_requis
def message_lu(id_message):
    """POST seulement. Message inconnu → 404 ; sinon marquer_lu puis
    redirect vers la liste des messages (pas de flash)."""
    if not db.marquer_lu(id_message):
        abort(404)
    return redirect(url_for("admin.messages"))

# --------------------------------------------------------------------------
# Extension : gérer les projets
# --------------------------------------------------------------------------
CHAMPS_PROJET = ["titre", "resume", "description", "technologies",
                 "lien_code", "lien_demo", "date"]


def lire_formulaire_projet(formulaire):
    valeurs = {}
    for champ in CHAMPS_PROJET:
        valeurs[champ] = formulaire.get(champ, "").strip()
    return valeurs, valider_projet(valeurs)


@admin.route("/projets")
@login_requis
def projets():
    return render_template("admin/projets.html", projets=db.lister_projets())


@admin.route("/projets/nouveau", methods=["GET", "POST"])
@login_requis
def nouveau_projet():
    if request.method == "GET":
        valeurs = {champ: "" for champ in CHAMPS_PROJET}
        return render_template(
            "admin/projet_form.html", valeurs=valeurs, erreurs={}, projet=None
        )

    valeurs, erreurs = lire_formulaire_projet(request.form)
    if erreurs:
        return render_template(
            "admin/projet_form.html", valeurs=valeurs, erreurs=erreurs, projet=None
        ), 400

    db.creer_projet(valeurs)
    flash("Projet créé.", "succes")
    return redirect(url_for("admin.projets"))


@admin.route("/projets/<int:id_projet>/modifier", methods=["GET", "POST"])
@login_requis
def modifier_un_projet(id_projet):
    ce_projet = db.projet_par_id(id_projet)
    if ce_projet is None:
        abort(404)

    if request.method == "GET":
        valeurs = {}
        for champ in CHAMPS_PROJET:
            valeurs[champ] = ce_projet[champ] or ""
        return render_template(
            "admin/projet_form.html", valeurs=valeurs, erreurs={}, projet=ce_projet
        )

    valeurs, erreurs = lire_formulaire_projet(request.form)
    if erreurs:
        return render_template(
            "admin/projet_form.html", valeurs=valeurs, erreurs=erreurs, projet=ce_projet
        ), 400

    db.modifier_projet(id_projet, valeurs)
    flash("Projet modifié.", "succes")
    return redirect(url_for("admin.projets"))


@admin.route("/projets/<int:id_projet>/supprimer", methods=["POST"])
@login_requis
def supprimer_un_projet(id_projet):
    if db.projet_par_id(id_projet) is None:
        abort(404)
    db.supprimer_projet(id_projet)
    flash("Projet supprimé.", "succes")
    return redirect(url_for("admin.projets"))