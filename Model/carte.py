class Carte:
    """Représente une carte du jeu."""
    
    def __init__(self, valeur: str) -> None:
        valeurs_valides = ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12","+2", "+4", "+8","+10", "x2", "stop", "flip3", "2nd chance"]
        if valeur not in valeurs_valides:
            raise ValueError(f"Valeur de carte invalide: {valeur}. Les valeurs valides sont: {valeurs_valides}")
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
        elif self.valeur in ["+2", "+4", "+8", "+10"]:
            return "augmente le score du joueur choisi de la valeur de la carte SI il termine le round"
        elif self.valeur == "x2":
            return "doubler le score du joueur choisi SI il termine le round"
        elif self.valeur == "stop":
            return "force le joueur choisi à ne plus tirer de cartes pour le reste du round"
        elif self.valeur == "flip3":
            return "force le joueur choisi à tirer 3 cartes immédiatement"
        elif self.valeur == "2nd chance":
            return "donne une deuxième chance au joueur choisi pour le round en cours"
        raise ValueError("La carte n'est pas reconnue.")