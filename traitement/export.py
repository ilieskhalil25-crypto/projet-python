# Étape 5 : écrire les sorties (CSV, JSON) et préparer le bilan de la console

import json


def ecrire_csv(df, chemin):
    # Écrit le tableau dans un fichier CSV, sans la colonne d'index.
    df.to_csv(chemin, index=False, encoding="utf-8")


def ecrire_json(chemin, source, lignes_lues, lignes_retenues, rejets, appels_api, resultats):
    # Écrit le rapport JSON demandé par les consignes.
    rapport = {
        "source": source,
        "lignes_lues": lignes_lues,
        "lignes_retenues": lignes_retenues,
        "rejets": rejets,
        "appels_api": appels_api,
        "resultats": resultats
    }
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(rapport, f, indent=2, ensure_ascii=False)


def construire_bilan(lignes_lues, lignes_retenues, rejets, resultats):
    # Renvoie la liste des lignes à afficher dans la console (ne fait aucun print).
    lignes = []
    nb_rejetees = lignes_lues - lignes_retenues
    taux = round(nb_rejetees / lignes_lues * 100, 1)

    lignes.append("Lignes lues : " + str(lignes_lues))
    lignes.append("Lignes retenues : " + str(lignes_retenues))
    lignes.append("Lignes rejetées : " + str(nb_rejetees))
    for motif, nombre in rejets.items():
        lignes.append("  - " + motif + " : " + str(nombre))
    lignes.append("Taux de rejet : " + str(taux) + " %")

    lignes.append("Top 5 des codes NAF par chiffre d'affaires :")
    for i, ligne in enumerate(resultats["top5_naf"]):
        lignes.append("  " + str(i + 1) + ". " + ligne["code_naf"] + " : " + str(ligne["ca"]))
    return lignes


if __name__ == "__main__":
    import pandas as pd

    test = pd.DataFrame({"siren": ["111111111"], "montant_facture": [100.0]})
    ecrire_csv(test, "test_rapport.csv")
    resultats = {"top5_naf": [{"code_naf": "70.10Z", "ca": 400.0}]}
    ecrire_json("test_rapport.json", "donnees.csv", 10, 8, {"doublon": 2}, 5, resultats)
    for ligne in construire_bilan(10, 8, {"doublon": 2}, resultats):
        print(ligne)