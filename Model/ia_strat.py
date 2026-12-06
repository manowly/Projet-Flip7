from .joueur import Joueur


class IAStrat(Joueur):
    def choisir_action(self) -> str:
        """Choisit une action selon le nombre de cartes déjà détenues.

        Cette stratégie simple reste dès que le joueur a au moins trois
        cartes; avec moins de trois cartes, elle continue.

        Returns:
            ``RESTER`` à partir de trois cartes, sinon ``CONTINUER``.
        """
        if len(self.cartes) >= 3:
            return self.RESTER
        return self.CONTINUER