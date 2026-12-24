"""Mutation tests for identity preservation, typed evidence and graph boundaries."""
import copy
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import validate_map as legacy
from research_schema import validate_research
from bootstrap_company_registry import build_registry


class ResearchSchemaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.segments = {'thermal': {'_path': self.root / 'ai-server/thermal.md', 'companies': []}}
        self.company = {
            'schema-version': 'research-v1', 'entity-id': 'company-example', 'kind': 'company',
            'name-zh': '範例公司', 'summary': '結構測試，非真實公司研究。', 'aliases': ['範例'],
            'reviewed': None, 'claims': [], 'gaps': ['未研究'], 'legacy-keys': ['1234.TW'],
            'source-identifiers': [], 'listings': [], 'roles': [],
        }
        self.write(self.company)

    def write(self, obj, body='\n## 供應角色\n\n測試\n'):
        folders = {'company': 'companies', 'product': 'products', 'role': 'roles', 'concept': 'concepts',
                   'application': 'applications'}
        path = self.root / folders[obj['kind']] / (obj['entity-id'] + '.md')
        path.parent.mkdir(exist_ok=True)
        path.write_text('---\n' + yaml.safe_dump(obj, allow_unicode=True, sort_keys=False) + '---\n' + body, encoding='utf-8')

    def check(self, expected=None, *, historical=False):
        errors = legacy.Errors()
        value = validate_research(self.root, self.segments, {}, errors, legacy.parse_doc, legacy.load_yaml, historical=historical)
        messages = '\n'.join(m for _, m in errors.items)
        if expected:
            self.assertIn(expected, messages)
        else:
            self.assertEqual(messages, '')
        return value

    def relations(self, **groups):
        obj = {'schema-version': 'research-v1', 'taxonomy': [], 'offerings': [], 'relations': [], **groups}
        (self.root / 'research-relations.yaml').write_text(yaml.safe_dump(obj), encoding='utf-8')

    def claim(self, confidence='well-supported'):
        (self.root / 'sources.yaml').write_text('tw:\n  filings:\n    - id: example-official\n', encoding='utf-8')
        return {'id': 'example', 'statement': '測試主張', 'confidence': confidence,
                'conditions': ['僅測試'], 'reviewed': '2026-10-16', 'evidence': [{
                    'source-id': 'example-official', 'url': 'https://example.org/product',
                    'locator': '產品', 'read-scope': '公開介紹', 'stance': 'supporting',
                    'applicable-period': '測試期間'}]}

    def test_gap_may_be_text_or_one_of_four_statuses(self):
        self.write({**self.company, 'gaps': ['未分類文字', *[{'status': status, 'reason': '測試理由'} for status in
                    ('not-researched', 'not-public', 'not-obtained', 'not-applicable')]]})
        self.check()

    def test_gap_status_and_reason_are_validated(self):
        for gap in ({'status': 'unknown', 'reason': '測試'}, {'status': 'not-public', 'reason': ' '},
                    {'status': 'not-public', 'reason': '測試', 'note': '多餘欄位'}):
            with self.subTest(gap=gap):
                self.write({**self.company, 'gaps': [gap]})
                self.check('gap')

    def test_all_95_identities_and_100_roles_preserved(self):
        map_dir = ROOT / 'industry-map'
        old = build_registry(map_dir, yaml.safe_load((ROOT / 'data/company-research.yaml').read_text(encoding='utf-8'))['companies'])
        docs = [legacy.parse_doc(p, legacy.Errors())[0] for p in (map_dir / 'companies').glob('*.md')]
        by_key = {key: obj for obj in docs for key in obj['legacy-keys']}
        self.assertEqual(set(by_key), set(old))
        # Check the migrated baseline independently of companies added to the research registry.
        self.assertEqual(len({company['entity-id'] for company in by_key.values()}), 95)
        self.assertEqual(sum(len(company['roles']) for company in by_key.values()), 100)
        for key, expected in old.items():
            self.assertEqual(by_key[key]['entity-id'], expected['entity-id'])
            self.assertEqual(by_key[key]['roles'], expected['roles'])
            self.assertLessEqual(set(expected['aliases']), set(by_key[key]['aliases']))
            self.assertEqual(by_key[key]['source-identifiers'], expected['source-identifiers'])
        self.assertEqual(by_key['PRIVATE:boyd']['listings'], [])

    def test_cross_market_listings_share_one_identity_after_rename(self):
        # Synthetic securities, not a claim about an actual company.
        self.company['listings'] = [
            {'ticker': '1234.TW', 'market': 'TW', 'exchange': 'XTAI', 'share-class': 'ordinary', 'valid-from': None, 'valid-to': None},
            {'ticker': 'EXMP', 'market': 'US', 'exchange': 'XNYS', 'share-class': 'adr', 'valid-from': None, 'valid-to': None}]
        self.company['name-zh'] = '新名稱'
        self.write(self.company)
        result = self.check()
        self.assertEqual(list(result['entities']), ['company-example'])
        self.assertEqual(len(result['entities']['company-example']['listings']), 2)

    def test_same_alias_does_not_merge_parent_and_subsidiary(self):
        child = copy.deepcopy(self.company)
        child['entity-id'], child['legacy-keys'] = 'company-subsidiary', []
        self.write(child)
        self.assertEqual(len(self.check()['entities']), 2)

    def test_duplicate_legacy_key_rejected(self):
        child = {**self.company, 'entity-id': 'company-second'}
        self.write(child)
        self.check('duplicate legacy-key')

    def test_missing_legacy_company_rejected(self):
        self.segments['thermal']['companies'] = [{'ticker': '5678.TW'}]
        self.check('legacy company lost')

    def test_overlapping_listing_rejected(self):
        listing = {'ticker': 'EXMP', 'market': 'US', 'exchange': 'XNYS', 'share-class': 'ordinary', 'valid-from': None, 'valid-to': None}
        self.company['listings'] = [listing, listing]
        self.write(self.company)
        self.check('overlapping listing')

    def test_official_identity_cannot_be_shared(self):
        self.company['source-identifiers'] = [{'provider': 'sec-cik', 'value': '001234'}]
        self.write(self.company)
        self.write({**self.company, 'entity-id': 'company-second', 'legacy-keys': [],
                    'source-identifiers': [{'provider': 'sec-cik', 'value': '1234'}]})
        self.check('duplicate source identity')

    def test_taxonomy_cycle_rejected(self):
        self.relations(taxonomy=[{'id': 'taxonomy-a', 'parent': 'segment-thermal', 'child': 'company-example'},
                                 {'id': 'taxonomy-b', 'parent': 'company-example', 'child': 'segment-thermal'}])
        self.check('taxonomy cycle')

    def test_supply_feedback_cycle_allowed(self):
        self.company['claims'] = [self.claim()]
        self.write(self.company)
        common = {'conditions': ['結構測試'], 'confidence': 'inference', 'reviewed': '2026-10-16',
                  'mechanism': '需求回饋測試', 'direction': 'directed', 'kind': 'demand-feedback',
                  'claim-refs': [{'entity-id': 'company-example', 'claim-id': 'example'}]}
        self.relations(relations=[{**common, 'id': 'relation-a', 'source': 'company-example', 'target': 'segment-thermal'},
                                  {**common, 'id': 'relation-b', 'source': 'segment-thermal', 'target': 'company-example'}])
        self.check()

    def test_named_supply_cannot_use_inference(self):
        self.company['claims'] = [self.claim('inference')]
        self.write(self.company)
        self.write({**self.company, 'entity-id': 'company-second', 'legacy-keys': []})
        self.relations(relations=[{'id': 'relation-customer', 'source': 'company-example', 'target': 'company-second',
            'kind': 'named-supply', 'direction': 'directed', 'mechanism': '結構測試', 'conditions': ['測試'],
            'confidence': 'inference', 'reviewed': '2026-10-16',
            'claim-refs': [{'entity-id': 'company-example', 'claim-id': 'example'}]}])
        self.check('named-supply needs well-supported claim')

    def test_unresolved_claim_rejected(self):
        self.relations(offerings=[{'id': 'offering-a', 'company': 'company-example', 'product': 'product-unknown',
            'role': 'role-unknown', 'conditions': ['測試'], 'claim-refs': [{'entity-id': 'company-example', 'claim-id': 'unknown'}]}])
        self.check('claim-ref unresolved')

    def test_fixed_document_cannot_resolve_latest(self):
        claim = self.claim()
        claim['evidence'] = [{'document-id': 'missing', 'version-id': 'latest', 'locator': 'one',
                              'stance': 'supporting', 'applicable-period': '未知'}]
        self.write({**self.company, 'claims': [claim]})
        self.check('fixed document/version/locator unresolved')

    def asset(self, content, path='assets/diagram.svg', digest=None):
        target = self.root / 'assets/diagram.svg'
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(content)
        manifest = {'schema-version': 'research-v1', 'assets': [{'id': 'asset-example', 'path': path,
            'sha256': digest or hashlib.sha256(content).hexdigest(), 'media-type': 'image/svg+xml',
            'alt': '測試示意', 'license': 'original', 'attribution': 'test'}]}
        (self.root / 'research-assets.yaml').write_text(yaml.safe_dump(manifest), encoding='utf-8')

    def test_original_svg_allowed(self):
        self.asset(b'<svg xmlns="http://www.w3.org/2000/svg"><rect width="10" height="10"/></svg>')
        self.check()

    def test_active_svg_rejected(self):
        for fragment in ('<script/>', '<foreignObject/>', '<image href="https://example.org/a"/>',
                         '<rect onclick="alert(1)"/>', '<style/>'):
            with self.subTest(fragment=fragment):
                self.asset(('<svg xmlns="http://www.w3.org/2000/svg">' + fragment + '</svg>').encode())
                self.check('unsafe SVG')

    def test_asset_escape_rejected(self):
        self.asset(b'<svg/>', '../secrets.svg')
        self.check('asset path escape')

    def test_asset_hash_rejected(self):
        self.asset(b'<svg xmlns="http://www.w3.org/2000/svg"/>', digest='0' * 64)
        self.check('asset hash mismatch')

    def test_malformed_references_report_errors(self):
        self.relations(taxonomy=[{'id': 'taxonomy-malformed', 'parent': {}, 'child': []}])
        self.check('unresolved entity')

    def test_duplicate_yaml_key_rejected(self):
        path = self.root / 'companies/company-example.md'
        path.write_text(path.read_text(encoding='utf-8').replace('kind: company', 'kind: company\nkind: product'), encoding='utf-8')
        self.check('重複 YAML 鍵')

    def write_historical_company(self):
        self.company['research-depth'] = 'basic'
        self.write(self.company, '## 供應角色\n角色\n## 研究界線\n原始範圍')

    def test_company_overview_and_history(self):
        self.check()
        self.write(self.company, '## 供應角色\n角色\n## 商業模式\n授權')
        self.check()
        self.write(self.company, '## 供應角色\n角色\n## 業務曝險\n舊正文')
        self.check('unsupported or empty section')
        self.write_historical_company()
        self.check('historical fields')
        self.check(historical=True)

    def financial_profile(self):
        (self.root/'sources.yaml').write_text(yaml.safe_dump({'tw':{'filings':[{'id':'test-financial-source'}]}}),encoding='utf-8')
        return {'primary-source-family':'tw-mops-summary','confidence':'well-supported','reviewed':'2026-10-17',
            'fiscal-year-end':'12-31','calendar-valid-from':'2024-01-01','calendar-valid-to':None,
            'evidence':[{'source-id':'test-financial-source','url':'https://official.example/annual',
                'locator':'年度報表實際期間','read-scope':'合成格式測試，非真實財年研究。','applicable-period':'測試期間','stance':'supporting'}]}

    def test_financial_calendar_is_optional_but_evidence_and_dates_are_required(self):
        self.company['financial-reporting']=self.financial_profile();self.write_historical_company();self.check(historical=True)
        self.company['financial-reporting']['evidence']=[];self.write_historical_company();self.check('evidence needs at least', historical=True)

    def test_financial_calendar_invalid_and_reversed_intervals_rejected(self):
        self.company['financial-reporting']=self.financial_profile()
        self.company['financial-reporting']['fiscal-year-end']='02-30';self.write_historical_company();self.check('year-end invalid', historical=True)
        self.company['financial-reporting']['fiscal-year-end']='12-31'
        self.company['financial-reporting']['calendar-valid-to']='2023-12-31';self.write_historical_company();self.check('interval reversed', historical=True)

    def flow_fixture(self, steps, **extra):
        """Application a → role → product-in; product-out sits under another application."""
        common = {'schema-version': 'research-v1', 'aliases': [], 'reviewed': None, 'claims': [],
                  'gaps': [{'status': 'not-researched', 'reason': '結構測試'}], 'definition': '測試', 'purpose': '測試',
                  'boundary': '測試', 'adoption-conditions': ['測試'], 'bottlenecks': ['測試'], 'substitution-limits': ['測試']}
        body = '\n## 定義與用途\n\n測試\n\n## 採用條件與限制\n\n測試\n'
        for key, kind in [('application-a', 'application'), ('application-b', 'application'), ('role-a', 'role'),
                          ('product-in', 'product'), ('product-out', 'product')]:
            obj = {**common, 'entity-id': key, 'kind': kind, 'name-zh': key, 'summary': '結構測試'}
            if key == 'application-a':
                obj.update({'question': '熱怎麼送出去？', 'flow-steps': steps, **extra})
            self.write(obj, body + ('\n## 供應角色與公司\n\n測試\n' if kind == 'product' else ''))
        self.relations(taxonomy=[{'id': 'taxonomy-a-role', 'parent': 'application-a', 'child': 'role-a'},
                                 {'id': 'taxonomy-role-in', 'parent': 'role-a', 'child': 'product-in'},
                                 {'id': 'taxonomy-b-out', 'parent': 'application-b', 'child': 'product-out'}])

    def test_flow_steps_name_only_products_under_the_application(self):
        self.flow_fixture([{'label': '取熱', 'note': '晶片端', 'products': ['product-in']}, {'label': '排熱'}])
        self.check()
        self.flow_fixture([{'label': '取熱', 'products': ['product-out']}, {'label': '排熱'}])
        self.check('product-out is not classified under application-a')
        self.flow_fixture([{'label': '取熱', 'products': ['product-in']}, {'label': '排熱', 'products': ['product-in']}])
        self.check('product-in repeated')

    def test_flow_steps_need_labels_and_known_fields(self):
        for steps, expected in [([{'label': '取熱'}], 'flow-steps needs at least 2'),
                                ([{'label': ' '}, {'label': '排熱'}], 'flow step label'),
                                ([{'label': '取熱', 'owner': 'x'}, {'label': '排熱'}], 'only label, note and products'),
                                ([{'label': '取熱', 'products': ['product-missing']}, {'label': '排熱'}], 'flow step product unresolved')]:
            with self.subTest(expected=expected):
                self.flow_fixture(steps)
                self.check(expected)
        self.flow_fixture([{'label': '取熱'}, {'label': '排熱'}], question=' ')
        self.check('question must be nonempty')

    def test_flow_fields_only_on_applications(self):
        self.write({**self.company, 'question': '這家公司做什麼？'})
        self.check('question is only for applications')

    ATLAS = {'name-en': 'Cold plate', 'level': 'core', 'plain': '測試白話。', 'why': '測試重要性。', 'watch': ['測試觀察一', '測試觀察二']}
    LAYER = {'atlas-order': 1, 'atlas-name': '液冷'}

    def atlas_fixture(self, application=None, product=None, second=None):
        """The flow fixture plus reading fields on application-a, application-b and product-in."""
        self.claim()  # registers the example source
        self.flow_fixture([{'label': '取熱', 'products': ['product-in']}, {'label': '排熱'}], **(application or {}))
        for key, folder, extra in [('application-b', 'applications', second), ('product-in', 'products', product)]:
            if extra:
                path = self.root / folder / (key + '.md')
                front, body = path.read_text(encoding='utf-8').split('---\n', 2)[1:]
                self.write({**yaml.safe_load(front), **extra}, body)

    def failures(self):
        errors = legacy.Errors()
        value = validate_research(self.root, self.segments, {}, errors, legacy.parse_doc, legacy.load_yaml)
        return value, [(Path(where).name, message) for where, message in errors.items]

    def test_atlas_layers_and_entries_are_accepted_and_optional(self):
        self.atlas_fixture()
        self.check()  # Published content without reading fields still validates.
        self.atlas_fixture(self.LAYER, {'atlas': self.ATLAS}, {'atlas-order': 2, 'atlas-name': '氣冷'})
        result = self.check()
        self.assertEqual(result['entities']['application-a']['atlas-order'], 1)
        self.assertEqual(result['entities']['product-in']['atlas'], self.ATLAS)

    def test_atlas_order_conflict_names_both_applications(self):
        self.atlas_fixture(self.LAYER, second={'atlas-order': 1, 'atlas-name': '氣冷'})
        _, failures = self.failures()
        self.assertEqual(failures, [('application-b.md', 'research-v1: atlas-order 1 is shared by application-a and application-b')])

    def test_atlas_layer_needs_a_positive_order_and_a_name(self):
        for layer, expected in [({'atlas-order': 1}, 'atlas-name must be nonempty'), ({'atlas-name': '液冷'}, 'atlas-order must be a positive integer'),
                                *[({**self.LAYER, 'atlas-order': value}, 'atlas-order must be a positive integer') for value in (0, -1, '1', 1.0, True)]]:
            with self.subTest(layer=layer):
                self.atlas_fixture(layer)
                self.check(expected)

    def test_atlas_fields_belong_to_one_kind(self):
        self.atlas_fixture(product=self.LAYER)
        self.check('atlas-order is only for applications')
        self.atlas_fixture({'atlas': self.ATLAS, 'listed-companies': []})
        self.check('atlas is only for products')
        self.check('listed-companies is only for products')
        self.atlas_fixture()
        self.segments['thermal'].update(self.LAYER)
        self.check('atlas-name is only for applications')

    def test_atlas_entry_requires_every_part(self):
        missing = [({key: value for key, value in self.ATLAS.items() if key != field}, 'atlas ' + field) for field in self.ATLAS]
        for entry, expected in [*missing, ({**self.ATLAS, 'level': 'expert'}, 'atlas level must be intro/core/advanced'),
                                ({**self.ATLAS, 'watch': ['只有一項']}, 'atlas watch needs at least 2'),
                                ({**self.ATLAS, 'watch': ['一', ' ']}, 'atlas watch must be nonempty'),
                                ({**self.ATLAS, 'share': '多餘欄位'}, 'atlas must map only'), ('文字', 'atlas must map only')]:
            with self.subTest(expected=expected):
                self.atlas_fixture(product={'atlas': entry})
                _, failures = self.failures()
                self.assertEqual({name for name, _ in failures}, {'product-in.md'})
                self.assertIn(expected, failures[0][1])

    LISTED = {'company': 'company-example', 'role': '測試角色',
              'source': {'source-id': 'example-official', 'url': 'https://example.org/list', 'checked': '2026-12-24'}}

    def test_listed_companies_stay_out_of_offerings_and_relations(self):
        self.atlas_fixture(product={'listed-companies': [self.LISTED]})
        result = self.check()
        self.assertEqual(result['entities']['product-in']['listed-companies'], [self.LISTED])
        self.assertEqual((result['offerings'], result['relations']), ([], []))

    def test_listed_company_errors_name_the_product_file(self):
        source = self.LISTED['source']
        cases = [([], 'listed-companies needs at least 1'),
                 ([self.LISTED, self.LISTED], 'listed company company-example repeated'),
                 ([{**self.LISTED, 'company': 'company-missing'}], 'listed company company-missing unresolved entity'),
                 ([{**self.LISTED, 'company': 'role-a'}], 'listed company role-a wrong entity kind'),
                 ([{**self.LISTED, 'role': ' '}], 'listed company company-example role must be nonempty'),
                 ([{key: self.LISTED[key] for key in ('company', 'role')}], 'must map only company, role and source'),
                 ([{**self.LISTED, 'share': '多餘'}], 'must map only company, role and source'),
                 ([{**self.LISTED, 'source': {**source, 'source-id': 'unregistered'}}], 'company-example source-id unresolved'),
                 ([{**self.LISTED, 'source': {'url': source['url'], 'checked': source['checked']}}], 'source must map only source-id, url and checked')]
        cases += [([{**self.LISTED, 'source': {**source, 'url': url}}], 'company-example url must be credential-free HTTPS')
                  for url in ('http://example.org/list', 'https://user:secret@example.org', '', None, 5)]
        cases += [([{**self.LISTED, 'source': {**source, 'checked': day}}], 'company-example checked must be a quoted YYYY-MM-DD')
                  for day in ('2026-12', '2026-02-30', None)]
        for listed, expected in cases:
            with self.subTest(expected=expected, listed=listed):
                self.atlas_fixture(product={'listed-companies': listed})
                _, failures = self.failures()
                self.assertEqual([name for name, _ in failures], ['product-in.md'])
                self.assertIn(expected, failures[0][1])


if __name__ == '__main__':
    unittest.main()
