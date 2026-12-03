# Tournoi du dilemme du prisonnier

Un simulateur en Python où plusieurs stratégies s'affrontent au dilemme du prisonnier itéré. Un seul fichier, aucune dépendance.

## Sommaire
1. [Le principe](#le-principe)
2. [Installation](#installation)
3. [Utilisation](#utilisation)
4. [Les stratégies](#les-stratégies)
5. [Déroulement du tournoi](#déroulement-du-tournoi)
6. [Lire les résultats](#lire-les-résultats)
7. [Architecture du code](#architecture-du-code)
8. [Ajouter une stratégie](#ajouter-une-stratégie)
9. [Limites](#limites)
10. [Dépannage](#dépannage)
11. [Pour aller plus loin](#pour-aller-plus-loin)

## Le principe

Deux joueurs choisissent en même temps de **coopérer** ou de **trahir**, sans connaître le choix de l'autre.

| Joueur A | Joueur B | Gain de A | Gain de B |
|---|---|---|---|
| Coopère | Coopère | 3 | 3 |
| Coopère | Trahit | 0 | 5 |
| Trahit | Coopère | 5 | 0 |
| Trahit | Trahit | 1 | 1 |

Sur **un seul tour**, trahir rapporte toujours plus, quel que soit le choix adverse. Pourtant, deux traîtres gagnent 1 chacun au lieu de 3 : c'est le dilemme.

Dans la version **itérée**, on rejoue de nombreuses fois avec le même adversaire et on se souvient du passé. La coopération peut alors devenir rentable, car une trahison peut être punie ensuite.

Ce n'est pas un jeu interactif : les stratégies sont automatiques, tu observes ou tu en programmes de nouvelles.

## Installation

Il faut Python 3.8 ou plus récent.

```bash
python3 --version
```

Place `tournoi_dilemme.py` dans un dossier. Il n'y a rien d'autre à installer.

## Utilisation

```bash
python3 tournoi_dilemme.py
```

Sous Windows, remplace `python3` par `py`.

| Option | Défaut | Rôle |
|---|---|---|
| `--tours N` | 200 | Nombre de tours par match (au moins 1) |
| `--repetitions N` | 50 | Nombre de fois où le tournoi est rejoué (au moins 1) |
| `--bruit X` | 0.0 | Probabilité qu'un coup soit inversé, entre 0 et 1 |
| `--graine N` | aucune | Rend le hasard reproductible |
| `-h`, `--help` | | Affiche l'aide |

Exemples :

```bash
python3 tournoi_dilemme.py --graine 42                # résultat reproductible
python3 tournoi_dilemme.py --graine 42 --bruit 0.05   # 5 % d'erreurs
python3 tournoi_dilemme.py --tours 1                  # partie sans lendemain
python3 tournoi_dilemme.py --repetitions 500          # moyennes plus stables
```

Le **bruit** représente les erreurs et malentendus : un joueur voulait coopérer, mais son coup devient une trahison (ou l'inverse). L'historique enregistre le coup réellement joué.

## Les stratégies

| Stratégie | Premier coup | Ensuite | Idée |
|---|---|---|---|
| Toujours coopérer | C | Coopère toujours | Gentille, mais exploitable |
| Toujours trahir | T | Trahit toujours | Exploite les naïfs |
| Donnant-donnant | C | Copie le dernier coup adverse | Rend la pareille |
| Donnant-donnant indulgent | C | Après une trahison, pardonne environ 1 fois sur 10 | Peut sortir d'un cycle de représailles |
| Rancunier | C | Trahit pour toujours après la première trahison adverse | Ne pardonne jamais |
| Pavlov | C | Garde son coup si l'adversaire a coopéré, sinon en change | « Je gagne, je garde ; je perds, je change » |
| Aléatoire | Hasard | Hasard (50/50) | Point de comparaison |

## Déroulement du tournoi

- Chaque stratégie affronte toutes les autres, ainsi que sa propre copie.
- Avec 7 stratégies, cela fait 28 matchs par répétition.
- Par défaut : 28 × 50 = 1 400 matchs de 200 tours, soit 280 000 tours.
- Chaque match utilise des instances neuves : aucune mémoire d'un match à l'autre.
- Contre sa copie, le score d'un seul des deux joueurs est compté.
- Le classement repose sur le **gain moyen par tour**, entre 0 et 5.

## Lire les résultats

Résultats obtenus avec `--graine 42` :

| Stratégie | Sans bruit | `--bruit 0.05` |
|---|---|---|
| Rancunier | 2.717 | 2.274 |
| Donnant-donnant | 2.604 | 2.096 |
| Donnant-donnant indulgent | 2.580 | 2.126 |
| Pavlov | 2.530 | 2.156 |
| Toujours coopérer | 2.357 | 1.778 |
| Toujours trahir | 2.212 | 2.272 |
| Aléatoire | 2.028 | 2.054 |

Repères : 3 correspond à une coopération mutuelle permanente, 1 à une trahison mutuelle permanente.

Un classement n'est **pas une vérité universelle**. Il dépend des stratégies présentes, de la matrice des gains, du nombre de tours et du bruit. Un écart très faible, comme 2.274 contre 2.272, ne permet pas de désigner un vainqueur net.

## Architecture du code

| Élément | Rôle |
|---|---|
| `Coup` | Énumération `COOPERER` / `TRAHIR`, avec `inverse()` pour le bruit |
| `GAINS` | Matrice des gains |
| `Strategie` | Classe abstraite commune |
| `STRATEGIES` | Liste des classes participantes |
| `jouer_match()` | Joue un match et renvoie les deux scores |
| `tournoi()` | Organise les matchs et renvoie le classement |
| `main()` | Lit les options, les vérifie et affiche le tableau |

Choix de conception :
- Les historiques sont transmis sous forme de tuples, pour qu'une stratégie ne puisse pas les modifier.
- Un seul générateur aléatoire est partagé, ce qui permet la reproduction avec `--graine`.
- Le calcul est séparé de l'affichage, donc réutilisable et testable.

## Ajouter une stratégie

Exemple : « Donnant pour deux » ne trahit qu'après deux trahisons adverses d'affilée.

**1.** Ajoute la classe avant `STRATEGIES` :

```python
class DonnantPourDeux(Strategie):
    nom = "Donnant pour deux"

    def jouer(self, moi, adversaire):
        return T if tuple(adversaire[-2:]) == (T, T) else C
```

**2.** Inscris-la :

```python
STRATEGIES = (..., Aleatoire, DonnantPourDeux)  # garde les autres noms
```

**3.** Relance le programme.

Dans `jouer`, `moi` contient tes coups passés et `adversaire` les siens. Au premier tour, les deux sont vides. Pour le hasard, utilise `self.rng`. Garde un nom de moins de 28 caractères pour l'alignement.

## Limites

- Pas de tests unitaires fournis.
- Pas de graphiques ni d'export des résultats.
- Pas de mode où un humain joue.
- La matrice des gains se modifie uniquement dans le code.
- Les stratégies ne connaissent pas le nombre de tours restants.
- Pas d'évolution de population d'une génération à l'autre.

## Dépannage

| Problème | Solution |
|---|---|
| `python3: command not found` | Essaie `python` ou `py` |
| `can't open file` | Place-toi dans le dossier du script avec `cd` |
| `bruit entre 0 et 1` | Écris `0.05` pour 5 %, avec un point |
| Résultats différents à chaque lancement | Ajoute `--graine 42` |

## Pour aller plus loin

**Idées d'exercices**
1. Ajouter « Donnant pour deux » et comparer avec et sans bruit.
2. Écrire des tests avec `unittest`.
3. Exporter le classement en CSV.
4. Ajouter un mode « humain contre stratégie ».
5. Simuler une évolution : les meilleures stratégies deviennent plus nombreuses.

**Ressources**
- Robert Axelrod, *The Evolution of Cooperation* (1984), sur ses célèbres tournois informatiques.
- Nicky Case, *The Evolution of Trust*, un jeu interactif dans le navigateur.
# tournoiDilemme
# tournoiDilemme
