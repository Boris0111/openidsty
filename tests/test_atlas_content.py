"""The authored supply-chain overview: every current application is a layer and every product belongs to exactly one."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import validate_map as legacy

MAP = ROOT / 'industry-map'
LAYERS = [
    ('算力需求', 'application-ai-capacity'), ('整櫃與組裝', 'application-server-assembly'),
    ('運算晶片', 'application-ai-acceleration'), ('記憶體', 'application-ai-memory'),
    ('封裝與載板', 'application-chip-integration'), ('網路互連', 'application-ai-networking'),
    ('供電', 'application-ai-rack-power'), ('液冷', 'application-ai-rack-cooling'),
    ('氣冷', 'application-server-air-cooling'), ('晶片設計', 'application-chip-design'),
    ('晶圓製造', 'application-chip-manufacturing'), ('晶片測試', 'application-chip-test')]
# Products without a free public source for any company: {'product-id': 'reason'}. Agree each one with the maintainer.
EXCEPTIONS = {}


def frontmatter(folder):
    errors = legacy.Errors()
    documents = [legacy.parse_doc(path, errors)[0] for path in sorted((MAP / folder).glob('*.md'))]
    return {item['entity-id']: item for item in documents}


class AtlasContentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.applications, cls.products = frontmatter('applications'), frontmatter('products')
        cls.children, cls.parents = {}, {}
        relations = legacy.load_yaml((MAP / 'research-relations.yaml').read_text(encoding='utf-8'))
        cls.offered = {offering['product'] for offering in relations['offerings']}
        for edge in relations['taxonomy']:
            cls.children.setdefault(edge['parent'], set()).add(edge['child'])
            cls.parents.setdefault(edge['child'], set()).add(edge['parent'])

    def below(self, root):
        found, waiting = set(), [root]
        while waiting:
            for child in self.children.get(waiting.pop(), ()):
                if child not in found:
                    found.add(child)
                    waiting.append(child)
        return found

    def test_twelve_layers_in_reading_order(self):
        ordered = sorted(self.applications.values(), key=lambda item: item['atlas-order'])
        self.assertEqual([(item['atlas-name'], item['entity-id']) for item in ordered], LAYERS)
        self.assertEqual([item['atlas-order'] for item in ordered], list(range(1, 13)))

    def test_every_product_belongs_to_exactly_one_layer(self):
        owned = [product for key in self.applications for product in self.below(key) & set(self.products)]
        self.assertEqual(len(owned), 71)
        self.assertEqual(sorted(owned), sorted(self.products))

    def test_every_product_has_an_entry_and_a_representative_company(self):
        incomplete = {key for key, item in self.products.items()
                      if not item.get('atlas') or not (item.get('listed-companies') or key in self.offered)}
        self.assertEqual(sorted(incomplete - set(EXCEPTIONS)), [], 'products without atlas text or a representative company')
        self.assertEqual(sorted(set(EXCEPTIONS) - incomplete), [], 'exceptions that are no longer needed')
        self.assertTrue(all(reason.strip() for reason in EXCEPTIONS.values()), 'every exception needs a reason')

    def test_layers_one_to_nine_are_ai_server_and_the_rest_semiconductor(self):
        ai_server = {'segment-' + path.stem for path in (MAP / 'ai-server').glob('*.md')}
        grouped = [bool(self.parents[key] & ai_server) for _, key in LAYERS]
        self.assertEqual(grouped, [True] * 9 + [False] * 3)


if __name__ == '__main__':
    unittest.main()
