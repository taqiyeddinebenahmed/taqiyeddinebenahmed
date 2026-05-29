

from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal, URIRef
from rdflib.namespace import XSD
try:
    import owlrl
    OWLRL_AVAILABLE = True
except ImportError:
    OWLRL_AVAILABLE = False

CLUB = Namespace('http://club-infotech.org/ontologie#')


class RDFManager:
    def __init__(self):
        self.graph = Graph()
        self.graph.bind('club', CLUB)
        self.graph.bind('rdf', RDF)
        self.graph.bind('rdfs', RDFS)
        self.graph.bind('owl', OWL)
        self.graph.bind('xsd', XSD)
        self._fichier_charge = None

  
    def charger_rdf(self, fichier: str) -> int:
       
        self.graph = Graph()
        self.graph.bind('club', CLUB)
        self.graph.parse(fichier, format='turtle')
        self._fichier_charge = fichier
        print(f'[OK] {len(self.graph)} triplets chargés depuis {fichier}')
        return len(self.graph)

   
    def appliquer_inference(self) -> int:
       
        if not OWLRL_AVAILABLE:
            print('[WARN] owlrl non installé — inférence ignorée.')
            return len(self.graph)
        owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(self.graph)
        print(f'[OK] Inférence terminée : {len(self.graph)} triplets')
        return len(self.graph)

   
    def executer_sparql(self, requete: str):
        
        try:
            resultats = self.graph.query(requete)
            return list(resultats), None
        except Exception as e:
            return [], str(e)

   
    def tous_les_triplets(self) -> list:
       
        return list(self.graph)

    def triplets_formattes(self, limite: int = 200) -> list[str]:
      
        lignes = []
        ns_map = {str(CLUB): 'club:', str(RDF): 'rdf:', str(RDFS): 'rdfs:',
                  str(OWL): 'owl:', str(XSD): 'xsd:'}

        def raccourcir(uri):
            uri_str = str(uri)
            for long, court in ns_map.items():
                if uri_str.startswith(long):
                    return court + uri_str[len(long):]
            if len(uri_str) > 60:
                return '...' + uri_str[-50:]
            return uri_str

        for i, (s, p, o) in enumerate(self.graph):
            if i >= limite:
                lignes.append(f'... ({len(self.graph) - limite} triplets supplémentaires)')
                break
            lignes.append(f'{raccourcir(s)}  →  {raccourcir(p)}  →  {raccourcir(o)}')
        return lignes

   
    def ajouter_triplet(self, sujet: URIRef, predicat: URIRef, objet):
        """Ajoute un triplet au graphe."""
        self.graph.add((sujet, predicat, objet))

    def nb_triplets(self) -> int:
        return len(self.graph)
