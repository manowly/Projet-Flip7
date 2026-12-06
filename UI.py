import os
import random
from tkinter import *
from tkinter import messagebox

from Model.joueur import Joueur
from Model.humain import Humain
from Model.ia_random import IARandom
from Model.ia_strat import IAStrat
from Model.jeu_flip import JeuFlip, liste_cartes
from Model.carte import Carte


# ==========================================
# PALETTE DE COULEURS & POLICES FLIP 7
# ==========================================
COULEUR_FOND = "#85CED1"          # Turquoise pastel (fond boîte)
COULEUR_BARRE = "#009BA8"         # Bleu canard profond
COULEUR_CARTE = "#FAF4E6"         # Crème papier rétro
COULEUR_CARTE_ACTIF = "#FFF8CC"   # Jaune très pâle pour le joueur actif
COULEUR_ENCRE = "#1B1464"         # Bleu nuit profond (textes)
COULEUR_JAUNE = "#FFE600"         # Jaune vif électrique (ENCORE / LANCER)
COULEUR_JAUNE_HOVER = "#FFF04D"
COULEUR_CORAIL = "#FF5A43"        # Corail vif (STOP / ÉLIMINÉ)
COULEUR_CORAIL_HOVER = "#FF7966"
COULEUR_AZUR = "#3BA9D0"          # Bleu azur (MANCHE SUIVANTE / ARRÊTÉ)
COULEUR_AZUR_HOVER = "#5DADE2"
COULEUR_CREME_VIF = "#FFFDF7"     # Blanc crème très lisible sur le bleu

POLICE_TITRE_FUNKY = ("Comic Sans MS", 18, "bold")
POLICE_BOUTON = ("Trebuchet MS", 14, "bold")
POLICE_JOUEUR = ("Trebuchet MS", 13, "bold")
POLICE_TEXTE = ("Trebuchet MS", 10, "bold")
POLICE_MENU = ("Trebuchet MS", 14, "bold")


# ==========================================
# CLASSE CARTE AVEC GESTION DES IMAGES .PNG
# ==========================================
class CarteUI(Carte):
    _cache_images: dict[str, PhotoImage] = {}

    _correspondance_noms: dict[str, str] = {
        "flip3": "flip-three",
        "2nd chance": "second-chance",
        "stop": "freeze",
        "+2": "plus2",
        "+4": "plus4",
        "+6": "plus6",
        "+8": "plus8",
        "+10": "plus10",
        "x2": "fois2",
    }

    def __init__(self, valeur: str) -> None:
        if valeur == "+6":
            self.valeur = "+6"
        else:
            super().__init__(valeur)

    def __eq__(self, other) -> bool:
        return isinstance(other, Carte) and self.valeur == other.valeur

    def __str__(self) -> str:
        return self.valeur

    def get_image(self) -> PhotoImage | None:
        """Charge et met en cache l'image images/cartes/<nom_fichier>.png."""
        if self.valeur in CarteUI._cache_images:
            return CarteUI._cache_images[self.valeur]

        nom_fichier = self._correspondance_noms.get(self.valeur, self.valeur)
        chemin = os.path.join("images", "cartes", f"{nom_fichier}.png")

        if os.path.exists(chemin):
            try:
                img = PhotoImage(file=chemin)
                if img.width() > 90:
                    facteur = max(1, img.width() // 70)
                    img = img.subsample(facteur, facteur)
                CarteUI._cache_images[self.valeur] = img
                return img
            except Exception as e:
                print(f"Erreur chargement image {chemin} : {e}")
        return None


# ==========================================
# VARIABLES GLOBALES DE L'INTERFACE
# ==========================================
UiFlip7 = Tk()
UiFlip7.title("FLIP 7")
try:
    UiFlip7.state("zoomed")
except Exception:
    UiFlip7.attributes("-zoomed", True)
UiFlip7.resizable(True, True)
UiFlip7.configure(bg=COULEUR_FOND)

nb_joueurs_locaux = IntVar(value=2)
nb_ia_random = IntVar(value=1)
nb_ia_strat = IntVar(value=1)

partie: JeuFlip | None = None
widgets_joueurs = {}
index_joueur_actuel = 0

table_frame = None
tour_label = None
info_pile_label = None
btn_encore = None
btn_stop = None
btn_manche_suivante = None


# ==========================================
# GESTION DE LA PARTIE
# ==========================================
def lancer_partie():
    global partie, widgets_joueurs, index_joueur_actuel

    locaux = nb_joueurs_locaux.get()
    random_ia = nb_ia_random.get()
    strat_ia = nb_ia_strat.get()

    if locaux + random_ia + strat_ia < 2:
        messagebox.showwarning(
            "Attention", "Il faut au moins 2 joueurs pour lancer une partie !"
        )
        return

    liste_joueurs: list[Joueur] = []
    for i in range(1, locaux + 1):
        liste_joueurs.append(Humain(f"Joueur {i}"))
    for i in range(1, random_ia + 1):
        liste_joueurs.append(IARandom(f"IA Random {i}"))
    for i in range(1, strat_ia + 1):
        liste_joueurs.append(IAStrat(f"IA Strat {i}"))

    partie = JeuFlip(liste_joueurs)
    widgets_joueurs = {}

    menu_frame.place_forget()
    afficher_table()
    demarrer_nouveau_round()


def demarrer_nouveau_round():
    global index_joueur_actuel

    for j in partie.joueurs:
        j.status = "IN"
        j.clear_cartes()
        widgets_joueurs[j]["raison_out"] = None
        widgets_joueurs[j]["points_sauves"] = 0

    partie.tour = 0
    partie.pile = [CarteUI(val) for val in liste_cartes]
    random.shuffle(partie.pile)

    for j in partie.joueurs:
        if partie.pile:
            j.ajouter_carte(partie.pile.pop())

    index_joueur_actuel = 0
    btn_manche_suivante.pack_forget()
    btn_encore.pack(side=LEFT, padx=20)
    btn_stop.pack(side=LEFT, padx=20)

    rafraichir_affichage_joueurs()
    actualiser_tour()


def retour_menu():
    if table_frame:
        table_frame.destroy()
    menu_frame.place(relx=0.5, rely=0.5, anchor=CENTER)


def executer_action(action: str):
    joueur = partie.joueurs[index_joueur_actuel]

    if action == Joueur.CONTINUER:
        if partie.pile:
            carte_piochee = partie.pile.pop()
            joueur.ajouter_carte(carte_piochee)

            # Si ajouter_carte() passe le joueur OUT, c'est qu'il a pioché un doublon
            if joueur.status == "OUT":
                widgets_joueurs[joueur]["raison_out"] = "DOUBLON"

            elif joueur.is_flip7():
                joueur.score += 15
                terminer_round_actuel(
                    f"FLIP 7 ! {joueur.nom} aligne 7 cartes (+15 pts) !"
                )
                return

    elif action == Joueur.RESTER:
        points_gagnes = joueur.calculer_score()
        joueur.score += points_gagnes
        joueur.status = "OUT"
        widgets_joueurs[joueur]["raison_out"] = "STOP"
        widgets_joueurs[joueur]["points_sauves"] = points_gagnes

    rafraichir_affichage_joueurs()
    passer_au_joueur_suivant()


def passer_au_joueur_suivant():
    global index_joueur_actuel

    joueurs_in = [j for j in partie.joueurs if j.status == "IN"]
    if not joueurs_in:
        terminer_round_actuel("Fin du round ! Tous les joueurs ont terminé.")
        return

    while True:
        index_joueur_actuel = (index_joueur_actuel + 1) % len(partie.joueurs)
        if partie.joueurs[index_joueur_actuel].status == "IN":
            break

    actualiser_tour()


def terminer_round_actuel(message: str):
    rafraichir_affichage_joueurs()
    partie.finir_round()
    rafraichir_scores_totaux()

    btn_encore.pack_forget()
    btn_stop.pack_forget()

    if partie.has_winner():
        gagnant = partie.get_winner()
        tour_label.config(
            text=f"🏆 VICTOIRE DE {gagnant.nom.upper()} AVEC {gagnant.score} POINTS ! 🏆"
        )
        afficher_ecran_victoire(gagnant)
    else:
        tour_label.config(text=message)
        btn_manche_suivante.pack()


def afficher_ecran_victoire(gagnant: Joueur):
    """Affiche un panneau de victoire élégant par-dessus la table avec le classement final."""
    victoire_frame = Frame(
        table_frame,
        bg=COULEUR_CARTE,
        padx=45,
        pady=35,
        highlightbackground=COULEUR_JAUNE,
        highlightthickness=5,
    )
    victoire_frame.place(relx=0.5, rely=0.5, anchor=CENTER)

    Label(
        victoire_frame,
        text="🏆 PARTIE TERMINÉE ! 🏆",
        font=("Comic Sans MS", 24, "bold"),
        bg=COULEUR_CARTE,
        fg=COULEUR_CORAIL,
    ).pack(pady=(0, 10))

    Label(
        victoire_frame,
        text=f"{gagnant.nom} remporte la victoire\navec {gagnant.score} points !",
        font=("Trebuchet MS", 16, "bold"),
        bg=COULEUR_CARTE,
        fg=COULEUR_ENCRE,
    ).pack(pady=(0, 20))

    classement_frame = Frame(victoire_frame, bg=COULEUR_CARTE)
    classement_frame.pack(pady=(0, 25), fill=X)

    joueurs_tries = sorted(partie.joueurs, key=lambda j: j.score, reverse=True)
    for rang, j in enumerate(joueurs_tries, start=1):
        couleur_rang = COULEUR_BARRE if rang == 1 else COULEUR_ENCRE
        medaille = (
            "🥇"
            if rang == 1
            else ("🥈" if rang == 2 else ("🥉" if rang == 3 else f"#{rang}"))
        )
        Label(
            classement_frame,
            text=f"{medaille}  {j.nom} : {j.score} pts",
            font=("Trebuchet MS", 12, "bold"),
            bg=COULEUR_CARTE,
            fg=couleur_rang,
        ).pack(anchor="w", pady=2)

    boutons_fin = Frame(victoire_frame, bg=COULEUR_CARTE)
    boutons_fin.pack()

    def rejouer_meme_config():
        victoire_frame.destroy()
        for j in partie.joueurs:
            j.score = 0
        demarrer_nouveau_round()

    Button(
        boutons_fin,
        text="REJOUER",
        font=POLICE_BOUTON,
        bg=COULEUR_JAUNE,
        fg=COULEUR_ENCRE,
        activebackground=COULEUR_JAUNE_HOVER,
        activeforeground=COULEUR_ENCRE,
        cursor="hand2",
        bd=0,
        padx=25,
        pady=10,
        command=rejouer_meme_config,
    ).pack(side=LEFT, padx=10)

    Button(
        boutons_fin,
        text="RETOUR AU MENU",
        font=POLICE_BOUTON,
        bg=COULEUR_CORAIL,
        fg=COULEUR_CREME_VIF,
        activebackground=COULEUR_CORAIL_HOVER,
        activeforeground=COULEUR_CREME_VIF,
        cursor="hand2",
        bd=0,
        padx=25,
        pady=10,
        command=retour_menu,
    ).pack(side=LEFT, padx=10)


def actualiser_tour():
    joueur_courant = partie.joueurs[index_joueur_actuel]

    for j in partie.joueurs:
        ui = widgets_joueurs[j]
        est_actif = j == joueur_courant
        fond_actuel = COULEUR_CARTE_ACTIF if est_actif else COULEUR_CARTE

        ui["frame"].config(
            bg=fond_actuel,
            highlightbackground=COULEUR_CORAIL if est_actif else COULEUR_BARRE,
            highlightthickness=4 if est_actif else 2,
        )
        ui["header"].config(bg=fond_actuel)
        ui["nom"].config(bg=fond_actuel)
        ui["score_total"].config(bg=fond_actuel,fg="#00A37C")
        ui["statut"].config(bg=fond_actuel)
        ui["score_round"].config(bg=fond_actuel)
        ui["zone_cartes"].config(bg=fond_actuel)
        for enfant in ui["zone_cartes"].winfo_children():
            enfant.config(bg=fond_actuel)

    info_pile_label.config(text=f"Pioche : {len(partie.pile)} cartes")
    tour_label.config(text=f"Stop ou Encore ? Tour de {joueur_courant.nom} !")

    if isinstance(joueur_courant, Humain):
        btn_encore.config(state=NORMAL)
        btn_stop.config(state=NORMAL)
    else:
        btn_encore.config(state=DISABLED)
        btn_stop.config(state=DISABLED)
        UiFlip7.after(
            800, lambda: executer_action(partie.demander_action(joueur_courant))
        )


# ==========================================
# MISE À JOUR VISUELLE DES CARTES ET SCORES
# ==========================================
def rafraichir_affichage_joueurs():
    for j in partie.joueurs:
        ui = widgets_joueurs[j]
        fond_carte = ui["frame"].cget("bg")

        if j.status == "IN":
            points_round = j.calculer_score()
            ui["statut"].config(text="Statut : IN (En jeu)", fg=COULEUR_BARRE)
            ui["score_round"].config(
                text=f"Points en jeu : {points_round} pts", fg=COULEUR_ENCRE
            )
        else:
            if ui["raison_out"] == "STOP":
                pts = ui["points_sauves"]
                ui["statut"].config(
                    text=f"Statut : ARRÊTÉ (+{pts} pts)", fg=COULEUR_AZUR
                )
                ui["score_round"].config(
                    text=f"Points sécurisés : {pts} pts", fg=COULEUR_AZUR
                )
            else:
                ui["statut"].config(
                    text="Statut : ÉLIMINÉ (Doublon !)", fg=COULEUR_CORAIL
                )
                ui["score_round"].config(
                    text="Points en jeu : 0 pt (Perdu)", fg=COULEUR_CORAIL
                )

        ui["score_total"].config(text=f"TOTAL : {j.score} / 200")

        zone_main = ui["zone_cartes"]
        for widget in zone_main.winfo_children():
            widget.destroy()

        if not j.cartes:
            Label(
                zone_main,
                text="Aucune carte",
                font=POLICE_TEXTE,
                bg=fond_carte,
                fg="#7F8C8D",
            ).pack(side=LEFT)
        else:
            for idx, carte in enumerate(j.cartes):
                ligne_carte = idx // 4
                col_carte = idx % 4

                img = carte.get_image() if isinstance(carte, CarteUI) else None
                if img:
                    lbl = Label(zone_main, image=img, bg=fond_carte, bd=0)
                    lbl.image = img
                else:
                    lbl = Label(
                        zone_main,
                        text=str(carte),
                        font=POLICE_TEXTE,
                        bg=COULEUR_JAUNE,
                        fg=COULEUR_ENCRE,
                        width=4,
                        height=2,
                        bd=0,
                    )
                lbl.grid(row=ligne_carte, column=col_carte, padx=2, pady=2)


def rafraichir_scores_totaux():
    for j in partie.joueurs:
        widgets_joueurs[j]["score_total"].config(
            text=f"TOTAL : {j.score} / 200"
        )

def afficher_regles():
    """Ouvre un encart par-dessus l'écran actuel avec le résumé des règles et une croix."""
    overlay = Frame(
        UiFlip7,
        bg=COULEUR_CARTE,
        padx=30,
        pady=25,
        highlightbackground=COULEUR_ENCRE,
        highlightthickness=3,
    )
    overlay.place(relx=0.5, rely=0.5, anchor=CENTER)

    # En-tête avec le titre et la petite croix de fermeture
    top_regles = Frame(overlay, bg=COULEUR_CARTE)
    top_regles.pack(fill=X, pady=(0, 12))

    Label(
        top_regles,
        text="📜 RÈGLES DU FLIP 7",
        font=("Comic Sans MS", 16, "bold"),
        bg=COULEUR_CARTE,
        fg=COULEUR_CORAIL,
    ).pack(side=LEFT)

    Button(
        top_regles,
        text="✕",
        font=("Trebuchet MS", 12, "bold"),
        bg=COULEUR_CORAIL,
        fg=COULEUR_CREME_VIF,
        activebackground=COULEUR_CORAIL_HOVER,
        activeforeground=COULEUR_CREME_VIF,
        bd=0,
        padx=8,
        pady=2,
        cursor="hand2",
        command=overlay.destroy,
    ).pack(side=RIGHT, padx=(20, 0))

    texte_regles = (
        "🎯 OBJECTIF : Être le premier à atteindre 200 points.\n\n"
        "🃏 DÉROULEMENT D'UN TOUR :\n"
        "• ENCORE ! : Pioche une carte pour augmenter tes points.\n"
        "• STOP ! : Sécurise tes points actuels et quitte la manche.\n\n"
        "💥 DOUBLON : Si tu pioches un chiffre que tu possèdes déjà,\n"
        "tu es éliminé de la manche et perds tous tes points en jeu !\n\n"
        "🌟 BONUS FLIP 7 : Aligne 7 chiffres différents pour finir\n"
        "la manche immédiatement avec +15 points bonus !\n\n"
        "⚡ CARTES SPÉCIALES :\n"
        "• +2 à +10 / x2 : Augmentent ou doublent tes points.\n"
        "• Freeze / Flip 3 / 2nd Chance : Cartes action du paquet."
    )

    Label(
        overlay,
        text=texte_regles,
        font=("Trebuchet MS", 11, "bold"),
        bg=COULEUR_CARTE,
        fg=COULEUR_ENCRE,
        justify=LEFT,
    ).pack(anchor="w")

# ==========================================
# INTERFACE DE LA TABLE DE JEU
# ==========================================
def afficher_table():
    global table_frame, tour_label, info_pile_label, btn_encore, btn_stop, btn_manche_suivante

    table_frame = Frame(UiFlip7, bg=COULEUR_FOND)
    table_frame.pack(fill=BOTH, expand=True)

    # 1. Barre du haut
    top_bar = Frame(
        table_frame,
        bg=COULEUR_BARRE,
        pady=10,
        padx=20,
    )
    top_bar.pack(fill=X, side=TOP)

    Button(
        top_bar,
        text="← MENU",
        font=POLICE_TEXTE,
        bg=COULEUR_CORAIL,
        fg=COULEUR_CREME_VIF,
        activebackground=COULEUR_CORAIL_HOVER,
        activeforeground=COULEUR_CREME_VIF,
        bd=0,
        padx=14,
        pady=6,
        cursor="hand2",
        command=retour_menu,
    ).pack(side=LEFT)

    Button(
        top_bar,
        text="RÈGLES",
        font=POLICE_TEXTE,
        bg=COULEUR_JAUNE,
        fg=COULEUR_ENCRE,
        activebackground=COULEUR_JAUNE_HOVER,
        activeforeground=COULEUR_ENCRE,
        bd=0,
        padx=14,
        pady=6,
        cursor="hand2",
        command=afficher_regles,
    ).pack(side=LEFT, padx=(10, 0))

    tour_label = Label(
        top_bar,
        text="",
        font=POLICE_TITRE_FUNKY,
        bg=COULEUR_BARRE,
        fg=COULEUR_CREME_VIF,
    )
    tour_label.pack(side=LEFT, expand=True)

    info_pile_label = Label(
        top_bar,
        text="Pioche : 94 cartes",
        font=POLICE_TEXTE,
        bg=COULEUR_BARRE,
        fg=COULEUR_CREME_VIF,
    )
    info_pile_label.pack(side=RIGHT)

    # 2. Barre d'actions en bas
    bottom_bar = Frame(
        table_frame,
        bg=COULEUR_BARRE,
        pady=12,
        height=85,
    )
    bottom_bar.pack(fill=X, side=BOTTOM)
    bottom_bar.pack_propagate(False)

    btn_container = Frame(bottom_bar, bg=COULEUR_BARRE)
    btn_container.pack(expand=True)

    btn_encore = Button(
        btn_container,
        text="ENCORE !",
        font=POLICE_BOUTON,
        bg=COULEUR_JAUNE,
        fg=COULEUR_ENCRE,
        activebackground=COULEUR_JAUNE_HOVER,
        activeforeground=COULEUR_ENCRE,
        cursor="hand2",
        bd=0,
        padx=32,
        pady=10,
        command=lambda: executer_action(Joueur.CONTINUER),
    )
    btn_encore.pack(side=LEFT, padx=20)

    btn_stop = Button(
        btn_container,
        text="STOP !",
        font=POLICE_BOUTON,
        bg=COULEUR_CORAIL,
        fg=COULEUR_CREME_VIF,
        activebackground=COULEUR_CORAIL_HOVER,
        activeforeground=COULEUR_CREME_VIF,
        cursor="hand2",
        bd=0,
        padx=32,
        pady=10,
        command=lambda: executer_action(Joueur.RESTER),
    )
    btn_stop.pack(side=LEFT, padx=20)

    btn_manche_suivante = Button(
        btn_container,
        text="MANCHE SUIVANTE →",
        font=POLICE_BOUTON,
        bg=COULEUR_AZUR,
        fg=COULEUR_CREME_VIF,
        activebackground=COULEUR_AZUR_HOVER,
        activeforeground=COULEUR_CREME_VIF,
        cursor="hand2",
        bd=0,
        padx=32,
        pady=10,
        command=demarrer_nouveau_round,
    )

    # 3. Grille des joueurs
    zone_joueurs = Frame(table_frame, bg=COULEUR_FOND)
    zone_joueurs.pack(expand=True, fill=BOTH, padx=20, pady=12)

    colonnes_max = 4
    for i, j in enumerate(partie.joueurs):
        ligne = i // colonnes_max
        colonne = i % colonnes_max

        zone_joueurs.grid_columnconfigure(colonne, weight=1)
        zone_joueurs.grid_rowconfigure(ligne, weight=1)

        p_frame = Frame(
            zone_joueurs,
            bg=COULEUR_CARTE,
            padx=12,
            pady=10,
            highlightbackground=COULEUR_BARRE,
            highlightthickness=2,
        )
        p_frame.grid(row=ligne, column=colonne, padx=8, pady=8, sticky="nsew")

        header_frame = Frame(p_frame, bg=COULEUR_CARTE)
        header_frame.pack(fill=X, pady=(0, 4))

        lbl_nom = Label(
            header_frame,
            text=j.nom,
            font=POLICE_JOUEUR,
            bg=COULEUR_CARTE,
            fg=COULEUR_ENCRE,
        )
        lbl_nom.pack(side=LEFT)

        lbl_score_total = Label(
            header_frame,
            text="TOTAL : 0 / 200",
            font=POLICE_TEXTE,
            bg=COULEUR_CARTE,
            fg=COULEUR_CORAIL,
        )
        lbl_score_total.pack(side=RIGHT)

        lbl_statut = Label(
            p_frame,
            text="Statut : IN",
            font=POLICE_TEXTE,
            bg=COULEUR_CARTE,
            fg=COULEUR_BARRE,
        )
        lbl_statut.pack(anchor="w")

        lbl_score_round = Label(
            p_frame,
            text="Points en jeu : 0 pt",
            font=POLICE_TEXTE,
            bg=COULEUR_CARTE,
            fg=COULEUR_ENCRE,
        )
        lbl_score_round.pack(anchor="w", pady=(2, 6))

        zone_cartes = Frame(p_frame, bg=COULEUR_CARTE)
        zone_cartes.pack(anchor="w", fill=BOTH, expand=True)

        widgets_joueurs[j] = {
            "frame": p_frame,
            "header": header_frame,
            "nom": lbl_nom,
            "score_total": lbl_score_total,
            "statut": lbl_statut,
            "score_round": lbl_score_round,
            "zone_cartes": zone_cartes,
            "raison_out": None,
            "points_sauves": 0,
        }


# ==========================================
# MENU PRINCIPAL
# ==========================================
menu_frame = Frame(UiFlip7, bg=COULEUR_FOND)
menu_frame.place(relx=0.5, rely=0.5, anchor=CENTER)

try:
    logo = PhotoImage(file="images/logoFlip.png").subsample(2, 2)
    icone = PhotoImage(file="images/petitLogo.png")
    UiFlip7.iconphoto(False, icone)
    Label(menu_frame, image=logo, bg=COULEUR_FOND).pack(pady=(0, 20))
except Exception:
    Label(
        menu_frame,
        text="FLIP 7",
        font=("Comic Sans MS", 42, "bold"),
        bg=COULEUR_FOND,
        fg=COULEUR_JAUNE,
    ).pack(pady=(0, 20))

card_frame = Frame(
    menu_frame,
    bg=COULEUR_CARTE,
    padx=40,
    pady=25,
    highlightbackground=COULEUR_BARRE,
    highlightthickness=3,
)
card_frame.pack()

Label(
    card_frame,
    text="Joueurs Locaux :",
    font=POLICE_MENU,
    bg=COULEUR_CARTE,
    fg=COULEUR_ENCRE,
).grid(row=0, column=0, sticky="w", pady=10, padx=(0, 30))
Spinbox(
    card_frame,
    from_=0,
    to=8,
    textvariable=nb_joueurs_locaux,
    font=POLICE_MENU,
    width=5,
    justify="center",
    state="readonly",
    fg=COULEUR_ENCRE,
    readonlybackground=COULEUR_CARTE_ACTIF,
).grid(row=0, column=1, pady=10)

Label(
    card_frame,
    text="IA Random :",
    font=POLICE_MENU,
    bg=COULEUR_CARTE,
    fg=COULEUR_ENCRE,
).grid(row=1, column=0, sticky="w", pady=10, padx=(0, 30))
Spinbox(
    card_frame,
    from_=0,
    to=8,
    textvariable=nb_ia_random,
    font=POLICE_MENU,
    width=5,
    justify="center",
    state="readonly",
    fg=COULEUR_ENCRE,
    readonlybackground=COULEUR_CARTE_ACTIF,
).grid(row=1, column=1, pady=10)

Label(
    card_frame,
    text="IA Strat :",
    font=POLICE_MENU,
    bg=COULEUR_CARTE,
    fg=COULEUR_ENCRE,
).grid(row=2, column=0, sticky="w", pady=10, padx=(0, 30))
Spinbox(
    card_frame,
    from_=0,
    to=8,
    textvariable=nb_ia_strat,
    font=POLICE_MENU,
    width=5,
    justify="center",
    state="readonly",
    fg=COULEUR_ENCRE,
    readonlybackground=COULEUR_CARTE_ACTIF,
).grid(row=2, column=1, pady=10)

Button(
    menu_frame,
    text="LANCER LA PARTIE",
    font=("Trebuchet MS", 16, "bold"),
    bg=COULEUR_JAUNE,
    fg=COULEUR_ENCRE,
    activebackground=COULEUR_JAUNE_HOVER,
    activeforeground=COULEUR_ENCRE,
    cursor="hand2",
    bd=0,
    padx=35,
    pady=14,
    command=lancer_partie,
).pack(pady=(25, 0))

Button(
    menu_frame,
    text="RÈGLES",
    font=POLICE_TEXTE,
    bg=COULEUR_BARRE,
    fg=COULEUR_CREME_VIF,
    activebackground=COULEUR_AZUR,
    activeforeground=COULEUR_CREME_VIF,
    cursor="hand2",
    bd=0,
    padx=20,
    pady=8,
    command=afficher_regles,
).pack(pady=(12, 0))

UiFlip7.mainloop()