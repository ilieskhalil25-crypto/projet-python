from pathlib import Path

from traitement.enrichissement import enrichir
from traitement.lecture import charger_csv


def main():
    chemin = Path(__file__).with_name("commandes.csv")
    commandes, rejets = charger_csv(chemin)

    print("Lignes lues :", len(commandes) + sum(rejets.values()))
    print("Commandes retenues :", len(commandes))
    print("Lignes rejetées :", sum(rejets.values()))
    for motif, nombre in rejets.items():
        print(f"  {motif} : {nombre}")

    codes = {commande["code_postal"] for commande in commandes}
    print("Codes postaux à interroger :", len(codes))
    commandes, erreurs, inconnus = enrichir(commandes)
    completes = [c for c in commandes if c["departement"] and c["population"] != ""]
    print(f"Commandes enrichies : {len(completes)}/{len(commandes)}")
    if erreurs:
        print("Échec de l'appel API :", ", ".join(erreurs))
    if inconnus:
        print("Codes postaux inconnus :", ", ".join(inconnus))
    if completes:
        exemple = completes[0]
        print(f"Exemple : {exemple['ville']} ({exemple['departement']}), "
              f"{exemple['population']} habitants")


if __name__ == "__main__":
    main()
