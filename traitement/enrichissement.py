"""Enrichissement des commandes avec l'API Découpage administratif."""

import unicodedata

import requests


URL = "https://geo.api.gouv.fr/communes"


def chercher_communes(code_postal, session):
    """Renvoyer les communes, [] pour un code inconnu et None en cas d'erreur."""
    parametres = {
        "codePostal": code_postal,
        "fields": "nom,codeDepartement,population",
    }
    try:
        reponse = session.get(URL, params=parametres, timeout=20)
        if reponse.status_code != 200:
            return None
        communes = reponse.json()
    except (requests.RequestException, ValueError):
        return None

    if not isinstance(communes, list):
        return None
    for commune in communes:
        if not isinstance(commune, dict) or not isinstance(commune.get("nom"), str):
            return None
    return communes


def nom_comparable(nom):
    """Permettre par exemple de comparer Besancon avec Besançon."""
    texte = unicodedata.normalize("NFD", nom.lower().replace("-", " "))
    return "".join(lettre for lettre in texte if not unicodedata.combining(lettre))


def choisir_commune(communes, ville):
    if len(communes) == 1:
        return communes[0]
    for commune in communes:
        if nom_comparable(commune["nom"]) == nom_comparable(ville):
            return commune
    return {}


def enrichir(commandes):
    """Renvoyer les commandes enrichies, les codes en erreur et les codes inconnus."""
    cache = {}
    with requests.Session() as session:
        for commande in commandes:
            code = commande["code_postal"]
            if code not in cache:
                # Même une erreur ou une liste vide est mémorisée pour ce lancement.
                cache[code] = chercher_communes(code, session)

    resultat = []
    for commande in commandes:
        communes = cache[commande["code_postal"]] or []
        commune = choisir_commune(communes, commande["ville"])
        ligne = commande.copy()
        ligne["departement"] = commune.get("codeDepartement", "")
        ligne["population"] = commune.get("population", "")
        resultat.append(ligne)

    erreurs = [code for code in cache if cache[code] is None]
    inconnus = [code for code in cache if cache[code] == []]
    return resultat, erreurs, inconnus
