"""Étapes 3 et 4 — Les pages publiques du portfolio.

Une route = une URL + une fonction qui RENVOIE la réponse. Ici, presque
toujours : render_template("gabarit.html", variable=valeur, ...).
Le gabarit (dossier templates/) est fourni : il attend des variables
précises, listées en tête de chaque fichier HTML et dans le sujet.

La route accueil() est écrite : elle sert de modèle.
"""
from xml.sax.saxutils import escape

from flask import (Blueprint, Response, abort, current_app, flash, redirect,
                   render_template, request, url_for)
from markupsafe import Markup

import db
from a_faire import AFaire
from outils import (extraire_resume, markdown_vers_html, paginer,
                    temps_de_lecture, valider_contact)

pages = Blueprint("pages", __name__)


@pages.route("/")
def accueil():
    return render_template(
        "accueil.html",
        projets=db.lister_projets(limite=3),
        articles=db.lister_articles(limite=3),
    )


@pages.route("/cv")
def cv():
    """Gabarit cv.html ; variables : experiences (catégorie "pro"),
    formations (catégorie "formation"), competences (le dict de
    competences_par_categorie)."""
    # À FAIRE (étape 3)
    return render_template("cv.html",experiences=db.lister_experiences("pro"),formations=db.lister_experiences("formation"),competences=db.competences_par_categorie(),)


@pages.route("/projets")
def projets():
    """Gabarit projets.html ; variables : projets, technologies (toutes,
    pour les boutons de filtre), techno (le filtre choisi, ou None).
    Le filtre arrive dans l'URL :  /projets?techno=Flask"""
    # À FAIRE (étape 3)
    # Indice : request.args.get("techno") renvoie la valeur, ou None si elle est absente.
    techno = request.args.get("techno")
    return render_template("projets.html",projets=db.lister_projets(techno=techno),technologies=db.toutes_technologies(),techno=techno,)


@pages.route("/projets/<slug>")
def projet(slug):
    """Gabarit projet.html ; variable : projet. Projet inconnu → 404."""
    # À FAIRE (étape 3)
    # Indice : abort(404) interrompt la fonction et renvoie la page « introuvable ».
    le_projet = db.projet_par_slug(slug)
    if le_projet is None:
        abort(404)
    return render_template("projet.html", projet=le_projet)


@pages.route("/blog")
def blog():
    page = request.args.get("page", 1, type=int)
    q = request.args.get("q", "").strip()
    etiquette = request.args.get("etiquette", "").strip()
    par_page = current_app.config["ARTICLES_PAR_PAGE"]

    nb_articles = db.compter_articles(recherche=q, etiquette=etiquette)
    pagination = paginer(nb_articles, page, par_page)

    les_articles = db.lister_articles(
        limite=par_page, decalage=pagination["decalage"],
        recherche=q, etiquette=etiquette,
    )
    for cet_article in les_articles:
        cet_article["etiquettes"] = db.etiquettes_de_article(cet_article["id"])

    return render_template(
        "blog.html", articles=les_articles, pagination=pagination,
        q=q, etiquette=etiquette, etiquettes=db.toutes_etiquettes(),
    )


@pages.route("/blog/<slug>")
def article(slug):
    cet_article = db.article_par_slug(slug)
    if cet_article is None:
        abort(404)
    db.incrementer_vues(cet_article["id"])
    minutes = temps_de_lecture(cet_article["contenu"])
    contenu_html = Markup(markdown_vers_html(cet_article["contenu"]))
    return render_template(
        "article.html", article=cet_article, minutes=minutes,
        contenu_html=contenu_html,
        etiquettes=db.etiquettes_de_article(cet_article["id"]),
    )


@pages.route("/contact", methods=["GET", "POST"])
def contact():
    """Gabarit contact.html ; variables : erreurs (dict) et valeurs (ce que
    le visiteur a déjà tapé, pour ne pas lui faire tout retaper).

    GET  : formulaire vide (erreurs = {}, valeurs = {}).
    POST : valider_contact(request.form)
           - erreurs → on réaffiche le formulaire, avec le code HTTP 400 ;
           - sinon   → ajouter_message(...) avec les valeurs SANS les espaces
             autour, flash("Merci, votre message a bien été envoyé.", "succes"),
             puis redirect vers la page de contact (GET).
    Anti-robot : le formulaire contient un champ caché « site_web » qu'un
    humain ne voit pas. S'il est rempli, faites comme si tout allait bien
    (même flash, même redirection) mais N'ENREGISTREZ RIEN.
    """
    # À FAIRE (étape 4)
    # Indice : Une réponse avec un code : return render_template(...), 400
    #          Le motif « POST → redirect → GET » évite qu'un F5 renvoie le formulaire une 2e fois.
    if request.method == "GET":
        return render_template("contact.html", erreurs={}, valeurs={})

    # POST : on récupère ce que le visiteur a tapé, sans les espaces autour
    valeurs = {
        "nom": request.form.get("nom", "").strip(),
        "email": request.form.get("email", "").strip(),
        "sujet": request.form.get("sujet", "").strip(),
        "message": request.form.get("message", "").strip(),
    }

    # Anti-robot : si le champ caché est rempli, on fait semblant sans rien enregistrer
    if request.form.get("site_web", "") != "":
        flash("Merci, votre message a bien été envoyé.", "succes")
        return redirect(url_for("pages.contact"))

    erreurs = valider_contact(request.form)
    if erreurs:
        return render_template("contact.html", erreurs=erreurs, valeurs=valeurs), 400

    db.ajouter_message(valeurs["nom"], valeurs["email"], valeurs["sujet"], valeurs["message"])
    flash("Merci, votre message a bien été envoyé.", "succes")
    return redirect(url_for("pages.contact"))

@pages.route("/flux.xml")
def flux():
    elements = ""
    for cet_article in db.lister_articles(limite=10):
        lien = url_for("pages.article", slug=cet_article["slug"], _external=True)
        elements += (
            "<item>"
            "<title>" + escape(cet_article["titre"]) + "</title>"
            "<link>" + escape(lien) + "</link>"
            "<description>" + escape(extraire_resume(cet_article["contenu"])) + "</description>"
            "</item>"
        )
    accueil_url = url_for("pages.accueil", _external=True)
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<rss version="2.0"><channel>'
        "<title>Mon portfolio</title>"
        "<link>" + escape(accueil_url) + "</link>"
        "<description>Derniers articles</description>"
        + elements +
        "</channel></rss>"
    )
    return Response(xml, mimetype="application/rss+xml")