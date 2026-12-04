class Carte:
    """Représente une carte du jeu."""
    
    def __init__(self, valeur: str) -> None:
        self.valeur = valeur

    def isnumber(self) -> bool:
        """Vérifie si la valeur de la carte est un nombre."""
        return self.valeur.isdigit()

    def getvalue(self) -> int:
        """Récupère la valeur de la carte sous forme d'entier."""
        if not self.isnumber():
            raise ValueError("La valeur de la carte n'est pas un nombre.")
        return int(self.valeur)

    def effect(self) -> str:
        """Retourne l'effet de la carte si elle n'est pas un nombre."""
        if self.isnumber():
            raise ValueError("La valeur de la carte est un nombre.")
        """TODO: Implémenter la logique pour récupérer l'effet de la carte."""
        return self.valeur