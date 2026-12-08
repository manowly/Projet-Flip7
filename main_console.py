from Controller.controller import ControleurFlip
from Vue.vue_console import VueConsole

vue = VueConsole()
ControleurFlip(vue)
vue.run(nb_humains=2, nb_ia_random=1, nb_ia_strat=1)
