# Point d'entrée : enchaîne les étapes et affiche le bilan

from traitement.lecture import charger_csv, resume_colonnes, nettoyer
from traitement.enrichissement import enrichir
from traitement.analyse import analyser
from traitement.export import ecrire_csv, ecrire_json, construire_bilan


def main():
    # Étape 1 : lire et explorer
    df = charger_csv("donnees.csv")
    lignes_lues = len(df)
    dimensions, types, valeurs_manquantes = resume_colonnes(df)
    print("Dimensions :", dimensions)
    print("Types des colonnes :")
    print(types)
    print("Valeurs manquantes :")
    print(valeurs_manquantes)

    # Étape 2 : nettoyer
    df_propre, rejets = nettoyer(df)

    # Étape 3 : enrichir avec l'API
    df_enrichi, appels_api, sans_resultat = enrichir(df_propre)

    # Étape 4 : analyser
    resultats = analyser(df_enrichi)
    resultats["siren_sans_resultat"] = sans_resultat

    # Étape 5 : écrire les sorties
    lignes_retenues = len(df_enrichi)
    ecrire_csv(df_enrichi, "rapport.csv")
    ecrire_json("rapport.json", "donnees.csv", lignes_lues, lignes_retenues,
                rejets, appels_api, resultats)

    # Affichage console
    print()
    for ligne in construire_bilan(lignes_lues, lignes_retenues, rejets, resultats):
        print(ligne)
    print("Appels API :", appels_api)
    print("SIREN sans résultat :", len(sans_resultat))
    print("Clients dont la ville diffère du siège :", resultats["nb_ville_differente"],
          "sur", resultats["nb_clients_compares"])
    print("Fichiers écrits : rapport.csv, rapport.json")


if __name__ == "__main__":
    main()