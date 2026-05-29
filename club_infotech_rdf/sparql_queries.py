"""
sparql_queries.py — Requêtes SPARQL prédéfinies
Club Info_Tech | Représentation de Connaissances
"""

CLUB_NS = 'http://club-infotech.org/ontologie#'
PREFIX = f'PREFIX club: <{CLUB_NS}>\nPREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>\nPREFIX xsd: <http://www.w3.org/2001/XMLSchema#>\n\n'


REQUETES = {
    'Q1 — Membres & Spécialités': {
        'description': 'Lister tous les membres et leur spécialité',
        'sparql': PREFIX + """SELECT ?membre ?nom ?spec WHERE {
    ?membre rdf:type club:Membre .
    ?membre club:nom ?nom .
    ?membre club:aSpécialité ?spec .
}
ORDER BY ?nom"""
    },

    'Q2 — Scores d\'un concours': {
        'description': 'Scores des participants, triés par ordre décroissant',
        'sparql': PREFIX + """SELECT ?nom ?score WHERE {
    ?membre club:participeA club:ConcoursMars2025 .
    ?membre club:nom ?nom .
    ?membre club:scoreCalculé ?score .
}
ORDER BY DESC(?score)"""
    },

    'Q3 — Membres par spécialité': {
        'description': 'Membres d\'une spécialité (modifiable)',
        'sparql': PREFIX + """SELECT ?membre ?nom WHERE {
    ?membre rdf:type club:Membre .
    ?membre club:nom ?nom .
    ?membre club:aSpécialité club:Algorithmique .
}
ORDER BY ?nom"""
    },

    'Q4 — Vainqueurs des concours': {
        'description': 'Vainqueurs de chaque concours',
        'sparql': PREFIX + """SELECT ?nom ?concours ?titre WHERE {
    ?membre club:estVainqueur ?concours .
    ?concours rdf:type club:Concours .
    ?concours club:titre ?titre .
    ?membre club:nom ?nom .
}"""
    },

    'Q5 — Scores finaux > seuil': {
        'description': 'Membres avec score calculé > 100',
        'sparql': PREFIX + """SELECT ?nom ?scoreCalculé WHERE {
    ?membre rdf:type club:Membre .
    ?membre club:nom ?nom .
    ?membre club:scoreCalculé ?scoreCalculé .
    FILTER(?scoreCalculé > 100)
}
ORDER BY DESC(?scoreCalculé)"""
    },

    'Q6 — Tous les concours': {
        'description': 'Liste de tous les concours et leur catégorie',
        'sparql': PREFIX + """SELECT ?titre ?catégorie ?coefficient WHERE {
    ?c rdf:type club:Concours .
    ?c club:titre ?titre .
    ?c club:catégorie ?catégorie .
    ?c club:aCoefficient ?coefficient .
}"""
    },

    'Q7 — Statistiques par catégorie': {
        'description': 'Score moyen par catégorie de concours',
        'sparql': PREFIX + """SELECT ?catégorie (AVG(?score) AS ?scoreMoyen) (COUNT(?m) AS ?nbParticipants) WHERE {
    ?m rdf:type club:Membre .
    ?m club:participeA ?c .
    ?c club:catégorie ?catégorie .
    ?m club:scoreCalculé ?score .
}
GROUP BY ?catégorie
ORDER BY DESC(?scoreMoyen)"""
    },

    'Q8 — Membres qualifiés': {
        'description': 'Membres ayant le statut estQualifié',
        'sparql': PREFIX + """SELECT ?nom ?score WHERE {
    ?m rdf:type club:Membre .
    ?m club:nom ?nom .
    ?m club:estQualifié club:Vrai .
    ?m club:scoreCalculé ?score .
}
ORDER BY DESC(?score)"""
    },
}


def get_requete(nom: str) -> str:
    """Retourne le SPARQL d'une requête par son nom."""
    return REQUETES.get(nom, {}).get('sparql', '')


def liste_noms() -> list[str]:
    """Retourne la liste des noms de requêtes."""
    return list(REQUETES.keys())
