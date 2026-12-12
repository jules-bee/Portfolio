"""Tests des extensions."""
import db
from outils import markdown_vers_html, valider_projet


def publier(client_admin, titre, contenu, etiquettes=""):
    client_admin.post("/admin/articles/nouveau", data={
        "titre": titre, "contenu": contenu, "publie": "on",
        "etiquettes": etiquettes,
    })


def test_flux_rss(client_admin):
    reponse = client_admin.get("/flux.xml")
    assert reponse.status_code == 200
    assert "<rss" in reponse.get_data(as_text=True)


def test_recherche(client_admin):
    publier(client_admin, "Article cherche", "contient motuniquexyz dedans")
    trouve = client_admin.get("/blog?q=motuniquexyz").get_data(as_text=True)
    absent = client_admin.get("/blog?q=zzzintrouvable").get_data(as_text=True)
    assert "Article cherche" in trouve
    assert "Article cherche" not in absent


def test_vues(client_admin):
    publier(client_admin, "Test vues", "Contenu")
    client_admin.get("/blog/test-vues")
    client_admin.get("/blog/test-vues")
    assert db.article_par_slug("test-vues")["vues"] == 2


def test_markdown():
    assert "<strong>gras</strong>" in markdown_vers_html("**gras**")
    sortie = markdown_vers_html("<script>alert(1)</script>")
    assert "<script>" not in sortie


def test_limite_connexion(client):
    for _ in range(5):
        client.post("/admin/connexion", data={"identifiant": "x", "mot_de_passe": "y"})
    reponse = client.post("/admin/connexion", data={"identifiant": "x", "mot_de_passe": "y"})
    assert reponse.status_code == 429


def test_csrf(client_admin):
    client_admin.application.config["CSRF_FORCE"] = True
    sans_jeton = client_admin.post("/admin/messages/1/lu")
    assert sans_jeton.status_code == 400
    with client_admin.session_transaction() as session:
        session["csrf"] = "abc"
    avec_jeton = client_admin.post("/admin/messages/1/lu", data={"csrf": "abc"})
    assert avec_jeton.status_code != 400


def test_etiquettes(client_admin):
    publier(client_admin, "Article etiquete", "Contenu", etiquettes="python, sql")
    avec = client_admin.get("/blog?etiquette=python").get_data(as_text=True)
    sans = client_admin.get("/blog?etiquette=zzz").get_data(as_text=True)
    assert "Article etiquete" in avec
    assert "Article etiquete" not in sans


def test_valider_projet():
    assert valider_projet({"titre": "T", "resume": "R", "description": "D",
                           "date": "2026-12"}) == {}
    assert "date" in valider_projet({"titre": "T", "resume": "R",
                                     "description": "D", "date": "2026-13"})


def test_gestion_projets(client_admin):
    client_admin.post("/admin/projets/nouveau", data={
        "titre": "Projet test ext", "resume": "R", "description": "D",
        "technologies": "Python", "date": "2026-12",
    })
    ce_projet = db.projet_par_slug("projet-test-ext")
    assert ce_projet is not None
    client_admin.post(f"/admin/projets/{ce_projet['id']}/supprimer")
    assert db.projet_par_slug("projet-test-ext") is None


