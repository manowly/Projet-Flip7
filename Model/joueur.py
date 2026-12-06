from abc import ABC, abstractmethod


class Joueur(ABC):
    """État et opérations partagés par les joueurs humains et les IA.

    Les sous-classes doivent fournir ``choisir_action``. Un joueur conserve
    son nom, son score cumulé, les cartes de son round et son statut courant.
    """

    CONTINUER = "CONTINUER"
    RESTER = "RESTER"
    ACTIONS = (CONTINUER, RESTER)
    STATUS = ("IN", "OUT")

    def __init__(self, nom: str) -> None:
        """Initialise un joueur sans score ni carte.

        Args:
            nom: Nom utilisé pour identifier le joueur dans la partie.

        Le joueur commence avec un score nul, une main vide et le statut
        ``"IN"``.
        """
        self._nom = nom
        self._score = 0
        self._cartes = []
        self._status = "IN"

    @property
    def nom(self) -> str:
        """Retourne le nom du joueur."""
        return self._nom

    @property
    def score(self) -> int:
        """Retourne le score cumulé du joueur entre les rounds."""
        return self._score

    @score.setter
    def score(self, valeur: int) -> None:
        """Remplace le score cumulé du joueur par ``valeur``."""
        self._score = valeur

    def calculer_score(self) -> int:
        """Calcule les points rapportés par les cartes du round en cours.

        Les cartes numériques et les cartes ``+2``, ``+4``, ``+8`` et
        ``+10`` ajoutent leur valeur au total. Chaque carte ``x2`` double le
        total obtenu jusque-là; les autres cartes spéciales ne contribuent
        pas directement au score.

        Returns:
            Le total de points calculé à partir de la main actuelle.
        """
        rep = 0
        for carte in self.cartes:
            if carte.isnumber():
                rep += carte.getvalue()
            elif carte.valeur == "+2":
                rep += 2
            elif carte.valeur == "+4":
                rep += 4
            elif carte.valeur == "+8":
                rep += 8
            elif carte.valeur == "+10":
                rep += 10
            elif carte.valeur == "x2":
                rep *= 2
        return rep

    @property
    def status(self) -> str:
        """Retourne le statut actuel du joueur (``"IN"`` ou ``"OUT"``)."""
        return self._status

    @status.setter
    def status(self, valeur: str) -> None:
        """Met à jour le statut après validation.

        Args:
            valeur: Nouveau statut, nécessairement ``"IN"`` ou ``"OUT"``.

        Raises:
            ValueError: Si ``valeur`` n'est pas dans ``STATUS``.
        """
        if valeur not in self.STATUS:
            raise ValueError(f"Statut invalide: {valeur}. Les statuts valides sont: {self.STATUS}")
        self._status = valeur

    @property
    def cartes(self) -> list:
        """Retourne la liste des cartes du round, telle qu'elle est stockée.

        La liste retournée est la liste interne du joueur et peut donc être
        modifiée par son appelant.
        """
        return self._cartes

    def ajouter_carte(self, carte) -> None:
        """Ajoute une carte à la main ou marque le joueur comme sorti.

        Si le même objet carte numérique est déjà dans la main, la carte n'est
        pas ajoutée et le statut interne passe à ``"OUT"``. Sinon, la carte est
        ajoutée.
        """
        if carte in self._cartes and carte.isnumber():
            self._status = "OUT"
        else:
            self._cartes.append(carte)
        "TODO: les effets des cartes spéciales ne sont pas encore implémentés"

    def is_flip7(self) -> bool:
        """Indique si la main contient au moins sept cartes numériques.

        Returns:
            ``True`` si sept cartes numériques ou plus sont présentes,
            indépendamment des cartes spéciales; ``False`` sinon.
        """
        count = 0
        for carte in self.cartes:
            if carte.isnumber():
                count += 1
        return count >= 7


    def clear_cartes(self) -> None:
        """Retire toutes les cartes de la main sans modifier le score."""
        self._cartes.clear()

    @abstractmethod
    def choisir_action(self) -> str:
        """Retourne la prochaine décision du joueur.

        Les sous-classes doivent renvoyer ``CONTINUER`` ou ``RESTER``; le jeu
        interprète cette décision au tour suivant.
        """
        pass