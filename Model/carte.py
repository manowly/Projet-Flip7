class Carte:
    """Une carte du jeu : uniquement des cartes chiffres de 0 à 12."""

    VALEURS_VALIDES = [str(n) for n in range(13)]

    def __init__(self, valeur: str) -> None:
        if valeur not in self.VALEURS_VALIDES:
            raise ValueError(f"Valeur de carte invalide: {valeur}. Les valeurs valides sont: {self.VALEURS_VALIDES}")
        self.valeur = valeur

    def __repr__(self) -> str:
        return self.valeur

    def getvalue(self) -> int:
        """Valeur de la carte sous forme d'entier."""
        return int(self.valeur)
