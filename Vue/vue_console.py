from collections import deque


class VueConsole:
    """Vue minimale pour tester le contrôleur sans Tkinter."""

    def __init__(self) -> None:
        self.controleur = None
        self._file = deque()
        self._fini = False

    def set_controleur(self, controleur) -> None:
        self.controleur = controleur

    def nouvelle_partie(self, jeu) -> None:
        print(f"Partie avec : {', '.join(j.nom for j in jeu.joueurs)}")

    def planifier(self, delai_ms, fonction) -> None:
        self._file.append(fonction)

    def activer_boutons(self, actif, joueur) -> None:
        if actif:
            self._file.append(lambda: self._demander(joueur))

    def rafraichir(self, jeu) -> None:
        print("-" * 40)
        for j in jeu.joueurs:
            print(f"{j.nom:<12} [{j.status:<4}] score={j.score:<4} cartes={j.cartes}")

    def afficher_message(self, texte) -> None:
        print(f">>> {texte}")

    def afficher_evenement(self, joueur, action, carte) -> None:
        if carte is None:
            print(f"{joueur.nom} reste.")
        else:
            suite = " -> BUST !" if joueur.status == "BUST" else ""
            print(f"{joueur.nom} pioche {carte}{suite}")

    def afficher_fin_round(self, gains, scores) -> None:
        print(f"=== Fin du round === gains: {gains} | totaux: {scores}")
        self._file.append(self.controleur.nouveau_round)

    def afficher_gagnant(self, joueur) -> None:
        print(f"*** {joueur.nom} gagne avec {joueur.score} points ! ***")
        self._file.clear()
        self._fini = True

    def _demander(self, joueur) -> None:
        while True:
            choix = input(f"{joueur.nom} : [c]ontinuer / [r]ester ? ").strip().lower()
            if choix in ("c", "r"):
                break
        self.controleur.action_humaine(joueur.CONTINUER if choix == "c" else joueur.RESTER)

    def run(self, nb_humains, nb_ia_random, nb_ia_strat) -> None:
        if not self.controleur.lancer_partie(nb_humains, nb_ia_random, nb_ia_strat):
            return
        while self._file and not self._fini:
            self._file.popleft()()
