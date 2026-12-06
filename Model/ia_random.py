import random

from .joueur import Joueur


class IARandom(Joueur):
    
    def choisir_action(self) -> str:
        """Choisit au hasard entre continuer et rester.

        Returns:
            Une des actions autorisées, tirée uniformément dans ``ACTIONS``.
        """
        return random.choice(self.ACTIONS)