"""Lecture et validation des commandes dans l'ordre du fichier."""

import csv
from math import isfinite


def nettoyer(ligne, references):
    """Renvoyer la commande ou le premier motif de rejet rencontré."""
    reference = (ligne["reference"] or "").strip()
    client = (ligne["client"] or "").strip()
    ville = (ligne["ville"] or "").strip().title()
    if not reference or not client or not ville:
        return None, "champ_vide"

    code = (ligne["code_postal"] or "").strip()
    if len(code) != 5 or not code.isascii() or not code.isdigit():
        return None, "code_postal"

    try:
        quantite = int(ligne["quantite"])
    except (ValueError, TypeError):
        return None, "quantite"
    if quantite <= 0:
        return None, "quantite"

    try:
        prix = float(ligne["prix_unitaire"])
    except (ValueError, TypeError):
        return None, "prix"
    if not isfinite(prix) or prix <= 0:
        return None, "prix"

    if reference in references:
        return None, "doublon"

    return {
        "reference": reference,
        "client": client,
        "ville": ville,
        "code_postal": code,
        "produit": ligne["produit"],
        "date": ligne["date"],
        "quantite": quantite,
        "prix_unitaire": prix,
        "total": round(quantite * prix, 2),
    }, None


def charger_csv(chemin):
    commandes = []
    references = set()
    rejets = {"champ_vide": 0, "code_postal": 0, "quantite": 0, "prix": 0, "doublon": 0}
    with open(chemin, encoding="utf-8-sig", newline="") as fichier:
        for ligne in csv.DictReader(fichier):
            commande, motif = nettoyer(ligne, references)
            if motif:
                rejets[motif] += 1
            else:
                references.add(commande["reference"])
                commandes.append(commande)
    return commandes, rejets
