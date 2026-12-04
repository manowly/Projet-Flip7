from abc import ABC, abstractmethod


class Joueur(ABC):
    """Contrat commun au joueur humain et aux intelligences artificielles."""

    CONTINUER = "CONTINUER"
    RESTER = "RESTER"
    ACTIONS = (CONTINUER, RESTER)

    def __init__(self, nom: str) -> None:
        self._nom = nom
        self._score = 0
        self._cartes = []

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
    def cartes(self) -> list:
        return self._cartes

    def ajouter_carte(self, carte) -> None:
        self._cartes.append(carte)

    @abstractmethod
    def choisir_action(self) -> str:
        """Méthode abstraite que chaque sous-classe doit implémenter pour choisir une action."""
        pass