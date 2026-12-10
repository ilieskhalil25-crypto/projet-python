# Portefeuille clients B2B (Sujet 3)

Projet du cours Programmation Python (ECE Paris). Le programme lit un fichier de factures clients (`donnees.csv`), nettoie les données, interroge l'API publique « Recherche d'entreprises » pour retrouver le secteur d'activité (code NAF), la commune du siège et la tranche d'effectif de chaque client, puis calcule des statistiques et écrit un rapport.

## Ce que fait le programme

1. **Lecture** : lit `donnees.csv` (301 lignes : raison sociale, SIREN, ville, code postal, montant et date de facture) et affiche les dimensions, les types et les valeurs manquantes.
2. **Nettoyage** : rejette les lignes invalides et compte les rejets par motif (champ vide, SIREN invalide, montant vide / illisible / négatif / nul, doublon). Les textes sont normalisés avant la recherche de doublons.
3. **Enrichissement** : interroge l'API une seule fois par SIREN distinct (timeout de 5 secondes). Récupère le code NAF, la commune du siège et la tranche d'effectif.
4. **Analyse** : chiffre d'affaires par code NAF, statistiques par tranche d'effectif, médiane et quartiles des montants (NumPy), top 5 des codes NAF, comparaison ville du fichier / commune du siège.
5. **Sorties** : `rapport.csv`, `rapport.json` et un bilan affiché dans la console.

## Structure

```
main.py                        point d'entrée (enchaîne les étapes, affiche le bilan)
traitement/lecture.py          étapes 1 et 2 : lecture et nettoyage
traitement/enrichissement.py   étape 3 : appels à l'API
traitement/analyse.py          étape 4 : calculs
traitement/export.py           étape 5 : rapport.csv, rapport.json, bilan console
donnees.csv                    données d'entrée
requirements.txt               dépendances
```

## Installation

Python 3.12 ou plus récent est nécessaire (NumPy 2.5 ne fonctionne pas avant 3.12). Dans PowerShell :

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Si PowerShell refuse d'activer l'environnement, taper d'abord :
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

## Lancement

```
python main.py
```

Le programme a besoin d'une connexion internet (appels à l'API). Il écrit `rapport.csv` et `rapport.json` dans le dossier du projet.

## Résultats observés

- **Lignes lues** : 301 ; **retenues** : 279 ; **rejetées** : 22 (taux de rejet 7,3 %).
- **Rejets par motif** : champ vide 6, SIREN invalide 5, montant vide 1, montant illisible 1, montant négatif 1, montant nul 1, doublon 7.
- **Appels API** : 45 (un par SIREN distinct).
- **SIREN sans résultat** : 43 sur 45. Les SIREN du fichier sont en grande partie fictifs, l'API ne les connaît pas : c'est le comportement attendu. La liste est dans `rapport.json` (`siren_sans_resultat`).
- **Top des codes NAF par chiffre d'affaires** : seulement 2 codes ressortent, car seuls 2 SIREN ont été retrouvés : 96.02B (79 194,82 €) et 49.32Z (63 390,06 €).
- **Clients dont la ville du fichier diffère de la commune du siège** : 2 sur 2 clients comparés. Le sujet demande d'en citer 3, mais seuls 2 clients ont un siège connu : nous n'en citons donc que 2 (pas d'invention). Exemples :
  1. Rivage Sarl : ville du fichier Chambery, commune du siège PARIS
  2. Vertige Sarl : ville du fichier Metz, commune du siège MORANGIS

## Choix et limites

- **Doublons** : une ligne est un doublon si SIREN, date de facture et montant sont identiques (une même facture saisie deux fois). On garde la première.
- **Ordre des tests de nettoyage** : champs vides, SIREN, montant (vide, illisible, négatif, nul), puis doublons. Une ligne est comptée dans le premier motif rencontré.
- **Comparaison des villes** : on compare la ville du fichier et la commune de l'API après mise en minuscules, suppression des accents et des tirets.
- **Réseau** : si l'API ne répond pas (lenteur, coupure), on réessaie jusqu'à 3 fois. Un SIREN qui échoue 3 fois est compté « sans résultat », même si la cause est le réseau et non l'API.
- **Fiches vides** : l'API renvoie parfois une fiche vide ou une autre entreprise pour un SIREN inconnu. Dans ce cas on considère qu'il n'y a pas de résultat.

## Ajouts hors cours

Pour être transparents, voici ce qui n'est pas dans les cours fournis :

- `dtype={"siren": str, "code_postal": str}` dans `pd.read_csv` (garder les zéros du début).
- `try / except requests.exceptions.RequestException` (nouvelles tentatives si l'API est lente).
- `.items()` sur une Series pandas et `float()` (pour que les résultats puissent être écrits dans le JSON).

## Utilisation d'outils d'IA

Des outils d'IA ont été utilisés pour aider à la rédaction. Chaque membre du groupe a relu et peut expliquer le code de sa partie. Les fichiers propres aux outils d'IA sont dans `.gitignore`.