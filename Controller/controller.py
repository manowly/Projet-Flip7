from Model.humain import Humain
from Model.ia_random import IARandom
from Model.ia_strat import IAStrat
from Model.jeu_flip import JeuFlip
from Model.joueur import Joueur


class ControleurFlip:
    """Chef d'orchestre : relie la vue (Tkinter ou console) au modèle JeuFlip.

    La vue doit fournir :
        set_controleur(c), nouvelle_partie(jeu), rafraichir(jeu), afficher_message(txt),
        afficher_evenement(joueur, action, carte), activer_boutons(actif, joueur),
        planifier(delai_ms, fonction), afficher_fin_round(gains, scores),
        afficher_gagnant(joueur)
    La vue appelle : lancer_partie(), piocher(), rester(), nouveau_round(), rejouer().
    """

    DELAI_IA_MS = 800
    MIN_JOUEURS = 2

    def __init__(self, vue) -> None:
        self.vue = vue          # lien vers la VUE
        self.jeu = None         # lien vers le MODÈLE (créé dans lancer_partie)
        self.vue.set_controleur(self)

    # --- appelé par la vue -------------------------------------------
    def lancer_partie(self, nb_humains: int, nb_ia_random: int = 0, nb_ia_strat: int = 0) -> bool:
        if nb_humains + nb_ia_random + nb_ia_strat < self.MIN_JOUEURS:
            self.vue.afficher_message("Il faut au moins 2 joueurs pour lancer une partie !")
            return False
        joueurs = [Humain(f"Joueur {i}") for i in range(1, nb_humains + 1)]
        joueurs += [IARandom(f"IA Random {i}") for i in range(1, nb_ia_random + 1)]
        joueurs += [IAStrat(f"IA Strat {i}") for i in range(1, nb_ia_strat + 1)]
        self.jeu = JeuFlip(joueurs)
        self.vue.nouvelle_partie(self.jeu)
        self.nouveau_round()
        return True

    def nouveau_round(self) -> None:
        self.jeu.initier_round()
        self.vue.afficher_message("Nouveau round !")
        self._debut_tour()

    def rejouer(self) -> None:
        """Même joueurs, scores remis à zéro."""
        for joueur in self.jeu.joueurs:
            joueur.score = 0
        self.nouveau_round()

    def piocher(self) -> None:
        self.action_humaine(Joueur.CONTINUER)

    def rester(self) -> None:
        self.action_humaine(Joueur.RESTER)

    def action_humaine(self, action: str) -> None:
        joueur = self.jeu.joueur_courant
        if not isinstance(joueur, Humain) or joueur.status != "IN":
            return  # clic ignoré : ce n'est pas le tour d'un humain
        self.vue.activer_boutons(False, joueur)
        self._traiter_action(joueur, action)

    # --- logique interne ---------------------------------------------
    def _debut_tour(self) -> None:
        if self.jeu.round_termine():
            self._fin_round()
            return
        joueur = self.jeu.joueur_courant
        if joueur.status != "IN":
            self.jeu.joueur_suivant()
            self._debut_tour()
            return
        self.vue.rafraichir(self.jeu)
        if isinstance(joueur, Humain):
            self.vue.activer_boutons(True, joueur)
        else:
            self.vue.activer_boutons(False, joueur)
            self.vue.planifier(self.DELAI_IA_MS, self._jouer_ia)

    def _jouer_ia(self) -> None:
        joueur = self.jeu.joueur_courant
        action = self.jeu.demander_action(joueur)
        self._traiter_action(joueur, action)

    def _traiter_action(self, joueur: Joueur, action: str) -> None:
        carte = self.jeu.appliquer_action(joueur, action)
        self.vue.afficher_evenement(joueur, action, carte)
        if self.jeu.round_termine():
            self._fin_round()
            return
        self.jeu.joueur_suivant()
        self._debut_tour()

    def _fin_round(self) -> None:
        gains = self.jeu.finir_round()
        self.vue.rafraichir(self.jeu)
        self.vue.afficher_fin_round(gains, self.jeu.get_scores())
        if self.jeu.has_winner():
            self.vue.afficher_gagnant(self.jeu.get_winner())
