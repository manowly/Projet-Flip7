import os
import tkinter as tk
from tkinter import messagebox

# Les images sont dans Vue/images (à côté de ce fichier)
DOSSIER_IMAGES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")

# ==========================================
# PALETTE DE COULEURS & POLICES FLIP 7
# ==========================================
COULEUR_FOND = "#85CED1"
COULEUR_BARRE = "#009BA8"
COULEUR_CARTE = "#FAF4E6"
COULEUR_CARTE_ACTIF = "#FFF8CC"
COULEUR_ENCRE = "#1B1464"
COULEUR_JAUNE = "#FFE600"
COULEUR_JAUNE_HOVER = "#FFF04D"
COULEUR_CORAIL = "#FF5A43"
COULEUR_CORAIL_HOVER = "#FF7966"
COULEUR_AZUR = "#3BA9D0"
COULEUR_AZUR_HOVER = "#5DADE2"
COULEUR_CREME_VIF = "#FFFDF7"
COULEUR_VERT = "#00A37C"

POLICE_TITRE_FUNKY = ("Comic Sans MS", 18, "bold")
POLICE_BOUTON = ("Trebuchet MS", 14, "bold")
POLICE_JOUEUR = ("Trebuchet MS", 13, "bold")
POLICE_TEXTE = ("Trebuchet MS", 10, "bold")
POLICE_MENU = ("Trebuchet MS", 14, "bold")


class VueTk:
    """Vue Tkinter de Flip 7 : affichage uniquement, aucune règle de jeu.

    Elle transmet les clics au contrôleur et affiche ce qu'il lui demande.
    """

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.controleur = None

        self._jeu = None
        self._widgets = {}
        self._cache_images = {}
        self._after_ids = []
        self._actions_visibles = True
        self._table_frame = None
        self._victoire_frame = None
        self._regles_overlay = None

        root.title("FLIP 7")
        try:
            root.state("zoomed")
        except Exception:
            root.attributes("-zoomed", True)
        root.resizable(True, True)
        root.configure(bg=COULEUR_FOND)

        self.nb_joueurs_locaux = tk.IntVar(value=2)
        self.nb_ia_random = tk.IntVar(value=1)
        self.nb_ia_strat = tk.IntVar(value=1)

        self._construire_menu()
        self.afficher_menu()

    def set_controleur(self, controleur) -> None:
        self.controleur = controleur

    # ==================================================================
    # Utilitaires
    # ==================================================================
    def _bouton(self, parent, texte, fond, texte_couleur, hover, commande,
                police=POLICE_BOUTON, padx=32, pady=10):
        return tk.Button(parent, text=texte, font=police, bg=fond, fg=texte_couleur,
                         activebackground=hover, activeforeground=texte_couleur,
                         cursor="hand2", bd=0, padx=padx, pady=pady, command=commande)

    def _image_carte(self, carte):
        """Charge et met en cache Vue/images/cartes/<valeur>.png (None si introuvable)."""
        if carte.valeur in self._cache_images:
            return self._cache_images[carte.valeur]
        chemin = os.path.join(DOSSIER_IMAGES, "cartes", f"{carte.valeur}.png")
        if not os.path.exists(chemin):
            return None
        try:
            img = tk.PhotoImage(file=chemin)
            if img.width() > 90:
                facteur = max(1, img.width() // 70)
                img = img.subsample(facteur, facteur)
        except tk.TclError as e:
            print(f"Erreur chargement image {chemin} : {e}")
            return None
        self._cache_images[carte.valeur] = img
        return img

    # ==================================================================
    # Menu principal
    # ==================================================================
    def _construire_menu(self) -> None:
        self.menu_frame = tk.Frame(self.root, bg=COULEUR_FOND)

        try:
            self.logo = tk.PhotoImage(file=os.path.join(DOSSIER_IMAGES, "logoFlip.png")).subsample(2, 2)
            self.icone = tk.PhotoImage(file=os.path.join(DOSSIER_IMAGES, "petitLogo.png"))
            self.root.iconphoto(False, self.icone)
            tk.Label(self.menu_frame, image=self.logo, bg=COULEUR_FOND).pack(pady=(0, 20))
        except tk.TclError:
            tk.Label(self.menu_frame, text="FLIP 7", font=("Comic Sans MS", 42, "bold"),
                     bg=COULEUR_FOND, fg=COULEUR_JAUNE).pack(pady=(0, 20))

        card_frame = tk.Frame(self.menu_frame, bg=COULEUR_CARTE, padx=40, pady=25,
                              highlightbackground=COULEUR_BARRE, highlightthickness=3)
        card_frame.pack()

        for ligne, (texte, variable) in enumerate((
            ("Joueurs Locaux :", self.nb_joueurs_locaux),
            ("IA Random :", self.nb_ia_random),
            ("IA Strat :", self.nb_ia_strat),
        )):
            tk.Label(card_frame, text=texte, font=POLICE_MENU, bg=COULEUR_CARTE,
                     fg=COULEUR_ENCRE).grid(row=ligne, column=0, sticky="w", pady=10, padx=(0, 30))
            tk.Spinbox(card_frame, from_=0, to=8, textvariable=variable, font=POLICE_MENU,
                       width=5, justify="center", state="readonly", fg=COULEUR_ENCRE,
                       readonlybackground=COULEUR_CARTE_ACTIF).grid(row=ligne, column=1, pady=10)

        self._bouton(self.menu_frame, "LANCER LA PARTIE", COULEUR_JAUNE, COULEUR_ENCRE,
                     COULEUR_JAUNE_HOVER, self._on_lancer,
                     police=("Trebuchet MS", 16, "bold"), padx=35, pady=14).pack(pady=(25, 0))
        self._bouton(self.menu_frame, "RÈGLES", COULEUR_BARRE, COULEUR_CREME_VIF,
                     COULEUR_AZUR, self.afficher_regles,
                     police=POLICE_TEXTE, padx=20, pady=8).pack(pady=(12, 0))

    def _on_lancer(self) -> None:
        self.controleur.lancer_partie(self.nb_joueurs_locaux.get(),
                                      self.nb_ia_random.get(),
                                      self.nb_ia_strat.get())

    def afficher_menu(self) -> None:
        for id_after in self._after_ids:
            self.root.after_cancel(id_after)
        self._after_ids = []
        for cadre in (self._victoire_frame, self._table_frame):
            if cadre is not None:
                cadre.destroy()
        self._victoire_frame = None
        self._table_frame = None
        self._widgets = {}
        self.menu_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

    # ==================================================================
    # Table de jeu
    # ==================================================================
    def nouvelle_partie(self, jeu) -> None:
        """Appelée par le contrôleur quand la partie est créée."""
        self._jeu = jeu
        self.menu_frame.place_forget()
        self._construire_table(jeu)

    def _construire_table(self, jeu) -> None:
        self._widgets = {}
        self._table_frame = tk.Frame(self.root, bg=COULEUR_FOND)
        self._table_frame.pack(fill=tk.BOTH, expand=True)

        # 1. Barre du haut
        top_bar = tk.Frame(self._table_frame, bg=COULEUR_BARRE, pady=10, padx=20)
        top_bar.pack(fill=tk.X, side=tk.TOP)
        self._bouton(top_bar, "← MENU", COULEUR_CORAIL, COULEUR_CREME_VIF, COULEUR_CORAIL_HOVER,
                     self.afficher_menu, police=POLICE_TEXTE, padx=14, pady=6).pack(side=tk.LEFT)
        self._bouton(top_bar, "RÈGLES", COULEUR_JAUNE, COULEUR_ENCRE, COULEUR_JAUNE_HOVER,
                     self.afficher_regles, police=POLICE_TEXTE, padx=14, pady=6
                     ).pack(side=tk.LEFT, padx=(10, 0))
        self.tour_label = tk.Label(top_bar, text="", font=POLICE_TITRE_FUNKY,
                                   bg=COULEUR_BARRE, fg=COULEUR_CREME_VIF)
        self.tour_label.pack(side=tk.LEFT, expand=True)
        self.info_pile_label = tk.Label(top_bar, text="", font=POLICE_TEXTE,
                                        bg=COULEUR_BARRE, fg=COULEUR_CREME_VIF)
        self.info_pile_label.pack(side=tk.RIGHT)

        # 2. Barre d'actions en bas
        bottom_bar = tk.Frame(self._table_frame, bg=COULEUR_BARRE, pady=12, height=85)
        bottom_bar.pack(fill=tk.X, side=tk.BOTTOM)
        bottom_bar.pack_propagate(False)
        btn_container = tk.Frame(bottom_bar, bg=COULEUR_BARRE)
        btn_container.pack(expand=True)

        self.btn_encore = self._bouton(btn_container, "ENCORE !", COULEUR_JAUNE, COULEUR_ENCRE,
                                       COULEUR_JAUNE_HOVER, lambda: self.controleur.piocher())
        self.btn_stop = self._bouton(btn_container, "STOP !", COULEUR_CORAIL, COULEUR_CREME_VIF,
                                     COULEUR_CORAIL_HOVER, lambda: self.controleur.rester())
        self.btn_manche_suivante = self._bouton(btn_container, "MANCHE SUIVANTE →", COULEUR_AZUR,
                                                COULEUR_CREME_VIF, COULEUR_AZUR_HOVER,
                                                lambda: self.controleur.nouveau_round())
        self.btn_encore.pack(side=tk.LEFT, padx=20)
        self.btn_stop.pack(side=tk.LEFT, padx=20)
        self.btn_encore.config(state=tk.DISABLED)
        self.btn_stop.config(state=tk.DISABLED)
        self._actions_visibles = True

        # 3. Grille des joueurs
        zone_joueurs = tk.Frame(self._table_frame, bg=COULEUR_FOND)
        zone_joueurs.pack(expand=True, fill=tk.BOTH, padx=20, pady=12)

        for i, j in enumerate(jeu.joueurs):
            ligne, colonne = divmod(i, 4)
            zone_joueurs.grid_columnconfigure(colonne, weight=1)
            zone_joueurs.grid_rowconfigure(ligne, weight=1)

            frame = tk.Frame(zone_joueurs, bg=COULEUR_CARTE, padx=12, pady=10,
                             highlightbackground=COULEUR_BARRE, highlightthickness=2)
            frame.grid(row=ligne, column=colonne, padx=8, pady=8, sticky="nsew")

            header = tk.Frame(frame, bg=COULEUR_CARTE)
            header.pack(fill=tk.X, pady=(0, 4))
            nom = tk.Label(header, text=j.nom, font=POLICE_JOUEUR, bg=COULEUR_CARTE, fg=COULEUR_ENCRE)
            nom.pack(side=tk.LEFT)
            score_total = tk.Label(header, text="TOTAL : 0 / 200", font=POLICE_TEXTE,
                                   bg=COULEUR_CARTE, fg=COULEUR_VERT)
            score_total.pack(side=tk.RIGHT)
            statut = tk.Label(frame, text="", font=POLICE_TEXTE, bg=COULEUR_CARTE, fg=COULEUR_BARRE)
            statut.pack(anchor="w")
            score_round = tk.Label(frame, text="", font=POLICE_TEXTE, bg=COULEUR_CARTE, fg=COULEUR_ENCRE)
            score_round.pack(anchor="w", pady=(2, 6))
            zone_cartes = tk.Frame(frame, bg=COULEUR_CARTE)
            zone_cartes.pack(anchor="w", fill=tk.BOTH, expand=True)

            self._widgets[j] = {"frame": frame, "header": header, "nom": nom,
                                "score_total": score_total, "statut": statut,
                                "score_round": score_round, "zone_cartes": zone_cartes}

    def _montrer_actions(self, oui: bool) -> None:
        """Alterne entre les boutons ENCORE/STOP et le bouton MANCHE SUIVANTE."""
        if oui == self._actions_visibles:
            return
        if oui:
            self.btn_manche_suivante.pack_forget()
            self.btn_encore.pack(side=tk.LEFT, padx=20)
            self.btn_stop.pack(side=tk.LEFT, padx=20)
        else:
            self.btn_encore.pack_forget()
            self.btn_stop.pack_forget()
            self.btn_manche_suivante.pack()
        self._actions_visibles = oui

    # ==================================================================
    # Interface appelée par le contrôleur
    # ==================================================================
    def planifier(self, delai_ms, fonction) -> None:
        self._after_ids.append(self.root.after(delai_ms, fonction))

    def activer_boutons(self, actif, joueur) -> None:
        etat = tk.NORMAL if actif else tk.DISABLED
        self.btn_encore.config(state=etat)
        self.btn_stop.config(state=etat)
        if actif and joueur is not None:
            self.tour_label.config(text=f"Stop ou Encore ? Tour de {joueur.nom} !")

    def afficher_message(self, texte) -> None:
        if self._table_frame is None:       # encore sur le menu : avertissement
            messagebox.showwarning("Attention", texte)
        else:
            self.tour_label.config(text=texte)

    def afficher_evenement(self, joueur, action, carte) -> None:
        pass  # le plateau montre déjà la carte piochée et le statut (rafraîchi juste après)

    def rafraichir(self, jeu) -> None:
        self._jeu = jeu
        en_cours = not jeu.round_termine()
        courant = jeu.joueur_courant
        if en_cours:
            self._montrer_actions(True)

        for j in jeu.joueurs:
            ui = self._widgets[j]
            actif = en_cours and j is courant and j.status == "IN"
            fond = COULEUR_CARTE_ACTIF if actif else COULEUR_CARTE
            ui["frame"].config(bg=fond,
                               highlightbackground=COULEUR_CORAIL if actif else COULEUR_BARRE,
                               highlightthickness=4 if actif else 2)
            for cle in ("header", "nom", "score_total", "statut", "score_round", "zone_cartes"):
                ui[cle].config(bg=fond)

            points = j.calculer_score()
            if j.status == "IN":
                ui["statut"].config(text="Statut : IN (En jeu)", fg=COULEUR_BARRE)
                ui["score_round"].config(text=f"Points en jeu : {points} pts", fg=COULEUR_ENCRE)
            elif j.status == "STAY":
                ui["statut"].config(text=f"Statut : ARRÊTÉ (+{points} pts)", fg=COULEUR_AZUR)
                ui["score_round"].config(text=f"Points sécurisés : {points} pts", fg=COULEUR_AZUR)
            else:
                ui["statut"].config(text="Statut : ÉLIMINÉ (Doublon !)", fg=COULEUR_CORAIL)
                ui["score_round"].config(text="Points en jeu : 0 pt (Perdu)", fg=COULEUR_CORAIL)
            ui["score_total"].config(text=f"TOTAL : {j.score} / 200")

            self._afficher_cartes(ui["zone_cartes"], j.cartes, fond)

        self.info_pile_label.config(text=f"Pioche : {len(jeu.pile)} cartes")
        if en_cours:
            self.tour_label.config(text=f"Tour de {courant.nom}...")

    def _afficher_cartes(self, zone, cartes, fond) -> None:
        for widget in zone.winfo_children():
            widget.destroy()
        if not cartes:
            tk.Label(zone, text="Aucune carte", font=POLICE_TEXTE, bg=fond,
                     fg="#7F8C8D").pack(side=tk.LEFT)
            return
        for idx, carte in enumerate(cartes):
            img = self._image_carte(carte)
            if img:
                lbl = tk.Label(zone, image=img, bg=fond, bd=0)
                lbl.image = img  # garde une référence, sinon l'image disparaît
            else:
                lbl = tk.Label(zone, text=carte.valeur, font=POLICE_TEXTE, bg=COULEUR_JAUNE,
                               fg=COULEUR_ENCRE, width=4, height=2, bd=0)
            lbl.grid(row=idx // 4, column=idx % 4, padx=2, pady=2)

    def afficher_fin_round(self, gains, scores) -> None:
        self._montrer_actions(False)
        jeu = self._jeu
        flip7 = [j for j in jeu.joueurs if j.a_flip7()] if jeu.flip7_atteint else []
        if flip7:
            message = f"FLIP 7 ! {flip7[0].nom} aligne 7 cartes (+15 pts) !"
        elif not jeu.pile:
            message = "Fin du round ! La pioche est vide."
        else:
            message = "Fin du round ! Tous les joueurs ont terminé."
        self.tour_label.config(text=message)

    def afficher_gagnant(self, gagnant) -> None:
        self.btn_manche_suivante.pack_forget()
        self.tour_label.config(text=f"🏆 VICTOIRE DE {gagnant.nom.upper()} AVEC {gagnant.score} POINTS ! 🏆")

        cadre = tk.Frame(self._table_frame, bg=COULEUR_CARTE, padx=45, pady=35,
                         highlightbackground=COULEUR_JAUNE, highlightthickness=5)
        cadre.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        self._victoire_frame = cadre

        tk.Label(cadre, text="🏆 PARTIE TERMINÉE ! 🏆", font=("Comic Sans MS", 24, "bold"),
                 bg=COULEUR_CARTE, fg=COULEUR_CORAIL).pack(pady=(0, 10))
        tk.Label(cadre, text=f"{gagnant.nom} remporte la victoire\navec {gagnant.score} points !",
                 font=("Trebuchet MS", 16, "bold"), bg=COULEUR_CARTE, fg=COULEUR_ENCRE).pack(pady=(0, 20))

        classement = tk.Frame(cadre, bg=COULEUR_CARTE)
        classement.pack(pady=(0, 25), fill=tk.X)
        medailles = {1: "🥇", 2: "🥈", 3: "🥉"}
        for rang, j in enumerate(sorted(self._jeu.joueurs, key=lambda p: p.score, reverse=True), start=1):
            tk.Label(classement, text=f"{medailles.get(rang, f'#{rang}')}  {j.nom} : {j.score} pts",
                     font=("Trebuchet MS", 12, "bold"), bg=COULEUR_CARTE,
                     fg=COULEUR_BARRE if rang == 1 else COULEUR_ENCRE).pack(anchor="w", pady=2)

        boutons = tk.Frame(cadre, bg=COULEUR_CARTE)
        boutons.pack()
        self._bouton(boutons, "REJOUER", COULEUR_JAUNE, COULEUR_ENCRE, COULEUR_JAUNE_HOVER,
                     self._on_rejouer, padx=25).pack(side=tk.LEFT, padx=10)
        self._bouton(boutons, "RETOUR AU MENU", COULEUR_CORAIL, COULEUR_CREME_VIF,
                     COULEUR_CORAIL_HOVER, self.afficher_menu, padx=25).pack(side=tk.LEFT, padx=10)

    def _on_rejouer(self) -> None:
        self._victoire_frame.destroy()
        self._victoire_frame = None
        self.controleur.rejouer()

    # ==================================================================
    # Règles
    # ==================================================================
    def afficher_regles(self) -> None:
        if self._regles_overlay is not None:
            self._regles_overlay.destroy()
        overlay = tk.Frame(self.root, bg=COULEUR_CARTE, padx=30, pady=25,
                           highlightbackground=COULEUR_ENCRE, highlightthickness=3)
        overlay.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        self._regles_overlay = overlay

        haut = tk.Frame(overlay, bg=COULEUR_CARTE)
        haut.pack(fill=tk.X, pady=(0, 12))
        tk.Label(haut, text="📜 RÈGLES DU FLIP 7", font=("Comic Sans MS", 16, "bold"),
                 bg=COULEUR_CARTE, fg=COULEUR_CORAIL).pack(side=tk.LEFT)
        self._bouton(haut, "✕", COULEUR_CORAIL, COULEUR_CREME_VIF, COULEUR_CORAIL_HOVER,
                     overlay.destroy, police=("Trebuchet MS", 12, "bold"), padx=8, pady=2
                     ).pack(side=tk.RIGHT, padx=(20, 0))

        texte = (
            "🎯 OBJECTIF : Être le premier à atteindre 200 points.\n\n"
            "🃏 DÉROULEMENT D'UN TOUR :\n"
            "• ENCORE ! : Pioche une carte pour augmenter tes points.\n"
            "• STOP ! : Sécurise tes points actuels et quitte la manche.\n\n"
            "💥 DOUBLON : Si tu pioches un chiffre que tu possèdes déjà,\n"
            "tu es éliminé de la manche et perds tous tes points en jeu !\n\n"
            "🌟 BONUS FLIP 7 : Aligne 7 chiffres différents pour finir\n"
            "la manche immédiatement avec +15 points bonus !\n\n"
            "🔢 CARTES : uniquement des chiffres de 0 à 12."
        )
        tk.Label(overlay, text=texte, font=("Trebuchet MS", 11, "bold"), bg=COULEUR_CARTE,
                 fg=COULEUR_ENCRE, justify=tk.LEFT).pack(anchor="w")
