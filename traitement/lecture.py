import pandas as pd


def charger_csv(chemin):
    df = pd.read_csv(chemin, encoding="utf-8",
                     dtype={"siren": str, "code_postal": str})
    return df


def resume_colonnes(df):
    dimensions = df.shape
    types = df.dtypes
    valeurs_manquantes = df.isna().sum()
    return dimensions, types, valeurs_manquantes


def nettoyer(df):
    rejets = {}

    # Supprimer les champs obligatoires vides
    avant = len(df)
    df = df.dropna(subset=["raison_sociale", "ville", "date_facture"])
    rejets["champ_vide"] = avant - len(df)

    # Verifier les SIREN
    siren = df["siren"]
    valides = (siren.str.len() == 9) & (siren == siren.str.replace(r"\D", "", regex=True))
    rejets["siren_invalide"] = len(df[~valides])
    df = df[valides]

    # Supprimer les montants vides
    vides = df["montant_facture"].isna()
    rejets["montant_vide"] = len(df[vides])
    df = df[~vides]

    # Convertir les montants en nombres
    df["montant_facture"] = pd.to_numeric(df["montant_facture"], errors="coerce")

    # Supprimer les montants illisibles
    illisibles = df["montant_facture"].isna()
    rejets["montant_illisible"] = len(df[illisibles])
    df = df[~illisibles]

    # Supprimer les montants negatifs
    negatifs = df["montant_facture"] < 0
    rejets["montant_negatif"] = len(df[negatifs])
    df = df[~negatifs]

    # Supprimer les montants nuls
    nuls = df["montant_facture"] == 0
    rejets["montant_nul"] = len(df[nuls])
    df = df[~nuls]

    # Normaliser les textes
    df["raison_sociale"] = df["raison_sociale"].str.strip().str.title()
    df["ville"] = df["ville"].str.strip().str.title()

    # Supprimer les doublons
    avant = len(df)
    df = df.drop_duplicates(subset=["siren", "date_facture", "montant_facture"])
    rejets["doublon"] = avant - len(df)

    return df, rejets


if __name__ == "__main__":
    df = charger_csv("donnees.csv")
    print(df.head())

    dimensions, types, valeurs_manquantes = resume_colonnes(df)

    print("Dimensions du tableau :")
    print(dimensions)

    print("Types des colonnes :")
    print(types)

    print("Valeurs manquantes :")
    print(valeurs_manquantes)

    df_propre, rejets = nettoyer(df)

    print("Lignes lues :", len(df))
    print("Lignes retenues :", len(df_propre))
    print("Lignes rejetees :", len(df) - len(df_propre))
    print("Motifs des rejets :", rejets)
