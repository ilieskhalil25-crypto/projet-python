# Étape 3 : enrichir les clients avec l'API Recherche d'entreprises

import requests

URL = "https://recherche-entreprises.api.gouv.fr/search"


def chercher_entreprise(siren):
    # Interroge l'API pour un SIREN. Renvoie le premier résultat ou None.
    reponse = None
    for essai in range(3):  # jusqu'à 3 tentatives si le réseau est lent
        try:
            reponse = requests.get(URL, params={"q": siren}, timeout=5)
            break
        except requests.exceptions.RequestException:  # ajout hors cours
            reponse = None
    if reponse is None or reponse.status_code != 200:
        return None
    donnees = reponse.json()
    if len(donnees["results"]) == 0:  # l'API répond, mais ne connaît pas ce SIREN
        return None
    resultat = donnees["results"][0]
    # Fiche vide (nom absent) ou autre SIREN que celui demandé : pas de résultat
    if resultat.get("siren") != siren or resultat.get("nom_complet") is None:
        return None
    return resultat


def extraire_infos(entreprise):
    # Garde les 3 informations utiles. Valeurs vides si entreprise vaut None.
    infos = {"code_naf": None, "commune_siege": None, "tranche_effectif": None}
    if entreprise is None:
        return infos
    infos["code_naf"] = entreprise.get("activite_principale")
    infos["tranche_effectif"] = entreprise.get("tranche_effectif_salarie")
    siege = entreprise.get("siege")
    if siege is not None:
        infos["commune_siege"] = siege.get("libelle_commune")
    return infos


def enrichir(df):
    # Ajoute code_naf, commune_siege et tranche_effectif au tableau.
    # Renvoie (tableau enrichi, nombre d'appels API, liste des SIREN sans résultat).
    infos_par_siren = {}  # un SIREN -> ses infos : une seule requête par SIREN
    appels = 0
    sans_resultat = []

    for siren in df["siren"]:
        if siren not in infos_par_siren:
            entreprise = chercher_entreprise(siren)
            appels = appels + 1
            if entreprise is None:
                sans_resultat.append(siren)
            infos_par_siren[siren] = extraire_infos(entreprise)

    codes_naf = []
    communes = []
    tranches = []
    for siren in df["siren"]:
        infos = infos_par_siren[siren]
        codes_naf.append(infos["code_naf"])
        communes.append(infos["commune_siege"])
        tranches.append(infos["tranche_effectif"])

    df["code_naf"] = codes_naf
    df["commune_siege"] = communes
    df["tranche_effectif"] = tranches
    return df, appels, sans_resultat


if __name__ == "__main__":
    import pandas as pd

    test = pd.DataFrame({
        "siren": ["452318907", "452318907", "552032534", "552032534", "123456789"],
        "montant_facture": [100.0, 250.5, 80.0, 40.0, 60.0],
    })
    resultat, nb_appels, inconnus = enrichir(test)
    print(resultat)
    print("Appels API :", nb_appels)
    print("SIREN sans résultat :", inconnus)