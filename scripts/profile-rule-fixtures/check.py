"""Materialize each mutant from the same invented passing module, then run the CLI."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
PASSING = (HERE / 'passing.ttl').read_text(encoding='utf-8')
ROOT = '''@prefix owl: <http://www.w3.org/2002/07/owl#> .
<https://w3id.org/smn/profile/integration-harness> a owl:Ontology ;
  owl:imports <https://w3id.org/smn>, <https://w3id.org/smn/modules/10-integration-harness> .
'''
CATALOG = '''<catalog xmlns="urn:oasis:names:tc:entity:xmlns:xml:catalog">
  <uri name="https://w3id.org/smn/profile/integration-harness" uri="salmon-domain-ontology-integration-harness.ttl"/>
  <uri name="https://w3id.org/smn/modules/10-integration-harness" uri="modules/10-integration-harness.ttl"/>
</catalog>'''
GRANT = '''[[profile_reasoning]]
subject = "https://w3id.org/smn/profile/integration-harness/Sample"
predicate = "http://www.w3.org/2000/01/rdf-schema#subClassOf"
object = "https://w3id.org/smn/profile/integration-harness/Parent"
why = "The invented question needs subclass closure."
'''
AXIOM = 'h:Sample rdfs:subClassOf h:Parent .\n'


def check(name, rule=None, module=PASSING, root=ROOT, catalog=CATALOG, grant='', pin=None, second=None):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)
        (base / 'modules').mkdir()
        (base / 'questions').mkdir()
        if second is not None:
            root = root.replace('10-integration-harness> .', '10-integration-harness>, <https://w3id.org/smn/modules/11-demo> .')
            catalog = catalog.replace('</catalog>', '<uri name="https://w3id.org/smn/modules/11-demo" uri="modules/11-demo.ttl"/></catalog>')
            (base / 'modules/11-demo.ttl').write_text(second)
        (base / 'catalog-v001.xml').write_text(catalog)
        (base / 'salmon-domain-ontology-integration-harness.ttl').write_text(root)
        (base / 'modules/10-integration-harness.ttl').write_text(module)
        (base / 'questions/fixture.toml').write_text(f'''id = "fixture"
status = "active"
terms = ["https://w3id.org/smn/profile/integration-harness/Sample"]
[profile]
file = "ontology/modules/10-integration-harness.ttl"
sha256 = "{sha256((pin or module).encode()).hexdigest()}"
{grant}''')
        result = subprocess.run([sys.executable, '-I', str(HERE.parent / 'verify_profile_rules.py'),
                                 '--ontology', tmp, '--questions', str(base / 'questions')],
                                capture_output=True, text=True)
    if rule is None and result.returncode == 0:
        print(f'PASS {name}')
    elif rule is not None and result.returncode == 1 and result.stderr.startswith(rule + ':'):
        print(f'REJECT {name}: {result.stderr.splitlines()[0].strip()}')
    else:
        raise SystemExit(f'{name}: expected {rule or "success"}, got {result.returncode}: {result.stderr}')


if __name__ == '__main__':
    check('passing copy')
    check('foreign subject', 'namespace', module=PASSING + 'ex:Other a skos:ConceptScheme .')
    check('root labels core term', 'namespace', root=ROOT +
          '<https://w3id.org/smn/YearBasis> <http://www.w3.org/2000/01/rdf-schema#label> "Fixture label" .')
    check('undeclared axiom', 'reasoning', module=PASSING + AXIOM)
    check('declared axiom', module=PASSING + AXIOM, grant=GRANT)
    check('stale declaration', 'reasoning', module=PASSING + AXIOM, grant=GRANT, pin=PASSING)
    check('strong external link', 'mapping', module=PASSING.replace('skos:relatedMatch', 'skos:exactMatch'))
    check('declared strong external link', 'mapping', module=PASSING + AXIOM.replace('h:Parent', 'ex:Parent'),
          grant=GRANT.replace('https://w3id.org/smn/profile/integration-harness/Parent', 'https://example.org/Parent'))
    check('missing source', 'metadata', module=PASSING.replace('dct:source ex:source ;', ''))
    check('missing question', 'metadata', module=PASSING.replace('dct:isReferencedBy', 'dct:relation'))
    check('missing active question concept', 'metadata', module=PASSING.split('h:Sample a skos:Concept')[0], pin=PASSING)
    check('missing definition', 'metadata', module=PASSING.replace('skos:definition', 'skos:note'))
    check('missing status', 'metadata', module=PASSING.replace('vs:term_status', 'skos:note'))
    check('malformed Turtle', 'parse', module=PASSING + 'h:Incomplete [')
    check('catalog disagrees', 'wiring', catalog=CATALOG.replace('10-integration-harness.ttl', 'other.ttl'))
    check('lost import', 'wiring', root=ROOT.replace(', <https://w3id.org/smn/modules/10-integration-harness>', ''))
    generated = '08-rda-case-study-profile-bridges'
    check('root imports case study', 'wiring',
          root=ROOT.replace('10-integration-harness> .', f'10-integration-harness>, <https://w3id.org/smn/modules/{generated}> .'),
          catalog=CATALOG.replace('</catalog>', f'<uri name="https://w3id.org/smn/modules/{generated}" uri="modules/{generated}.ttl"/></catalog>'))
    scheme = '''@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
<https://w3id.org/smn/modules/11-demo> a <http://www.w3.org/2002/07/owl#Ontology> .
<https://w3id.org/smn/profile/demo/Local> a skos:ConceptScheme .'''
    check('second wired module', second=scheme)
    check('second module crosses namespaces', 'namespace', second=scheme.replace('/demo/Local', '/integration-harness/Local'))