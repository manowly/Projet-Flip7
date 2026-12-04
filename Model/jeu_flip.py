from typing import Sequence
from .joueur import Joueur


class JeuFlip:

    """Coordonne les joueurs et leur demande leur décision pendant un tour."""

    def __init__(self, joueurs: Sequence[Joueur]) -> None:
        self.joueurs = tuple(joueurs)
        self.tour = 0
        self.pile = []

    def demander_action(self, joueur: Joueur, ):
        if joueur not in self.joueurs:
            raise ValueError("Ce joueur ne participe pas à cette partie.")
        return joueur.choisir_action()

    def initier_round(self):
        """TODO: Implémenter la logique pour initialiser un round.
        :tri des cartes, distribution initiale..."""
        self.tour = 0
        self.pile = []

    def jouer_tour(self):
        """TODO: Implémenter la logique pour jouer un tour complet."""
        self.tour += 1
    