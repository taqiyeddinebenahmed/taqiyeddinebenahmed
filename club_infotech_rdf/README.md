# Club Info_Tech — Base de Connaissances RDF/SPARQL

**Université du 20 Août 1955 de Skikda | Département Informatique**
Module : Représentation de Connaissances — 1ère année ISI — 2025/2026

---

## 📋 Description

Application Python complète de gestion des concours du Club Info_Tech.  
Elle permet de :
- Modéliser les connaissances sous forme d'ontologie RDF/OWL (format Turtle)
- Charger et interroger un graphe RDF avec `rdflib`
- Exécuter des requêtes SPARQL 1.1 (SELECT, FILTER, ORDER BY, GROUP BY)
- Appliquer le **chaînage avant** (Forward Chaining) via OWL-RL + règles Python
- Appliquer le **chaînage arrière** (Backward Chaining) avec trace de raisonnement
- Visualiser les résultats dans une interface graphique Tkinter moderne

---

## 🏗️ Structure du projet

```
club_infotech_rdf/
├── main.py             # Interface Tkinter (point d'entrée)
├── rdf_manager.py      # Chargement + requêtes RDF/SPARQL
├── chaining.py         # Chaînage avant et arrière
├── sparql_queries.py   # 8 requêtes SPARQL prédéfinies
├── data/
│   └── club_infotech.ttl  # Graphe RDF (7 membres, 3 concours, 2 catégories)
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

### 1. Prérequis
- Python 3.11+
- pip

### 2. Créer un environnement virtuel (recommandé)

```bash
# Créer l'environnement
python -m venv env_rdf

# Activer (Windows)
env_rdf\Scripts\activate

# Activer (Linux / macOS)
source env_rdf/bin/activate
```

### 3. Installer les bibliothèques

```bash
pip install -r requirements.txt
```

> **Note** : `tkinter` est inclus avec Python — pas besoin de l'installer séparément.

---

## ▶️ Lancement

```bash
python main.py
```

---

## 🗂️ Données RDF (`club_infotech.ttl`)

### Ontologie
| Classe         | Description                          |
|----------------|--------------------------------------|
| `Membre`       | Participant au club                  |
| `Concours`     | Compétition de programmation         |
| `Catégorie`    | Domaine du concours (Algo, Web, IA)  |
| `Participation`| Lien membre ↔ concours               |
| `Résultat`     | Résultat d'un concours               |

### Propriétés
| Propriété       | Type     | Description                        |
|-----------------|----------|------------------------------------|
| `aSpécialité`   | Object   | Spécialité d'un membre             |
| `participeA`    | Object   | Participation à un concours        |
| `aScore`        | Datatype | Score brut                         |
| `aCoefficient`  | Datatype | Coefficient du concours            |
| `scoreCalculé`  | Datatype | Score × coefficient                |
| `estVainqueur`  | Object   | Vainqueur d'un concours            |
| `estQualifié`   | Object   | Membre qualifié (déduit)           |

### Données
- **7 membres** : Ali, Sara, Riad (Algorithmique), Mehdi, Amina (Web), Karim, Yasmine (IA)
- **3 concours** : Mars 2025 (coef=1.5), Juin 2025 (coef=1.2), IA Octobre 2025 (coef=2.0)
- **2 catégories principales** : Algorithmique, Développement Web  
  (+ IntelligenceArtificielle)

---

## 🔍 Requêtes SPARQL disponibles

| N° | Objectif |
|----|----------|
| Q1 | Membres et leurs spécialités |
| Q2 | Scores d'un concours, triés |
| Q3 | Membres par spécialité (FILTER) |
| Q4 | Vainqueurs des concours |
| Q5 | Scores finaux > 100 |
| Q6 | Tous les concours |
| Q7 | Statistiques par catégorie (AVG, COUNT, GROUP BY) |
| Q8 | Membres qualifiés (après chaînage avant) |

---

## ⚡ Chaînage Avant (Forward Chaining)

Règles implémentées :

| Règle | Condition | Conclusion |
|-------|-----------|------------|
| R1 | `membre.scoreCalculé > seuil` | `membre estQualifié Vrai` |
| R2 | `membre.aScore` et `concours.aCoefficient` | `membre.scoreCalculé = score × coef` |
| R3 | `MAX(scoreCalculé)` par concours | `membre estVainqueur concours` |

---

## 🔄 Chaînage Arrière (Backward Chaining)

Objectifs disponibles :

1. **Vainqueur d'un concours** : remonte depuis l'objectif vers les participants et les scores
2. **Qualification d'un membre** : vérifie si le scoreCalculé dépasse le seuil
3. **Participants d'un concours** : liste tous les participants avec leurs scores

Chaque résolution affiche une **trace complète du raisonnement**.

---

## 📐 Architecture technique

```
données RDF (.ttl)
       ↓
   rdflib Graph
       ↓
   OWL-RL Reasoner (owlrl)  ←── inférence automatique
       ↓
   ChaînageAvant / ChaînageArrière  ←── règles Python
       ↓
   requêtes SPARQL
       ↓
   Interface Tkinter (Treeview, ScrolledText)
```

---

## 📧 Remise

- **Email** : kasdata2609@gmail.com
- **Objet** : `[Mini-Projet RC] Nom1_Nom2 — Club InfoTech RDF`
- **Contenu** : Lien GitHub + Lien YouTube (démo vidéo)

---

## 📚 Ressources

- [rdflib docs](https://rdflib.readthedocs.io/)
- [SPARQL 1.1 (W3C)](https://www.w3.org/TR/sparql11-query/)
- [OWL-RL Reasoner](https://github.com/RDFLib/OWL-RL)
- [Tkinter docs](https://docs.python.org/3/library/tkinter.html)
- [Format Turtle (W3C)](https://www.w3.org/TR/turtle/)
- [Protégé (éditeur ontologies)](https://protege.stanford.edu/)
