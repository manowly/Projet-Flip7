from .joueur import Joueur


class IAStrat(Joueur):
    def choisir_action(self) -> str:
        """TODO: Implémenter la logique pour choisir une action."""
        if len(self.cartes) >= 3:
            return self.RESTER
        return self.CONTINUER