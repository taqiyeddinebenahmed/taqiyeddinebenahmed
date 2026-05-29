"""
chaining.py — Chaînage avant et arrière
Club Info_Tech | Représentation de Connaissances
"""

from rdflib import URIRef, Literal
from rdflib.namespace import XSD

CLUB_NS = 'http://club-infotech.org/ontologie#'


def _uri(local: str) -> URIRef:
    return URIRef(CLUB_NS + local)


# ══════════════════════════════════════════════════════
#  CHAÎNAGE AVANT (Forward Chaining)
# ══════════════════════════════════════════════════════
class ChaînageAvant:
    """
    Dérive de nouveaux faits à partir de faits existants.

    Règles implémentées :
      R1 : si membre.scoreCalculé > seuil  →  membre estQualifié Vrai
      R2 : Calcule scoreCalculé = aScore × coefficient du concours
      R3 : Le membre avec le score max dans chaque concours → estVainqueur
    """

    def __init__(self, rdf_manager):
        self.rm = rdf_manager
        self.g = rdf_manager.graph
        self.nouveaux_faits: list[tuple] = []

    # ── R1 : qualification ─────────────────────────────
    def qualifier_membres(self, seuil: float = 100.0) -> list[str]:
        """Règle R1 : score > seuil → estQualifié."""
        req = f"""
        PREFIX club: <{CLUB_NS}>
        SELECT ?m ?s WHERE {{
            ?m club:scoreCalculé ?s .
            FILTER(?s > {seuil})
        }}"""
        derives = []
        for (m, s) in self.g.query(req):
            triplet = (m, _uri('estQualifié'), _uri('Vrai'))
            if triplet not in self.g:
                self.g.add(triplet)
                self.nouveaux_faits.append(triplet)
                derives.append(f'DÉRIVÉ  →  {m.split("#")[-1]} estQualifié Vrai  (score={float(s):.1f})')
        return derives

    # ── R2 : calculer scoreCalculé ─────────────────────
    def calculer_scores(self) -> list[str]:
        """Règle R2 : scoreCalculé = aScore × coefficient du concours."""
        req = f"""
        PREFIX club: <{CLUB_NS}>
        SELECT ?m ?score ?coef WHERE {{
            ?m club:aScore ?score .
            ?m club:participeA ?c .
            ?c club:aCoefficient ?coef .
        }}"""
        derives = []
        for (m, score, coef) in self.g.query(req):
            sc = float(score) * float(coef)
            triplet = (m, _uri('scoreCalculé'), Literal(round(sc, 2), datatype=XSD.decimal))
            # remplace si existant
            self.g.set(triplet)
            derives.append(f'CALCULÉ →  {m.split("#")[-1]}.scoreCalculé = {sc:.2f}  ({float(score)} × {float(coef)})')
        return derives

    # ── R3 : désigner les vainqueurs ───────────────────
    def designer_vainqueurs(self) -> list[str]:
        """Règle R3 : le membre avec le score max par concours → estVainqueur."""
        req = f"""
        PREFIX club: <{CLUB_NS}>
        SELECT DISTINCT ?c WHERE {{
            ?c rdf:type club:Concours .
        }}
        PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
        """
        # on récupère les concours directement
        from rdflib import RDF
        concours_list = list(self.g.subjects(
            RDF.type, _uri('Concours')))
        derives = []
        for concours in concours_list:
            req_max = f"""
            PREFIX club: <{CLUB_NS}>
            SELECT ?m ?s WHERE {{
                ?m club:participeA <{concours}> .
                ?m club:scoreCalculé ?s .
            }} ORDER BY DESC(?s) LIMIT 1"""
            res = list(self.g.query(req_max))
            if res:
                m, s = res[0]
                triplet = (m, _uri('estVainqueur'), concours)
                if triplet not in self.g:
                    self.g.add(triplet)
                    self.nouveaux_faits.append(triplet)
                nom_c = str(concours).split('#')[-1]
                derives.append(f'DÉRIVÉ  →  {m.split("#")[-1]} estVainqueur {nom_c}  (score={float(s):.1f})')
        return derives

    def appliquer_toutes_regles(self, seuil: float = 100.0) -> list[str]:
        """Applique toutes les règles de chaînage avant."""
        log = []
        log.append('═' * 55)
        log.append('  CHAÎNAGE AVANT — Application des règles')
        log.append('═' * 55)
        r2 = self.calculer_scores()
        if r2:
            log.append('\n[Règle R2] Calcul des scores finaux :')
            log.extend(r2)
        r1 = self.qualifier_membres(seuil)
        if r1:
            log.append(f'\n[Règle R1] Qualification (seuil={seuil}) :')
            log.extend(r1)
        else:
            log.append(f'\n[Règle R1] Aucun nouveau fait déduit (seuil={seuil})')
        r3 = self.designer_vainqueurs()
        if r3:
            log.append('\n[Règle R3] Désignation des vainqueurs :')
            log.extend(r3)
        log.append(f'\n  Total nouveaux triplets dérivés : {len(self.nouveaux_faits)}')
        log.append('═' * 55)
        return log


# ══════════════════════════════════════════════════════
#  CHAÎNAGE ARRIÈRE (Backward Chaining)
# ══════════════════════════════════════════════════════
class ChaînageArrière:
    """
    Remonte depuis un objectif vers les faits qui le prouvent.

    Objectifs disponibles :
      - Qui est le vainqueur d'un concours ?
      - Un membre est-il qualifié ?
      - Quels membres participent à un concours ?
    """

    def __init__(self, rdf_manager):
        self.rm = rdf_manager
        self.g = rdf_manager.graph

    # ── Objectif : vainqueur d'un concours ─────────────
    def trouver_vainqueur(self, uri_concours: str) -> tuple[str, list[str]]:
        """
        Chaînage arrière :
          Objectif : ?x estVainqueur <concours>
          ← ?x aScore MAX parmi les participants
          ← tous les participants de <concours>
        """
        trace = []
        nom_c = uri_concours.split('#')[-1]
        trace.append(f'OBJECTIF  : Qui est le vainqueur de {nom_c} ?')
        trace.append(f'  ← Chercher : ?x estVainqueur <{nom_c}>')

        # Étape 1 : vérifier lien direct
        req_direct = f"""
        PREFIX club: <{CLUB_NS}>
        SELECT ?m WHERE {{
            ?m club:estVainqueur <{uri_concours}> .
        }} LIMIT 1"""
        res = list(self.g.query(req_direct))
        if res:
            vainqueur = str(res[0][0]).split('#')[-1]
            trace.append(f'  ✔ Fait trouvé directement : {vainqueur} estVainqueur {nom_c}')
            return vainqueur, trace

        # Étape 2 : remonter depuis les participants
        trace.append(f'  ← Fait non trouvé — remonter vers les participants')
        trace.append(f'  ← Chercher : ?x participeA <{nom_c}>')
        req_part = f"""
        PREFIX club: <{CLUB_NS}>
        SELECT ?m WHERE {{
            ?m club:participeA <{uri_concours}> .
        }}"""
        participants = [str(r[0]).split('#')[-1] for r in self.g.query(req_part)]
        trace.append(f'  ← Participants trouvés : {participants}')

        # Étape 3 : trouver le score max
        trace.append(f'  ← Chercher : MAX(scoreCalculé) parmi les participants')
        req_max = f"""
        PREFIX club: <{CLUB_NS}>
        SELECT ?m ?s WHERE {{
            ?m club:participeA <{uri_concours}> .
            ?m club:scoreCalculé ?s .
        }} ORDER BY DESC(?s) LIMIT 1"""
        res2 = list(self.g.query(req_max))
        if res2:
            m, s = res2[0]
            vainqueur = str(m).split('#')[-1]
            trace.append(f'  ← Score MAX : {vainqueur} avec {float(s):.1f}')
            trace.append(f'  ✔ Conclusion : {vainqueur} est le vainqueur de {nom_c}')
            return vainqueur, trace

        trace.append('  ✘ Aucun résultat trouvé')
        return 'Inconnu', trace

    # ── Objectif : un membre est-il qualifié ? ──────────
    def est_qualifie(self, uri_membre: str, seuil: float = 100.0) -> tuple[bool, list[str]]:
        """
        Objectif : <membre> estQualifié Vrai
          ← <membre> scoreCalculé > seuil
          ← <membre> aScore et coefficient du concours
        """
        trace = []
        nom_m = uri_membre.split('#')[-1]
        trace.append(f'OBJECTIF  : {nom_m} est-il qualifié (seuil={seuil}) ?')
        trace.append(f'  ← Chercher : {nom_m} scoreCalculé > {seuil}')

        req = f"""
        PREFIX club: <{CLUB_NS}>
        SELECT ?s WHERE {{
            <{uri_membre}> club:scoreCalculé ?s .
        }}"""
        res = list(self.g.query(req))
        if not res:
            trace.append(f'  ← scoreCalculé non trouvé — remonter vers aScore et coefficient')
            req2 = f"""
            PREFIX club: <{CLUB_NS}>
            SELECT ?score ?coef WHERE {{
                <{uri_membre}> club:aScore ?score .
                <{uri_membre}> club:participeA ?c .
                ?c club:aCoefficient ?coef .
            }}"""
            res2 = list(self.g.query(req2))
            if res2:
                score, coef = float(res2[0][0]), float(res2[0][1])
                sc = score * coef
                trace.append(f'  ← aScore={score}, coefficient={coef}')
                trace.append(f'  ← scoreCalculé = {score} × {coef} = {sc:.2f}')
                qualifie = sc > seuil
                trace.append(f'  ✔ {nom_m} {"EST" if qualifie else "N\'EST PAS"} qualifié ({sc:.2f} {">" if qualifie else "<="} {seuil})')
                return qualifie, trace
            trace.append('  ✘ Données insuffisantes')
            return False, trace

        sc = float(res[0][0])
        trace.append(f'  ← scoreCalculé = {sc:.2f}')
        qualifie = sc > seuil
        trace.append(f'  ✔ {nom_m} {"EST" if qualifie else "N\'EST PAS"} qualifié ({sc:.2f} {">" if qualifie else "<="} {seuil})')
        return qualifie, trace

    # ── Objectif : participants d'un concours ───────────
    def lister_participants(self, uri_concours: str) -> tuple[list[str], list[str]]:
        """
        Objectif : Qui participe à <concours> ?
          ← ?x participeA <concours>
        """
        trace = []
        nom_c = uri_concours.split('#')[-1]
        trace.append(f'OBJECTIF  : Qui participe à {nom_c} ?')
        trace.append(f'  ← Chercher : ?x participeA <{nom_c}>')

        req = f"""
        PREFIX club: <{CLUB_NS}>
        SELECT ?m ?nom ?score WHERE {{
            ?m club:participeA <{uri_concours}> .
            OPTIONAL {{ ?m club:nom ?nom }}
            OPTIONAL {{ ?m club:scoreCalculé ?score }}
        }} ORDER BY DESC(?score)"""
        res = list(self.g.query(req))
        participants = []
        for r in res:
            m, nom, score = r
            label = str(nom) if nom else str(m).split('#')[-1]
            sc = f'{float(score):.1f}' if score else '?'
            participants.append(f'{label}  (score={sc})')
            trace.append(f'  ✔ Participant : {label}  score={sc}')
        if not participants:
            trace.append('  ✘ Aucun participant trouvé')
        return participants, trace
