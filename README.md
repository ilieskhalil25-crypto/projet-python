# Étape 1 — Lecture et nettoyage des commandes

Depuis la racine du projet, exécuter `python main.py` avec Python 3. Aucune installation supplémentaire ni connexion Internet n’est nécessaire.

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
