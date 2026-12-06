from .joueur import Joueur


class Humain(Joueur):
    def choisir_action(self) -> str:
        """Demande au joueur humain s'il veut piocher ou s'arrêter.

        La saisie est débarrassée des espaces extérieurs et convertie en
        minuscules. Les réponses ``c``/``continuer`` et ``r``/``rester`` sont
        acceptées; toute autre réponse affiche un message et relance la
        demande.

        Returns:
            La constante ``CONTINUER`` ou ``RESTER`` définie par ``Joueur``.
        """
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