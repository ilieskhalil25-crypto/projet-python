# Analyse de commandes — Étapes 1 et 2

Avec Python 3.12, ouvrir un terminal à la racine du projet. Dans un environnement virtuel actif, lancer les deux commandes suivantes.

    python -m pip install -r requirements.txt
    python main.py

Une connexion Internet est nécessaire pour récupérer les données des communes. Aucune clé API n'est demandée.

## Étape 1 — Lecture et nettoyage

La fonction `charger_csv(chemin)` de `traitement/lecture.py` lit le fichier original avec `csv.DictReader`. Elle renvoie la liste des commandes valides et un dictionnaire des rejets. Chaque ligne rejetée compte une seule fois, pour le premier motif rencontré.

| Motif dans l’ordre de vérification | Rejets |
| --- | ---: |
| Référence, client ou ville vide | 5 |
| Code postal différent de cinq chiffres | 5 |
| Quantité invalide ou non positive | 4 |
| Prix invalide ou non positif | 3 |
| Référence déjà retenue | 7 |

Sur les 307 lignes de `commandes.csv`, 283 sont retenues et 24 rejetées. La première occurrence valide de chaque référence est conservée. Les villes sont normalisées, le code postal reste une chaîne, la quantité devient un entier et le prix un nombre décimal de type `float`. Le total de chaque commande est arrondi au centime.

Les données nettoyées restent en mémoire. Le fichier source reste intact.

## Étape 2 — Département et population

Le module `traitement/enrichissement.py` interroge l'[API Découpage administratif](https://geo.api.gouv.fr/communes?codePostal=35000&fields=nom,codeDepartement,population). Seul le code postal est envoyé avec la liste des champs souhaités. Un dictionnaire conserve les réponses le temps du lancement, soit 40 appels pour les 283 commandes valides du fichier fourni.

    commandes, erreurs, inconnus = enrichir(commandes)

Chaque commande garde ses données et reçoit les champs `departement` et `population`. Si plusieurs communes partagent un code postal, le programme compare les noms en ignorant les accents, la casse et les traits d'union.

Une liste vide signale un code inconnu. Une erreur réseau, un statut différent de 200 ou une réponse illisible sont signalés séparément. Dans ces cas ou si aucune commune ne correspond parmi plusieurs possibilités, les champs géographiques restent vides et la commande est conservée. Relancer le programme après une panne pour réessayer.

Le terminal affiche les rejets, le nombre de codes postaux, le nombre de commandes enrichies et un exemple. Les résultats restent en mémoire.
