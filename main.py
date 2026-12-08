import tkinter as tk

from Controller.controller import ControleurFlip
from Vue.vue_tk import VueTk

root = tk.Tk()
vue = VueTk(root)
ControleurFlip(vue)
root.mainloop()
