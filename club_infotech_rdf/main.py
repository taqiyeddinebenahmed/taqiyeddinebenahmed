"""
main.py — Interface graphique Tkinter
Club Info_Tech | Base de Connaissances RDF/SPARQL
Université du 20 Août 1955 de Skikda — Département Informatique
"""

import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox
import os
import sys

# Imports locaux
sys.path.insert(0, os.path.dirname(__file__))
from rdf_manager import RDFManager
from chaining import ChaînageAvant, ChaînageArrière
from sparql_queries import REQUETES, liste_noms, get_requete

# ──────────────────────────────────────────────────────────
# Palette de couleurs
# ──────────────────────────────────────────────────────────
BG_DARK      = '#0d0d1a'
BG_PANEL     = '#13131f'
BG_CARD      = '#1a1a2e'
BG_INPUT     = '#16213e'
ACCENT_MAIN  = '#7c3aed'   # violet
ACCENT_ALT   = '#0ea5e9'   # bleu ciel
ACCENT_GREEN = '#10b981'   # vert
ACCENT_WARN  = '#f59e0b'   # ambre
ACCENT_ERR   = '#ef4444'   # rouge
FG_PRIMARY   = '#e2e8f0'
FG_SECONDARY = '#94a3b8'
FG_CODE      = '#a5f3fc'
FG_HIGHLIGHT = '#c084fc'
BORDER       = '#2d2d4e'

FONT_TITLE  = ('Segoe UI', 14, 'bold')
FONT_LABEL  = ('Segoe UI', 10, 'bold')
FONT_BODY   = ('Segoe UI', 10)
FONT_CODE   = ('Cascadia Code', 11) if sys.platform == 'win32' else ('Courier New', 11)
FONT_SMALL  = ('Segoe UI', 9)

CLUB_NS = 'http://club-infotech.org/ontologie#'


# ──────────────────────────────────────────────────────────
# Styles ttk personnalisés
# ──────────────────────────────────────────────────────────
def appliquer_styles(root: tk.Tk):
    style = ttk.Style(root)
    style.theme_use('clam')

    style.configure('Treeview',
                    background=BG_CARD,
                    foreground=FG_PRIMARY,
                    rowheight=24,
                    fieldbackground=BG_CARD,
                    bordercolor=BORDER,
                    font=FONT_BODY)
    style.configure('Treeview.Heading',
                    background=ACCENT_MAIN,
                    foreground='white',
                    font=FONT_LABEL,
                    relief='flat')
    style.map('Treeview',
              background=[('selected', ACCENT_MAIN)],
              foreground=[('selected', 'white')])

    style.configure('TNotebook',
                    background=BG_PANEL,
                    bordercolor=BORDER,
                    tabmargins=[2, 4, 2, 0])
    style.configure('TNotebook.Tab',
                    background=BG_CARD,
                    foreground=FG_SECONDARY,
                    padding=[14, 6],
                    font=FONT_LABEL)
    style.map('TNotebook.Tab',
              background=[('selected', ACCENT_MAIN)],
              foreground=[('selected', 'white')])

    style.configure('TScrollbar',
                    background=BG_PANEL,
                    troughcolor=BG_DARK,
                    arrowcolor=FG_SECONDARY)

    style.configure('TCombobox',
                    background=BG_INPUT,
                    foreground=FG_PRIMARY,
                    fieldbackground=BG_INPUT,
                    arrowcolor=FG_SECONDARY,
                    selectbackground=ACCENT_MAIN)


# ──────────────────────────────────────────────────────────
# Widget : bouton stylisé
# ──────────────────────────────────────────────────────────
class BoutonStyle(tk.Button):
    def __init__(self, parent, text, command=None, couleur=ACCENT_MAIN, **kwargs):
        super().__init__(parent, text=text, command=command,
                         bg=couleur, fg='white', activebackground=couleur,
                         activeforeground='white', relief='flat', bd=0,
                         font=FONT_LABEL, cursor='hand2',
                         padx=12, pady=6, **kwargs)
        self.couleur = couleur
        self.bind('<Enter>', lambda e: self.config(bg=self._eclaircir(couleur)))
        self.bind('<Leave>', lambda e: self.config(bg=couleur))

    @staticmethod
    def _eclaircir(hex_color: str) -> str:
        """Éclaircit légèrement une couleur hex."""
        r, g, b = int(hex_color[1:3], 16), int(hex_color[3:5], 16), int(hex_color[5:7], 16)
        r, g, b = min(255, r + 30), min(255, g + 30), min(255, b + 30)
        return f'#{r:02x}{g:02x}{b:02x}'


# ──────────────────────────────────────────────────────────
# Widget : en-tête avec badge
# ──────────────────────────────────────────────────────────
class Entete(tk.Frame):
    def __init__(self, parent, titre: str, badge_var: tk.StringVar = None):
        super().__init__(parent, bg=ACCENT_MAIN, pady=4, padx=8)
        tk.Label(self, text=titre, bg=ACCENT_MAIN, fg='white',
                 font=FONT_LABEL).pack(side=tk.LEFT)
        if badge_var:
            tk.Label(self, textvariable=badge_var, bg=ACCENT_MAIN,
                     fg='#ddd6fe', font=FONT_SMALL).pack(side=tk.RIGHT)


# ══════════════════════════════════════════════════════════
# APPLICATION PRINCIPALE
# ══════════════════════════════════════════════════════════
class AppRDF(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Club Info_Tech — Base de Connaissances RDF/SPARQL')
        self.geometry('1350x820')
        self.minsize(1100, 650)
        self.configure(bg=BG_DARK)

        # Modèles
        self.rdf = RDFManager()
        self.chaining_avant: ChaînageAvant | None = None
        self.chaining_arriere: ChaînageArrière | None = None
        self._rdf_charge = False

        # Variables de statut
        self.var_statut    = tk.StringVar(value='⚪  Aucun fichier chargé')
        self.var_triplets  = tk.StringVar(value='0 triplets')
        self.var_resultats = tk.StringVar(value='—')

        appliquer_styles(self)
        self._construire_interface()
        self._centrer_fenetre()

    # ── Construction de l'interface ───────────────────────
    def _construire_interface(self):
        # Barre de titre
        self._barre_titre()

        # Corps principal : 3 colonnes
        corps = tk.Frame(self, bg=BG_DARK)
        corps.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

        self._colonne_gauche(corps)   # SPARQL + requêtes prédéfinies
        self._colonne_centre(corps)   # Onglets résultats
        self._colonne_droite(corps)   # Triplets RDF + chaînage

        # Barre de statut
        self._barre_statut()

    # ── Barre de titre ────────────────────────────────────
    def _barre_titre(self):
        barre = tk.Frame(self, bg=ACCENT_MAIN, height=50)
        barre.pack(fill=tk.X)
        barre.pack_propagate(False)

        tk.Label(barre,
                 text='🔷  Club Info_Tech — Base de Connaissances RDF/SPARQL',
                 bg=ACCENT_MAIN, fg='white',
                 font=('Segoe UI', 13, 'bold')).pack(side=tk.LEFT, padx=16)

        tk.Label(barre,
                 text='Université du 20 Août 1955 de Skikda | Dept. Informatique',
                 bg=ACCENT_MAIN, fg='#ddd6fe',
                 font=FONT_SMALL).pack(side=tk.RIGHT, padx=16)

    # ── Colonne gauche — SPARQL ───────────────────────────
    def _colonne_gauche(self, parent):
        cadre = tk.Frame(parent, bg=BG_PANEL, bd=1, relief='flat',
                         highlightbackground=BORDER, highlightthickness=1)
        cadre.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 4), pady=0)
        cadre.pack_propagate(False)
        cadre.config(width=360)

        # En-tête
        Entete(cadre, '📝  Requête SPARQL').pack(fill=tk.X)

        # Boutons chargement
        btn_frame = tk.Frame(cadre, bg=BG_PANEL, pady=6)
        btn_frame.pack(fill=tk.X, padx=6)
        BoutonStyle(btn_frame, '📂  Charger RDF', self.charger_rdf,
                    couleur='#1e3a5f').pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 3))
        BoutonStyle(btn_frame, '🔄  Recharger', self.recharger_rdf,
                    couleur='#1e3a5f').pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(3, 0))

        # Sélecteur de requêtes prédéfinies
        sep = tk.Frame(cadre, bg=BORDER, height=1)
        sep.pack(fill=tk.X, padx=6)

        tk.Label(cadre, text='Requêtes prédéfinies :',
                 bg=BG_PANEL, fg=FG_SECONDARY, font=FONT_SMALL).pack(anchor='w', padx=8, pady=(6, 2))

        self.var_requete_choisie = tk.StringVar(value=liste_noms()[0])
        combo = ttk.Combobox(cadre, textvariable=self.var_requete_choisie,
                             values=liste_noms(), state='readonly',
                             font=FONT_BODY)
        combo.pack(fill=tk.X, padx=6, pady=(0, 4))
        combo.bind('<<ComboboxSelected>>', self._charger_requete_predifinie)

        # Zone SPARQL
        sep2 = tk.Frame(cadre, bg=BORDER, height=1)
        sep2.pack(fill=tk.X, padx=6)
        tk.Label(cadre, text='Éditeur SPARQL :',
                 bg=BG_PANEL, fg=FG_SECONDARY, font=FONT_SMALL).pack(anchor='w', padx=8, pady=(6, 2))

        self.zone_sparql = scrolledtext.ScrolledText(
            cadre, width=42, height=16,
            bg=BG_INPUT, fg=FG_CODE,
            insertbackground='white',
            font=FONT_CODE,
            relief='flat', bd=0,
            wrap=tk.NONE)
        self.zone_sparql.pack(fill=tk.BOTH, expand=True, padx=6, pady=(0, 4))
        self.zone_sparql.insert(tk.END, get_requete(liste_noms()[0]))

        # Boutons d'exécution
        sep3 = tk.Frame(cadre, bg=BORDER, height=1)
        sep3.pack(fill=tk.X, padx=6)
        btn2 = tk.Frame(cadre, bg=BG_PANEL, pady=6)
        btn2.pack(fill=tk.X, padx=6)
        BoutonStyle(btn2, '▶  Exécuter', self.executer,
                    couleur=ACCENT_GREEN).pack(fill=tk.X, pady=(0, 3))
        BoutonStyle(btn2, '🧹  Effacer éditeur', self.effacer_sparql,
                    couleur='#374151').pack(fill=tk.X)

    # ── Colonne centre — Résultats ────────────────────────
    def _colonne_centre(self, parent):
        cadre = tk.Frame(parent, bg=BG_PANEL, bd=1, relief='flat',
                         highlightbackground=BORDER, highlightthickness=1)
        cadre.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=4, pady=0)

        # En-tête résultats
        hdr = tk.Frame(cadre, bg=ACCENT_GREEN, pady=4, padx=8)
        hdr.pack(fill=tk.X)
        tk.Label(hdr, text='📊  Résultats', bg=ACCENT_GREEN,
                 fg='white', font=FONT_LABEL).pack(side=tk.LEFT)
        tk.Label(hdr, textvariable=self.var_resultats, bg=ACCENT_GREEN,
                 fg='#d1fae5', font=FONT_SMALL).pack(side=tk.RIGHT)

        # Tableau résultats
        tableau_frame = tk.Frame(cadre, bg=BG_PANEL)
        tableau_frame.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

        vsb = ttk.Scrollbar(tableau_frame, orient='vertical')
        hsb = ttk.Scrollbar(tableau_frame, orient='horizontal')
        self.tableau = ttk.Treeview(tableau_frame,
                                    yscrollcommand=vsb.set,
                                    xscrollcommand=hsb.set,
                                    selectmode='browse')
        vsb.config(command=self.tableau.yview)
        hsb.config(command=self.tableau.xview)

        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
        self.tableau.pack(fill=tk.BOTH, expand=True)

        self.tableau.tag_configure('even', background='#1a1a2e')
        self.tableau.tag_configure('odd',  background='#16213e')

        # Zone erreur / info
        sep = tk.Frame(cadre, bg=BORDER, height=1)
        sep.pack(fill=tk.X, padx=6)
        self.zone_info = tk.Text(cadre, height=4, bg=BG_DARK, fg=FG_SECONDARY,
                                 font=FONT_SMALL, relief='flat', bd=0, state='disabled')
        self.zone_info.pack(fill=tk.X, padx=6, pady=4)

    # ── Colonne droite — Triplets + Chaînage ──────────────
    def _colonne_droite(self, parent):
        cadre = tk.Frame(parent, bg=BG_PANEL, bd=1, relief='flat',
                         highlightbackground=BORDER, highlightthickness=1)
        cadre.pack(side=tk.LEFT, fill=tk.Y, padx=(4, 0), pady=0)
        cadre.pack_propagate(False)
        cadre.config(width=380)

        notebook = ttk.Notebook(cadre)
        notebook.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        # Onglet 1 : Triplets RDF
        tab_triplets = tk.Frame(notebook, bg=BG_PANEL)
        notebook.add(tab_triplets, text='  🔗 Triplets RDF  ')
        self._onglet_triplets(tab_triplets)

        # Onglet 2 : Chaînage avant
        tab_avant = tk.Frame(notebook, bg=BG_PANEL)
        notebook.add(tab_avant, text='  ⚡ Chaînage Avant  ')
        self._onglet_chaining_avant(tab_avant)

        # Onglet 3 : Chaînage arrière
        tab_arriere = tk.Frame(notebook, bg=BG_PANEL)
        notebook.add(tab_arriere, text='  🔍 Chaînage Arrière  ')
        self._onglet_chaining_arriere(tab_arriere)

    # ── Onglet : Triplets RDF ─────────────────────────────
    def _onglet_triplets(self, parent):
        # Bouton rafraîchir
        btn_f = tk.Frame(parent, bg=BG_PANEL, pady=4)
        btn_f.pack(fill=tk.X, padx=6)
        BoutonStyle(btn_f, '🔄  Afficher les triplets', self.afficher_triplets,
                    couleur=ACCENT_ALT).pack(fill=tk.X)

        # Filtre
        flt = tk.Frame(parent, bg=BG_PANEL)
        flt.pack(fill=tk.X, padx=6, pady=2)
        tk.Label(flt, text='Filtrer :', bg=BG_PANEL, fg=FG_SECONDARY,
                 font=FONT_SMALL).pack(side=tk.LEFT)
        self.var_filtre = tk.StringVar()
        self.var_filtre.trace_add('write', lambda *a: self._filtrer_triplets())
        tk.Entry(flt, textvariable=self.var_filtre, bg=BG_INPUT, fg=FG_PRIMARY,
                 insertbackground='white', font=FONT_SMALL, relief='flat',
                 bd=4).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)

        # Liste triplets
        self.liste_triplets = tk.Listbox(parent,
                                         bg=BG_CARD, fg=FG_CODE,
                                         selectbackground=ACCENT_MAIN,
                                         font=('Courier New', 9),
                                         relief='flat', bd=0,
                                         activestyle='none')
        sb = ttk.Scrollbar(parent, command=self.liste_triplets.yview)
        sb_h = ttk.Scrollbar(parent, orient='horizontal',
                              command=self.liste_triplets.xview)
        self.liste_triplets.config(yscrollcommand=sb.set,
                                   xscrollcommand=sb_h.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        sb_h.pack(side=tk.BOTTOM, fill=tk.X)
        self.liste_triplets.pack(fill=tk.BOTH, expand=True, padx=(6, 0), pady=4)

        self._triplets_bruts: list[str] = []

    # ── Onglet : Chaînage Avant ───────────────────────────
    def _onglet_chaining_avant(self, parent):
        tk.Label(parent,
                 text='Dériver de nouveaux faits\nà partir des faits existants.',
                 bg=BG_PANEL, fg=FG_SECONDARY, font=FONT_SMALL,
                 justify='center').pack(pady=6)

        # Seuil qualification
        seuil_f = tk.Frame(parent, bg=BG_PANEL)
        seuil_f.pack(fill=tk.X, padx=8, pady=4)
        tk.Label(seuil_f, text='Seuil de qualification :',
                 bg=BG_PANEL, fg=FG_PRIMARY, font=FONT_BODY).pack(side=tk.LEFT)
        self.var_seuil = tk.DoubleVar(value=100.0)
        tk.Spinbox(seuil_f, from_=0, to=500, increment=10,
                   textvariable=self.var_seuil,
                   bg=BG_INPUT, fg=FG_PRIMARY, font=FONT_BODY,
                   buttonbackground=BG_INPUT, relief='flat', width=8
                   ).pack(side=tk.RIGHT)

        BoutonStyle(parent, '▶  Appliquer toutes les règles',
                    self.appliquer_chaining_avant,
                    couleur=ACCENT_WARN).pack(fill=tk.X, padx=8, pady=4)

        sep = tk.Frame(parent, bg=BORDER, height=1)
        sep.pack(fill=tk.X, padx=8)

        tk.Label(parent, text='Journal de dérivation :',
                 bg=BG_PANEL, fg=FG_SECONDARY, font=FONT_SMALL).pack(anchor='w', padx=8, pady=(4, 0))

        self.zone_chaining_avant = scrolledtext.ScrolledText(
            parent, bg=BG_DARK, fg='#86efac',
            font=('Courier New', 9), relief='flat', bd=0, state='disabled')
        self.zone_chaining_avant.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

    # ── Onglet : Chaînage Arrière ─────────────────────────
    def _onglet_chaining_arriere(self, parent):
        tk.Label(parent,
                 text='Remonter depuis un objectif\nvers les faits qui le prouvent.',
                 bg=BG_PANEL, fg=FG_SECONDARY, font=FONT_SMALL,
                 justify='center').pack(pady=6)

        # Sélection de l'objectif
        obj_f = tk.Frame(parent, bg=BG_PANEL)
        obj_f.pack(fill=tk.X, padx=8, pady=2)
        tk.Label(obj_f, text='Objectif :',
                 bg=BG_PANEL, fg=FG_PRIMARY, font=FONT_BODY).pack(anchor='w')

        self.var_objectif = tk.StringVar(value='Vainqueur d\'un concours')
        objectifs = ["Vainqueur d'un concours",
                     "Qualification d'un membre",
                     "Participants d'un concours"]
        combo_obj = ttk.Combobox(obj_f, textvariable=self.var_objectif,
                                 values=objectifs, state='readonly', font=FONT_BODY)
        combo_obj.pack(fill=tk.X, pady=4)

        # Paramètre URI
        tk.Label(parent, text='URI cible (concours ou membre) :',
                 bg=BG_PANEL, fg=FG_PRIMARY, font=FONT_BODY).pack(anchor='w', padx=8)

        uri_frame = tk.Frame(parent, bg=BG_PANEL)
        uri_frame.pack(fill=tk.X, padx=8, pady=2)

        self.var_uri_cible = tk.StringVar(value='http://club-infotech.org/ontologie#ConcoursMars2025')
        tk.Entry(uri_frame, textvariable=self.var_uri_cible,
                 bg=BG_INPUT, fg=FG_PRIMARY, insertbackground='white',
                 font=('Courier New', 9), relief='flat', bd=4
                 ).pack(fill=tk.X)

        # Raccourcis URI
        tk.Label(parent, text='Raccourcis :',
                 bg=BG_PANEL, fg=FG_SECONDARY, font=FONT_SMALL).pack(anchor='w', padx=8)

        shortcuts = [
            ('Mars2025', 'ConcoursMars2025'),
            ('Juin2025', 'ConcoursJuin2025'),
            ('IA2025',   'ConcoursIA2025'),
            ('Ali',      'Ali'),
            ('Sara',     'Sara'),
            ('Mehdi',    'Mehdi'),
            ('Karim',    'Karim'),
        ]
        sc_frame = tk.Frame(parent, bg=BG_PANEL)
        sc_frame.pack(fill=tk.X, padx=8, pady=2)
        for label, local in shortcuts:
            b = tk.Button(sc_frame, text=label,
                          bg=BG_CARD, fg=FG_SECONDARY,
                          font=FONT_SMALL, relief='flat', bd=0,
                          padx=4, pady=2, cursor='hand2',
                          command=lambda l=local: self.var_uri_cible.set(
                              f'http://club-infotech.org/ontologie#{l}'))
            b.pack(side=tk.LEFT, padx=2, pady=2)

        # Seuil qualification
        s_frame = tk.Frame(parent, bg=BG_PANEL)
        s_frame.pack(fill=tk.X, padx=8, pady=2)
        tk.Label(s_frame, text='Seuil (pour qualification) :',
                 bg=BG_PANEL, fg=FG_PRIMARY, font=FONT_BODY).pack(side=tk.LEFT)
        self.var_seuil_ar = tk.DoubleVar(value=100.0)
        tk.Spinbox(s_frame, from_=0, to=500, increment=10,
                   textvariable=self.var_seuil_ar,
                   bg=BG_INPUT, fg=FG_PRIMARY, font=FONT_BODY,
                   buttonbackground=BG_INPUT, relief='flat', width=8
                   ).pack(side=tk.RIGHT)

        BoutonStyle(parent, '🔍  Résoudre l\'objectif',
                    self.resoudre_objectif,
                    couleur=ACCENT_ALT).pack(fill=tk.X, padx=8, pady=8)

        sep = tk.Frame(parent, bg=BORDER, height=1)
        sep.pack(fill=tk.X, padx=8)

        tk.Label(parent, text='Trace de raisonnement :',
                 bg=BG_PANEL, fg=FG_SECONDARY, font=FONT_SMALL).pack(anchor='w', padx=8, pady=(4, 0))

        self.zone_chaining_arriere = scrolledtext.ScrolledText(
            parent, bg=BG_DARK, fg='#93c5fd',
            font=('Courier New', 9), relief='flat', bd=0, state='disabled')
        self.zone_chaining_arriere.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

    # ── Barre de statut ───────────────────────────────────
    def _barre_statut(self):
        barre = tk.Frame(self, bg='#1e293b', pady=4)
        barre.pack(fill=tk.X, side=tk.BOTTOM)

        tk.Label(barre, textvariable=self.var_statut,
                 bg='#1e293b', fg=FG_SECONDARY,
                 font=FONT_SMALL, anchor='w').pack(side=tk.LEFT, padx=12)

        tk.Label(barre, textvariable=self.var_triplets,
                 bg='#1e293b', fg=ACCENT_MAIN,
                 font=FONT_SMALL).pack(side=tk.RIGHT, padx=12)

        tk.Label(barre,
                 text='rdflib · SPARQL 1.1 · OWL-RL · Python 3',
                 bg='#1e293b', fg='#475569',
                 font=FONT_SMALL).pack(side=tk.RIGHT, padx=12)

    # ══════════════════════════════════════════════════════
    # Actions
    # ══════════════════════════════════════════════════════

    # ── Charger RDF ───────────────────────────────────────
    def charger_rdf(self):
        fichier = filedialog.askopenfilename(
            title='Charger un fichier RDF',
            filetypes=[('Turtle RDF', '*.ttl'), ('RDF/XML', '*.rdf'),
                       ('N-Triples', '*.nt'), ('Tous', '*.*')])
        if fichier:
            self._charger_fichier(fichier)

    def recharger_rdf(self):
        if self.rdf._fichier_charge:
            self._charger_fichier(self.rdf._fichier_charge)
        else:
            self._log_info('⚠  Aucun fichier chargé précédemment.')

    def _charger_fichier(self, fichier: str):
        try:
            n = self.rdf.charger_rdf(fichier)
            self.rdf.appliquer_inference()
            n_apres = self.rdf.nb_triplets()

            self.chaining_avant = ChaînageAvant(self.rdf)
            self.chaining_arriere = ChaînageArrière(self.rdf)
            self._rdf_charge = True

            nom = os.path.basename(fichier)
            self.var_statut.set(f'✅  Fichier chargé : {nom} | Inférence OWL-RL appliquée')
            self.var_triplets.set(f'{n_apres} triplets ({n} + {n_apres - n} inférés)')
            self._log_info(f'✅  Fichier chargé : {nom}\n'
                           f'   Triplets après parsing    : {n}\n'
                           f'   Triplets après inférence  : {n_apres}\n'
                           f'   Nouveaux triplets inférés  : {n_apres - n}')
            self.afficher_triplets()
        except Exception as e:
            messagebox.showerror('Erreur de chargement', str(e))
            self.var_statut.set(f'❌  Erreur : {e}')

    # ── Exécuter SPARQL ───────────────────────────────────
    def executer(self):
        if not self._rdf_charge:
            self._log_info('⚠  Veuillez d\'abord charger un fichier RDF.')
            return

        requete = self.zone_sparql.get('1.0', tk.END).strip()
        if not requete:
            self._log_info('⚠  La zone SPARQL est vide.')
            return

        resultats, erreur = self.rdf.executer_sparql(requete)

        if erreur:
            self._log_info(f'❌  Erreur SPARQL :\n{erreur}')
            self.var_resultats.set('Erreur')
            return

        self._afficher_resultats(resultats)
        self.var_statut.set(f'✅  Requête exécutée — {len(resultats)} résultat(s)')

    def _afficher_resultats(self, resultats):
        # Vider le tableau
        for item in self.tableau.get_children():
            self.tableau.delete(item)
        self.tableau.config(columns=())

        if not resultats:
            self.var_resultats.set('0 résultat')
            self._log_info('ℹ  La requête n\'a retourné aucun résultat.')
            return

        cols = list(resultats[0].asdict().keys())
        self.tableau['columns'] = cols
        self.tableau['show'] = 'headings'

        for col in cols:
            self.tableau.heading(col, text=str(col).upper())
            self.tableau.column(col, width=180, anchor='w')

        for i, row in enumerate(resultats):
            valeurs = []
            for v in row.asdict().values():
                s = str(v)
                if '#' in s:
                    s = s.split('#')[-1]
                valeurs.append(s)
            tag = 'even' if i % 2 == 0 else 'odd'
            self.tableau.insert('', 'end', values=valeurs, tags=(tag,))

        self.var_resultats.set(f'{len(resultats)} résultat(s)')
        self._log_info(f'✅  {len(resultats)} ligne(s) retournée(s).')

    # ── Afficher triplets ─────────────────────────────────
    def afficher_triplets(self):
        self._triplets_bruts = self.rdf.triplets_formattes(300)
        self._filtrer_triplets()

    def _filtrer_triplets(self):
        filtre = self.var_filtre.get().lower()
        self.liste_triplets.delete(0, tk.END)
        for ligne in self._triplets_bruts:
            if filtre in ligne.lower():
                self.liste_triplets.insert(tk.END, ligne)

    # ── Requêtes prédéfinies ──────────────────────────────
    def _charger_requete_predifinie(self, event=None):
        nom = self.var_requete_choisie.get()
        sparql = get_requete(nom)
        self.zone_sparql.delete('1.0', tk.END)
        self.zone_sparql.insert(tk.END, sparql)

    def effacer_sparql(self):
        self.zone_sparql.delete('1.0', tk.END)

    # ── Chaînage avant ────────────────────────────────────
    def appliquer_chaining_avant(self):
        if not self._rdf_charge:
            self._log_info('⚠  Chargez d\'abord un fichier RDF.')
            return

        seuil = self.var_seuil.get()
        log = self.chaining_avant.appliquer_toutes_regles(seuil)

        self.zone_chaining_avant.config(state='normal')
        self.zone_chaining_avant.delete('1.0', tk.END)
        self.zone_chaining_avant.insert(tk.END, '\n'.join(log))
        self.zone_chaining_avant.config(state='disabled')

        self.var_triplets.set(f'{self.rdf.nb_triplets()} triplets')
        self.var_statut.set(f'✅  Chaînage avant appliqué — {len(self.chaining_avant.nouveaux_faits)} nouveaux faits')
        self.afficher_triplets()

    # ── Chaînage arrière ──────────────────────────────────
    def resoudre_objectif(self):
        if not self._rdf_charge:
            self._log_info('⚠  Chargez d\'abord un fichier RDF.')
            return

        objectif = self.var_objectif.get()
        uri = self.var_uri_cible.get().strip()
        seuil = self.var_seuil_ar.get()

        trace = []
        if objectif == "Vainqueur d'un concours":
            resultat, trace = self.chaining_arriere.trouver_vainqueur(uri)
            trace.append(f'\n  RÉSULTAT : {resultat}')
        elif objectif == "Qualification d'un membre":
            qualifie, trace = self.chaining_arriere.est_qualifie(uri, seuil)
            trace.append(f'\n  RÉSULTAT : {"QUALIFIÉ ✔" if qualifie else "NON QUALIFIÉ ✘"}')
        elif objectif == "Participants d'un concours":
            participants, trace = self.chaining_arriere.lister_participants(uri)
            trace.append(f'\n  RÉSULTAT : {len(participants)} participant(s)')

        self.zone_chaining_arriere.config(state='normal')
        self.zone_chaining_arriere.delete('1.0', tk.END)
        self.zone_chaining_arriere.insert(tk.END, '\n'.join(trace))
        self.zone_chaining_arriere.config(state='disabled')
        self.var_statut.set(f'✅  Chaînage arrière — Objectif résolu : {objectif}')

    # ── Log info ──────────────────────────────────────────
    def _log_info(self, message: str):
        self.zone_info.config(state='normal')
        self.zone_info.delete('1.0', tk.END)
        self.zone_info.insert(tk.END, message)
        self.zone_info.config(state='disabled')

    # ── Centrer la fenêtre ────────────────────────────────
    def _centrer_fenetre(self):
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.geometry(f'{w}x{h}+{x}+{y}')


# ══════════════════════════════════════════════════════════
if __name__ == '__main__':
    app = AppRDF()
    app.mainloop()
