from abc import ABC, abstractmethod


class Joueur(ABC):
    """Contrat commun au joueur humain et aux intelligences artificielles."""

    CONTINUER = "CONTINUER"
    RESTER = "RESTER"
    ACTIONS = (CONTINUER, RESTER)
    STATUS = ("IN", "OUT")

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

    def calculer_score(self) -> int:
        """Calcule le score du joueur en fonction de ses cartes."""
        return sum(carte.getvalue() for carte in self._cartes if carte.isnumber())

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
        "TODO: rajouter les règles et les effets des cartes, etc."

    def clear_cartes(self) -> None:
        """Vide la liste des cartes du joueur."""
        self._cartes.clear()

    @abstractmethod
    def choisir_action(self) -> str:
        """Méthode abstraite que chaque sous-classe doit implémenter pour choisir une action."""
        pass