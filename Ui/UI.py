from tkinter import *

UiFlip7 = Tk()
UiFlip7.title("FLIP 7")
UiFlip7.geometry("900x550")
UiFlip7.resizable(False, False)
UiFlip7.configure(bg="#F7FEBD")


nb_joueurs_locaux = IntVar(value=2)
nb_joueurs_ia = IntVar(value=0)


def lancer_partie():
    locaux = nb_joueurs_locaux.get()
    ia = nb_joueurs_ia.get()
    print(f"Lancement : {locaux} Humain(s) et {ia} IA")


menu_frame = Frame(UiFlip7, bg="#F7FEBD")
menu_frame.place(relx=0.5, rely=0.5, anchor=CENTER)

logo = PhotoImage(file="images/logoFlip.png")
logo = logo.subsample(2, 2)

icone = PhotoImage(file="images/petitLogo.png")
UiFlip7.iconphoto(False, icone)

Label(menu_frame, image=logo, bg="#F7FEBD").pack(pady=(0, 20))


card_frame = Frame(
    menu_frame,
    bg="#FFFFFF",
    padx=40,
    pady=30,
    highlightbackground="#D5DBDB",
    highlightthickness=2,
)
card_frame.pack()

Label(
    card_frame,
    text="Joueurs Locaux :",
    font=("Helvetica", 14, "bold"),
    bg="#FFFFFF",
    fg="#2C3E50",
).grid(row=0, column=0, sticky="w", pady=15, padx=(0, 30))

Spinbox(
    card_frame,
    from_=0,
    to=8,
    textvariable=nb_joueurs_locaux,
    font=("Helvetica", 14),
    width=5,
    justify="center",
    state="readonly",
).grid(row=0, column=1, pady=15)


Label(
    card_frame,
    text="Joueurs IA :",
    font=("Helvetica", 14, "bold"),
    bg="#FFFFFF",
    fg="#2C3E50",
).grid(row=1, column=0, sticky="w", pady=15, padx=(0, 30))

Spinbox(
    card_frame,
    from_=0,
    to=8,
    textvariable=nb_joueurs_ia,
    font=("Helvetica", 14),
    width=5,
    justify="center",
    state="readonly",
).grid(row=1, column=1, pady=15)


Button(
    menu_frame,
    text="LANCER LA PARTIE",
    font=("Helvetica", 15, "bold"),
    bg="#2788AE",
    fg="white",
    activebackground="#2ECCBF",
    activeforeground="white",
    cursor="hand2",
    bd=0,
    padx=30,
    pady=12,
    command=lancer_partie,
).pack(pady=(25, 0))

UiFlip7.mainloop()