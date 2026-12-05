import random
from typing import Sequence
from .joueur import Joueur

liste_cartes = [
        "0",
        "1",
        "2", "2",
        "3", "3", "3",
        "4", "4", "4", "4",
        "5", "5", "5", "5", "5",
        "6", "6", "6", "6", "6", "6",
        "7", "7", "7", "7", "7", "7", "7",
        "8", "8", "8", "8", "8", "8", "8", "8",
        "9", "9", "9", "9", "9", "9", "9", "9", "9",
        "10", "10", "10", "10", "10", "10", "10", "10", "10", "10",
        "11", "11", "11", "11", "11", "11", "11", "11", "11", "11", "11",
        "12", "12", "12", "12", "12", "12", "12", "12", "12", "12", "12", "12",

        "+2", "+4", "+6", "+8", "+10", "x2",

        "stop", "stop", "stop",
        "flip3", "flip3", "flip3",
        "2nd chance", "2nd chance", "2nd chance",
        ]

class JeuFlip:

    """Coordonne les joueurs et leur demande leur décision pendant un tour."""

    def __init__(self, joueurs: Sequence[Joueur]) -> None:
        self.joueurs = tuple(joueurs)
        self.tour = 0
        self.pile = []

    def demander_action(self, joueur: Joueur, ):
        """Demande à un joueur de choisir une action."""
        if joueur not in self.joueurs:
            raise ValueError("Ce joueur ne participe pas à cette partie.")
        return joueur.choisir_action()

    def initier_round(self):
        """Initialise un round en mélangeant les cartes et en distribuant une carte à chaque joueur."""
        self.tour = 0
        self.pile = liste_cartes.copy()
        random.shuffle(self.pile)
        for i in self.joueurs:
            i.ajouter_carte(self.pile.pop())
        
    def jouer_tour(self):
        """Fait jouer un tour à tous les joueurs encore en jeu."""
        self.tour += 1
        for joueur in self.joueurs:
            if joueur._status == "IN":
                action = self.demander_action(joueur)
                if action == Joueur.CONTINUER:
                    if self.pile:
                        joueur.ajouter_carte(self.pile.pop())
                    else:
                        print("La pile est vide, aucun joueur ne peut tirer de carte.")
                elif action == Joueur.RESTER:
                    joueur.status("OUT")
                else:
                    raise ValueError(f"Action invalide: {action}. Les actions valides sont: {Joueur.ACTIONS}")

    def finir_round(self):
        """Fin du round, calcule les scores et réinitialise les joueurs pour le prochain round."""
        for joueur in self.joueurs:
            if joueur.status == "IN":
                joueur.score += joueur.calculer_score()
            joueur.status = "IN"
            joueur.clear_cartes()

    def has_winner(self) -> bool:
        """Vérifie si un joueur a gagné la partie."""
        return any(joueur.score >= 200 for joueur in self.joueurs)

    def get_winner(self) -> Joueur:
        """Retourne le joueur qui a gagné la partie."""
        if not self.has_winner():
            raise ValueError("Aucun joueur n'a gagné la partie.")
        return max(self.joueurs, key=lambda j: j.score)

    def get_scores(self) -> dict:
        """Retourne un dictionnaire avec les joueurs et leurs scores."""
        return {joueur.nom: joueur.score for joueur in self.joueurs}

    def get_players_cartes(self) -> dict:
        """Retourne un dictionnaire avec les joueurs et leurs cartes."""
        return {joueur.nom: joueur.cartes for joueur in self.joueurs}
    