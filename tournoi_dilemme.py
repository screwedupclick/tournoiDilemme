#!/usr/bin/env python3
"""Tournoi du dilemme du prisonnier itéré (bibliothèque standard uniquement)."""
from __future__ import annotations

import argparse
import random
from abc import ABC, abstractmethod
from collections.abc import Sequence
from enum import Enum
from itertools import combinations_with_replacement


class Coup(Enum):
    COOPERER = "C"
    TRAHIR = "T"

    def inverse(self) -> Coup:
        return Coup.TRAHIR if self is Coup.COOPERER else Coup.COOPERER


C, T = Coup.COOPERER, Coup.TRAHIR

# (coup A, coup B) -> (gain A, gain B)
GAINS: dict[tuple[Coup, Coup], tuple[int, int]] = {
    (C, C): (3, 3),
    (C, T): (0, 5),
    (T, C): (5, 0),
    (T, T): (1, 1),
}


class Strategie(ABC):
    """Une stratégie décide d'un coup à partir des deux historiques.

    Une nouvelle instance est créée à chaque match : aucun état ne fuit.
    """

    nom: str

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng

    @abstractmethod
    def jouer(self, moi: Sequence[Coup], adversaire: Sequence[Coup]) -> Coup: ...


class ToujoursCooperer(Strategie):
    nom = "Toujours coopérer"

    def jouer(self, moi, adversaire):
        return C


class ToujoursTrahir(Strategie):
    nom = "Toujours trahir"

    def jouer(self, moi, adversaire):
        return T


class DonnantDonnant(Strategie):
    nom = "Donnant-donnant"

    def jouer(self, moi, adversaire):
        return adversaire[-1] if adversaire else C


class DonnantDonnantIndulgent(Strategie):
    nom = "Donnant-donnant indulgent"

    def jouer(self, moi, adversaire):
        if adversaire and adversaire[-1] is T and self.rng.random() > 0.1:
            return T
        return C


class Rancunier(Strategie):
    nom = "Rancunier"

    def __init__(self, rng):
        super().__init__(rng)
        self._trahi = False

    def jouer(self, moi, adversaire):
        self._trahi = self._trahi or bool(adversaire and adversaire[-1] is T)
        return T if self._trahi else C


class Pavlov(Strategie):
    """Garde son coup s'il a payé (adversaire coopératif), sinon en change."""

    nom = "Pavlov"

    def jouer(self, moi, adversaire):
        if not moi:
            return C
        return moi[-1] if adversaire[-1] is C else moi[-1].inverse()


class Aleatoire(Strategie):
    nom = "Aléatoire"

    def jouer(self, moi, adversaire):
        return self.rng.choice((C, T))


STRATEGIES: tuple[type[Strategie], ...] = (
    ToujoursCooperer, ToujoursTrahir, DonnantDonnant,
    DonnantDonnantIndulgent, Rancunier, Pavlov, Aleatoire,
)


def jouer_match(
    a: Strategie, b: Strategie, tours: int, bruit: float, rng: random.Random
) -> tuple[int, int]:
    """Joue un match. `bruit` = probabilité qu'un coup soit inversé par erreur."""
    hist_a: list[Coup] = []
    hist_b: list[Coup] = []
    score_a = score_b = 0
    for _ in range(tours):
        # Des tuples : une stratégie ne peut pas modifier le passé.
        coup_a = a.jouer(tuple(hist_a), tuple(hist_b))
        coup_b = b.jouer(tuple(hist_b), tuple(hist_a))
        if rng.random() < bruit:
            coup_a = coup_a.inverse()
        if rng.random() < bruit:
            coup_b = coup_b.inverse()
        gain_a, gain_b = GAINS[coup_a, coup_b]
        score_a += gain_a
        score_b += gain_b
        hist_a.append(coup_a)
        hist_b.append(coup_b)
    return score_a, score_b


def tournoi(
    tours: int = 200, repetitions: int = 50, bruit: float = 0.0, graine: int | None = None
) -> list[tuple[str, float]]:
    """Chacun affronte chacun (et son double). Retourne le gain moyen par tour."""
    rng = random.Random(graine)
    totaux = {s: 0 for s in STRATEGIES}
    joues = {s: 0 for s in STRATEGIES}
    for _ in range(repetitions):
        for cls_a, cls_b in combinations_with_replacement(STRATEGIES, 2):
            score_a, score_b = jouer_match(cls_a(rng), cls_b(rng), tours, bruit, rng)
            # Contre son double, on ne compte qu'un seul des deux joueurs.
            resultats = [(cls_a, score_a)]
            if cls_a is not cls_b:
                resultats.append((cls_b, score_b))
            for cls, score in resultats:
                totaux[cls] += score
                joues[cls] += tours
    classement = [(s.nom, totaux[s] / joues[s]) for s in STRATEGIES]
    return sorted(classement, key=lambda ligne: ligne[1], reverse=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tours", type=int, default=200, help="tours par match")
    parser.add_argument("--repetitions", type=int, default=50, help="nombre de tournois")
    parser.add_argument("--bruit", type=float, default=0.0, help="taux d'erreur (0 à 1)")
    parser.add_argument("--graine", type=int, help="graine pour reproduire un résultat")
    args = parser.parse_args()
    if args.tours < 1 or args.repetitions < 1 or not 0 <= args.bruit <= 1:
        parser.error("tours et repetitions >= 1, bruit entre 0 et 1")

    print(f"{'#':<3}{'Stratégie':<28}Gain moyen/tour")
    classement = tournoi(args.tours, args.repetitions, args.bruit, args.graine)
    for rang, (nom, score) in enumerate(classement, 1):
        print(f"{rang:<3}{nom:<28}{score:.3f}")


if __name__ == "__main__":
    main()
