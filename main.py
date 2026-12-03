from pathlib import Path

from traitement.lecture import charger_csv


def main():
    chemin = Path(__file__).with_name("commandes.csv")
    commandes, rejets = charger_csv(chemin)

    print("Lignes lues :", len(commandes) + sum(rejets.values()))
    print("Commandes retenues :", len(commandes))
    print("Lignes rejetées :", sum(rejets.values()))
    for motif, nombre in rejets.items():
        print(f"  {motif} : {nombre}")


if __name__ == "__main__":
    main()
