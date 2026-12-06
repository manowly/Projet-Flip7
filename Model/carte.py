class Carte:
    """Représente une carte Flip 7 et expose sa valeur ou son effet."""
    
    def __init__(self, valeur: str) -> None:
        """Crée une carte après validation de sa valeur.

        Args:
            valeur: Valeur numérique de ``"0"`` à ``"12"`` ou nom d'une
                carte spéciale reconnue par le jeu.

        Raises:
            ValueError: Si ``valeur`` ne fait pas partie des valeurs autorisées.
        """
        valeurs_valides = ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12","+2", "+4", "+8","+10", "x2", "stop", "flip3", "2nd chance"]
        if valeur not in valeurs_valides:
            raise ValueError(f"Valeur de carte invalide: {valeur}. Les valeurs valides sont: {valeurs_valides}")
        self.valeur = valeur

    def isnumber(self) -> bool:
        """Indique si la valeur de la carte est une chaîne de chiffres.

        Returns:
            ``True`` pour une carte numérique, ``False`` pour une carte spéciale.
        """
        return self.valeur.isdigit()

    def getvalue(self) -> int:
        """Retourne la valeur numérique de la carte sous forme d'entier.

        Raises:
            ValueError: Si la carte est spéciale et ne porte pas de valeur
                numérique à additionner directement.
        """
        if not self.isnumber():
            raise ValueError("La valeur de la carte n'est pas un nombre.")
        return int(self.valeur)

    def effect(self) -> str:
        """Décrit l'effet associé à une carte spéciale.

        Les cartes ``+2``, ``+4``, ``+8`` et ``+10`` ajoutent leur valeur au
        score du joueur ciblé lorsqu'il termine le round. ``x2`` double ce
        score; ``stop`` arrête le joueur ciblé pour le round; ``flip3`` lui
        fait tirer trois cartes; ``2nd chance`` lui permet d'éviter une
        élimination une fois pendant le round.

        Returns:
            Une description textuelle de l'effet de la carte.

        Raises:
            ValueError: Si la carte est numérique ou si sa valeur spéciale
                n'a pas d'effet défini.
        """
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