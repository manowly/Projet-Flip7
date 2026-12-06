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

    """Coordonne les joueurs, les rounds, la pioche et la condition de victoire.

    La partie utilise une pile construite à partir du paquet décrit dans
    ``liste_cartes`` et est gagnée dès qu'un joueur atteint 200 points.
    """

    def __init__(self, joueurs: Sequence[Joueur]) -> None:
        """Crée une partie à partir d'une séquence de joueurs.

        Args:
            joueurs: Joueurs participant à la partie. Leur ordre détermine
                l'ordre dans lequel ils jouent.

        La séquence est conservée sous forme de tuple; le tour et la pile
        commencent respectivement à zéro et vide.
        """
        self.joueurs = tuple(joueurs)
        self.tour = 0
        self.pile = []

    def demander_action(self, joueur: Joueur, ):
        """Demande sa décision à un joueur de cette partie.

        Args:
            joueur: Joueur dont la méthode ``choisir_action`` sera appelée.

        Returns:
            La valeur renvoyée par ``joueur.choisir_action()``.

        Raises:
            ValueError: Si le joueur ne fait pas partie de cette partie.
        """
        if joueur not in self.joueurs:
            raise ValueError("Ce joueur ne participe pas à cette partie.")
        return joueur.choisir_action()

    def initier_round(self):
        """Prépare un round en mélangeant le paquet et en distribuant une carte.

        Le compteur de tours est remis à zéro, la pile est reconstruite à
        partir de ``liste_cartes``, puis une carte est retirée pour chaque
        joueur dans l'ordre de la partie. Cette méthode ne réinitialise pas
        elle-même les mains ni les statuts des joueurs.
        """
        self.tour = 0
        self.pile = liste_cartes.copy()
        random.shuffle(self.pile)
        for i in self.joueurs:
            i.ajouter_carte(self.pile.pop())

    def jouer_tour(self):
        """Fait jouer une fois chaque joueur encore actif.

        Incrémente le compteur de tours, puis traite dans l'ordre les joueurs
        dont le statut interne est ``"IN"``. 
        
        ``CONTINUER`` fait piocher une carte si la pile n'est pas vide; 
        si cette pioche porte la main à sept cartes numériques, 
        le joueur reçoit 15 points et le round se termine.
        Si la pile est vide, aucune carte n'est piochée. 
        
        ``RESTER`` ajoute au score le résultat de ``calculer_score`` et marque le joueur ``"OUT"``.
        Toute autre action provoque une ``ValueError``. 
        
        Si Flip 7 déclenche ``finir_round``, la boucle s'interrompt immédiatement:
        les joueurs suivants ne jouent pas dans ce tour.

        Raises:
            ValueError: Si un joueur renvoie une action inconnue.
        """
        self.tour += 1
        for joueur in self.joueurs:
            if joueur._status == "IN":
                action = self.demander_action(joueur)
                if action == Joueur.CONTINUER:
                    if self.pile:
                        joueur.ajouter_carte(self.pile.pop())
                        if joueur.is_flip7():
                            joueur.score += 15
                            self.finir_round()
                            break
                elif action == Joueur.RESTER:
                    joueur.score += joueur.calculer_score()
                    joueur._status = "OUT"
                else:
                    raise ValueError(f"Action invalide: {action}. Les actions valides sont: {Joueur.ACTIONS}")

    def finir_round(self):
        """Attribue les points du round aux joueurs encore actifs et nettoie les mains.

        Chaque joueur de statut ``"IN"`` reçoit le score de sa main. Tous les
        joueurs sont ensuite remis à ``"IN"`` et leurs cartes sont effacées,
        y compris celles des joueurs déjà sortis.
        """
        for joueur in self.joueurs:
            if joueur.status == "IN":
                joueur.score += joueur.calculer_score()
            joueur.status = "IN"
            joueur.clear_cartes()

    def has_winner(self) -> bool:
        """Vérifie si au moins un joueur a atteint le seuil de victoire.

        Returns:
            ``True`` dès qu'un score est supérieur ou égal à 200, sinon
            ``False``.
        """
        return any(joueur.score >= 200 for joueur in self.joueurs)

    def get_winner(self) -> Joueur:
        """Retourne le joueur ayant le score le plus élevé.

        Si plusieurs joueurs sont à égalité, ``max`` renvoie le premier dans
        l'ordre de la partie.

        Raises:
            ValueError: Si aucun joueur n'a atteint le seuil de victoire.
        """
        if not self.has_winner():
            raise ValueError("Aucun joueur n'a gagné la partie.")
        return max(self.joueurs, key=lambda j: j.score)

    def get_scores(self) -> dict:
        """Construit le relevé des scores actuels.

        Returns:
            Un dictionnaire associant le nom de chaque joueur à son score.
            Des joueurs ayant le même nom partagent une seule clé.
        """
        return {joueur.nom: joueur.score for joueur in self.joueurs}

    def get_players_cartes(self) -> dict:
        """Construit l'état des mains actuelles, indexé par nom de joueur.

        Returns:
            Un dictionnaire associant le nom de chaque joueur à sa liste de
            cartes actuelle. Les valeurs sont les listes internes des joueurs;
            des noms identiques entrent en collision dans le dictionnaire.
        """
        return {joueur.nom: joueur.cartes for joueur in self.joueurs}
    