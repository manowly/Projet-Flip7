from .joueur import Joueur


class Humain(Joueur):
    def choisir_action(self) -> str:
        while True:
            choix = input(
                f"{self.nom}, continuer à piocher ou rester ? "
                "[c]ontinuer / [r]ester : "
            ).strip().lower()
            if choix in ("c", "continuer"):
                return self.CONTINUER
            if choix in ("r", "rester"):
                return self.RESTER
            print("Choix invalide. Répondez par 'c' ou 'r'.")