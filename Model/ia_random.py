import random

from .joueur import Joueur


class IARandom(Joueur):
    
    def choisir_action(self) -> str:
        return random.choice(self.ACTIONS)