# Étape 4 : analyser les clients enrichis

import numpy as np
import pandas as pd


def normaliser_ville(serie):
    # Met les villes en minuscules, sans espaces autour, sans accents ni tirets,
    # pour pouvoir comparer la ville du fichier et la commune de l'API.
    serie = serie.str.lower().str.strip()
    serie = serie.str.replace("é", "e").str.replace("è", "e").str.replace("ê", "e")
    serie = serie.str.replace("à", "a").str.replace("â", "a")
    serie = serie.str.replace("î", "i").str.replace("ï", "i")
    serie = serie.str.replace("ô", "o").str.replace("û", "u").str.replace("ù", "u")
    serie = serie.str.replace("ç", "c").str.replace("-", " ")
    return serie


def analyser(df):
    # Reçoit le tableau nettoyé et enrichi. Renvoie un dictionnaire de résultats.
    resultats = {}

    # 1) groupby : chiffre d'affaires par code NAF, trié du plus grand au plus petit
    ca_par_naf = df.groupby("code_naf")["montant_facture"].sum()
    ca_par_naf = ca_par_naf.sort_values(ascending=False)
    resultats["ca_par_naf"] = {}
    for code, total in ca_par_naf.items():
        resultats["ca_par_naf"][code] = round(float(total), 2)

    # 2) groupby avec agg : total, moyenne et nombre de clients par tranche d'effectif
    par_tranche = df.groupby("tranche_effectif").agg(
        total=("montant_facture", "sum"),
        moyenne=("montant_facture", "mean"),
        nb_clients=("siren", "nunique")
    )
    resultats["stats_par_tranche"] = {}
    for tranche in df["tranche_effectif"].dropna().unique():
        ligne = par_tranche.loc[tranche]
        resultats["stats_par_tranche"][tranche] = {
            "total": round(float(ligne["total"]), 2),
            "moyenne": round(float(ligne["moyenne"]), 2),
            "nb_clients": int(ligne["nb_clients"])
        }

    # 3) NumPy : médiane, 1er et 3e quartile des montants facturés
    montants = df["montant_facture"].values
    resultats["mediane"] = round(float(np.median(montants)), 2)
    resultats["q1"] = round(float(np.percentile(montants, 25)), 2)
    resultats["q3"] = round(float(np.percentile(montants, 75)), 2)
    resultats["moyenne"] = round(float(montants.mean()), 2)

    # 4) classement : les 5 codes NAF qui rapportent le plus
    resultats["top5_naf"] = []
    for code, total in ca_par_naf.head(5).items():
        resultats["top5_naf"].append({"code_naf": code, "ca": round(float(total), 2)})

    # 5) clients dont la ville du fichier est différente de la commune du siège
    clients = df.drop_duplicates(subset=["siren"])          # un client = un SIREN
    clients = clients.dropna(subset=["commune_siege"])      # on garde ceux que l'API a trouvés
    ville_norm = normaliser_ville(clients["ville"])
    commune_norm = normaliser_ville(clients["commune_siege"])
    ecarts = clients[ville_norm != commune_norm]
    resultats["nb_ville_differente"] = len(ecarts)
    resultats["nb_clients_compares"] = len(clients)

    # 3 exemples pour le README
    trois = ecarts.head(3)
    resultats["exemples_ecarts"] = []
    for i in range(len(trois)):
        resultats["exemples_ecarts"].append({
            "raison_sociale": trois["raison_sociale"].values[i],
            "ville": trois["ville"].values[i],
            "commune_siege": trois["commune_siege"].values[i]
        })

    return resultats


if __name__ == "__main__":
    test = pd.DataFrame({
        "raison_sociale": ["Alpha Sas", "Alpha Sas", "Beta Sa", "Gamma Sarl", "Delta Sa", "Eps Sas"],
        "siren": ["111111111", "111111111", "222222222", "333333333", "444444444", "555555555"],
        "ville": ["Paris", "Paris", "Lyon", "Orleans", "Nice", "Brest"],
        "montant_facture": [100.0, 300.0, 250.0, 80.0, 500.0, 40.0],
        "code_naf": ["70.10Z", "70.10Z", "62.01Z", "62.01Z", "47.11B", None],
        "commune_siege": ["PARIS", "PARIS", "VILLEURBANNE", "ORLÉANS", "NICE", None],
        "tranche_effectif": ["42", "42", "11", "11", "03", None]
    })
    print(analyser(test))