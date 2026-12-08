from abc import ABC, abstractmethod


class Joueur(ABC):
    """Contrat commun au joueur humain et aux intelligences artificielles."""

    CONTINUER = "CONTINUER"
    RESTER = "RESTER"
    ACTIONS = (CONTINUER, RESTER)
    # IN   : encore en train de piocher
    # STAY : s'est arrêté, son score du round est sauvegardé
    # BUST : éliminé (doublon), 0 point ce round
    STATUS = ("IN", "STAY", "BUST")
    BONUS_FLIP7 = 15

    def __init__(self, nom: str) -> None:
        self._nom = nom
        self._score = 0
        self._cartes = []
        self._status = "IN"

    @property
    def nom(self) -> str:
        return self._nom

    @property
    def score(self) -> int:
        return self._score

    @score.setter
    def score(self, valeur: int) -> None:
        self._score = valeur

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, valeur: str) -> None:
        if valeur not in self.STATUS:
            raise ValueError(f"Statut invalide: {valeur}. Les statuts valides sont: {self.STATUS}")
        self._status = valeur

    @property
    def cartes(self) -> list:
        return self._cartes

    def ajouter_carte(self, carte) -> None:
        self._cartes.append(carte)

    def clear_cartes(self) -> None:
        """Vide la liste des cartes du joueur."""
        self._cartes.clear()

    def a_nombre(self, carte) -> bool:
        """True si le joueur possède déjà une carte de même valeur (=> doublon)."""
        return any(c.valeur == carte.valeur for c in self._cartes)

    def a_flip7(self) -> bool:
        """True si le joueur a 7 cartes différentes."""
        return len({c.valeur for c in self._cartes}) >= 7

    def calculer_score(self) -> int:
        """Score du round : somme des cartes, +15 si Flip 7, 0 si BUST."""
        if self._status == "BUST":
            return 0
        total = sum(c.getvalue() for c in self._cartes)
        if self.a_flip7():
            total += self.BONUS_FLIP7
        return total

    @abstractmethod
    def choisir_action(self) -> str:
        """Méthode abstraite que chaque sous-classe doit implémenter pour choisir une action."""
        pass
