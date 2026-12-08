import random
from typing import Sequence

from .carte import Carte
from .joueur import Joueur

# Il y a n cartes de valeur n (sauf la carte 0 : 1 seule) : 0, 1, 2x2, 3x3, ... 12x12
liste_cartes = [str(n) for n in range(13) for _ in range(max(n, 1))]


class JeuFlip:
    """Modèle : règles et état de la partie (aucune entrée/sortie ici)."""

    SCORE_VICTOIRE = 200

    def __init__(self, joueurs: Sequence[Joueur]) -> None:
        self.joueurs = tuple(joueurs)
        self.tour = 0
        self.pile = []
        self.index_courant = 0
        self.flip7_atteint = False

    # --- round -------------------------------------------------------
    def initier_round(self) -> None:
        """Mélange, remet les joueurs à zéro et distribue une carte à chacun."""
        self.tour = 0
        self.index_courant = 0
        self.flip7_atteint = False
        self.pile = [Carte(v) for v in liste_cartes]
        random.shuffle(self.pile)
        for joueur in self.joueurs:
            joueur.status = "IN"
            joueur.clear_cartes()
        for joueur in self.joueurs:
            self.piocher(joueur)

    def finir_round(self) -> dict:
        """Ajoute les points du round aux scores et retourne les gains {nom: points}."""
        gains = {}
        for joueur in self.joueurs:
            gains[joueur.nom] = joueur.calculer_score()
            joueur.score += gains[joueur.nom]
        return gains

    def joueurs_en_jeu(self) -> list:
        return [j for j in self.joueurs if j.status == "IN"]

    def round_termine(self) -> bool:
        return self.flip7_atteint or not self.joueurs_en_jeu() or not self.pile

    # --- tour par tour -----------------------------------------------
    @property
    def joueur_courant(self) -> Joueur:
        return self.joueurs[self.index_courant]

    def joueur_suivant(self):
        """Passe au prochain joueur encore IN et le retourne (None s'il n'y en a plus)."""
        for _ in range(len(self.joueurs)):
            self.index_courant = (self.index_courant + 1) % len(self.joueurs)
            if self.joueur_courant.status == "IN":
                self.tour += 1
                return self.joueur_courant
        return None

    def demander_action(self, joueur: Joueur) -> str:
        """Demande à un joueur de choisir une action."""
        if joueur not in self.joueurs:
            raise ValueError("Ce joueur ne participe pas à cette partie.")
        return joueur.choisir_action()

    def appliquer_action(self, joueur: Joueur, action: str):
        """Applique l'action choisie. Retourne la carte piochée (ou None)."""
        if action == Joueur.CONTINUER:
            return self.piocher(joueur)
        if action == Joueur.RESTER:
            joueur.status = "STAY"
            return None
        raise ValueError(f"Action invalide: {action}. Les actions valides sont: {Joueur.ACTIONS}")

    def piocher(self, joueur: Joueur):
        """Pioche une carte pour le joueur et applique doublon / Flip 7."""
        if not self.pile:
            return None
        carte = self.pile.pop()
        doublon = joueur.a_nombre(carte)
        joueur.ajouter_carte(carte)
        if doublon:
            joueur.status = "BUST"
        elif joueur.a_flip7():
            joueur.status = "STAY"
            self.flip7_atteint = True
        return carte

    # --- partie ------------------------------------------------------
    def has_winner(self) -> bool:
        return any(j.score >= self.SCORE_VICTOIRE for j in self.joueurs)

    def get_winner(self) -> Joueur:
        if not self.has_winner():
            raise ValueError("Aucun joueur n'a gagné la partie.")
        return max(self.joueurs, key=lambda j: j.score)

    def get_scores(self) -> dict:
        return {j.nom: j.score for j in self.joueurs}

    def get_players_cartes(self) -> dict:
        return {j.nom: j.cartes for j in self.joueurs}
