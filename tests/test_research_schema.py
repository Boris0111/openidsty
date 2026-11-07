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
            'source-identifiers': [], 'listings': [], 'roles': [], 'research-depth': 'basic',
        }
        self.write(self.company)

    def write(self, obj, body='\n## 供應角色\n\n測試\n\n## 研究界線\n\n未研究\n'):
        folders = {'company': 'companies', 'product': 'products', 'role': 'roles', 'concept': 'concepts',
                   'application': 'applications'}
        path = self.root / folders[obj['kind']] / (obj['entity-id'] + '.md')
        path.parent.mkdir(exist_ok=True)
        path.write_text('---\n' + yaml.safe_dump(obj, allow_unicode=True, sort_keys=False) + '---\n' + body, encoding='utf-8')

    def check(self, expected=None):
        errors = legacy.Errors()
        value = validate_research(self.root, self.segments, {}, errors, legacy.parse_doc, legacy.load_yaml)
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
        self.assertEqual(len({d['entity-id'] for d in docs}), 95)
        self.assertEqual(sum(len(d['roles']) for d in docs), 100)
        for key, expected in old.items():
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

    def financial_profile(self):
        (self.root/'sources.yaml').write_text(yaml.safe_dump({'tw':{'filings':[{'id':'test-financial-source'}]}}),encoding='utf-8')
        return {'primary-source-family':'tw-mops-summary','confidence':'well-supported','reviewed':'2026-10-17',
            'fiscal-year-end':'12-31','calendar-valid-from':'2024-01-01','calendar-valid-to':None,
            'evidence':[{'source-id':'test-financial-source','url':'https://official.example/annual',
                'locator':'年度報表實際期間','read-scope':'合成格式測試，非真實財年研究。','applicable-period':'測試期間','stance':'supporting'}]}

    def test_financial_calendar_is_optional_but_evidence_and_dates_are_required(self):
        self.company['financial-reporting']=self.financial_profile();self.write(self.company);self.check()
        self.company['financial-reporting']['evidence']=[];self.write(self.company);self.check('evidence needs at least')

    def test_financial_calendar_invalid_and_reversed_intervals_rejected(self):
        self.company['financial-reporting']=self.financial_profile()
        self.company['financial-reporting']['fiscal-year-end']='02-30';self.write(self.company);self.check('year-end invalid')
        self.company['financial-reporting']['fiscal-year-end']='12-31'
        self.company['financial-reporting']['calendar-valid-to']='2023-12-31';self.write(self.company);self.check('interval reversed')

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

    # --- product spec diagrams -------------------------------------------------

    PRODUCT_BODY = '\n## 定義與用途\n\n測試\n\n## 採用條件與限制\n\n測試\n\n## 供應角色與公司\n\n測試\n'

    def readme_spec(self):
        """The README example is the valid baseline, so the documented shape cannot drift from the validator."""
        import re
        text = (ROOT / 'industry-map/README.md').read_text(encoding='utf-8')
        block = re.search(r'<!-- spec-diagram-example -->\s*```yaml\n(.*?)```', text, re.S)
        self.assertIsNotNone(block, 'README must keep the spec-diagram example block')
        return yaml.safe_load(block.group(1))['spec-diagram']

    def spec_fixture(self):
        common = {'schema-version': 'research-v1', 'aliases': [], 'reviewed': '2026-10-25', 'gaps': [],
                  'definition': '測試', 'purpose': '測試', 'boundary': '測試', 'adoption-conditions': ['測試'],
                  'bottlenecks': ['測試'], 'substitution-limits': ['測試']}
        self.write({**self.company, 'entity-id': 'company-3037-tw', 'legacy-keys': ['3037.TW'], 'listings': [
            {'ticker': '3037.TW', 'market': 'TW', 'exchange': 'XTAI', 'share-class': '普通股', 'valid-from': None, 'valid-to': None}]})
        self.write({**common, 'entity-id': 'product-hbm-stack', 'kind': 'product', 'name-zh': 'HBM', 'summary': '測試',
                    'reviewed': None, 'claims': [], 'gaps': ['未研究']}, self.PRODUCT_BODY)
        svg = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><rect width="10" height="10"/></svg>'
        (self.root / 'assets').mkdir(exist_ok=True)
        assets = []
        for variant in ('desktop', 'mobile'):
            (self.root / 'assets' / ('structure-' + variant + '.svg')).write_bytes(svg)
            assets.append({'id': 'asset-example-structure-' + variant, 'path': 'assets/structure-' + variant + '.svg',
                           'sha256': hashlib.sha256(svg).hexdigest(), 'media-type': 'image/svg+xml',
                           'alt': '結構示意', 'license': '原創', 'attribution': '測試'})
        (self.root / 'research-assets.yaml').write_text(
            yaml.safe_dump({'schema-version': 'research-v1', 'assets': assets}, allow_unicode=True), encoding='utf-8')
        base = self.claim()
        claims = [{**copy.deepcopy(base), 'id': key, 'reviewed': reviewed} for key, reviewed in [
            ('official-flow', '2026-10-16'), ('cloth-suppliers', '2026-10-16'), ('cloth-lead-time', '2026-10-25'),
            ('laminator', '2026-10-20'), ('makers', '2026-10-16'), ('late', '2026-11-02')]]
        self.spec_product = {**common, 'entity-id': 'product-abf-substrate', 'kind': 'product', 'name-zh': 'ABF 載板',
                             'summary': '測試', 'claims': claims, 'spec-diagram': self.readme_spec()}
        self.write_spec()
        return self.spec_product['spec-diagram']

    def write_spec(self):
        self.write(self.spec_product, self.PRODUCT_BODY)

    def spec_case(self, mutate, expected):
        spec = self.spec_fixture()
        mutate(spec)
        self.write_spec()
        self.check(expected)

    def node(self, spec, key):
        return next(node for node in spec['nodes'] if node['id'] == key)

    def test_spec_diagram_readme_example_is_valid(self):
        self.spec_fixture()
        self.check()

    def test_process_guide_invalid_references_and_ids(self):
        def first(spec):
            return spec['process-guide']['phases'][0]
        cases = [
            (lambda s: s['process-guide']['phases'].append(first(s)), 'phase id invalid or duplicate'),
            (lambda s: first(s)['steps'].append(first(s)['steps'][0]), 'step id invalid or duplicate'),
            (lambda s: s['process-guide'].update(default='missing'), 'default must reference a step'),
            (lambda s: first(s)['steps'][0].update(parts=[{'node': 'unknown'}]), 'unresolved node unknown'),
            (lambda s: first(s)['steps'][0].update(parts=[{'node': 'glass-cloth', 'equipment': 'press'}]),
             'unresolved equipment press'),
            (lambda s: self.node(s, 'core-build')['equipment'][1].update(id='press'), 'equipment id invalid or duplicate'),
            (lambda s: first(s)['steps'][0].update({'claim-refs': ['unknown']}), 'claim-ref unknown unresolved'),
        ]
        for mutation, expected in cases:
            with self.subTest(expected=expected):
                self.spec_case(mutation, expected)
        self.spec_case(lambda s: s.pop('process-guide'), None)

    def test_spec_diagram_only_on_products(self):
        self.spec_fixture()
        self.write({**self.company, 'spec-diagram': self.readme_spec()})
        self.check('spec-diagram is only for products')

    def test_spec_diagram_tree_must_flow_forward_into_one_product(self):
        def earlier(spec):
            self.node(spec, 'core-build')['feeds'] = ['glass-cloth', 'substrate']
        def cycle(spec):
            spec['nodes'].append({'id': 'resin', 'stage': 'material', 'kind': 'material', 'label': '樹脂', 'feeds': ['glass-cloth']})
            self.node(spec, 'glass-cloth')['feeds'] = ['core-build', 'resin']
        def two_products(spec):
            spec['nodes'].append({'id': 'other', 'stage': 'product', 'kind': 'product', 'label': '另一個成品'})
        def orphan(spec):
            spec['nodes'].append({'id': 'resin', 'stage': 'material', 'kind': 'material', 'label': '樹脂'})
        def product_not_last(spec):
            spec['stages'].append({'id': 'after', 'label': '之後'})
            spec['nodes'].append({'id': 'pack', 'stage': 'after', 'kind': 'process', 'label': '包裝'})
        def empty_stage(spec):
            spec['stages'].insert(0, {'id': 'raw', 'label': '上游原料'})
        def unknown_target(spec):
            self.node(spec, 'glass-cloth')['feeds'] = ['core-build', 'missing']
        for mutate, expected in [(earlier, 'feeds glass-cloth in an earlier stage'), (cycle, 'process tree has a cycle'),
                                 (two_products, 'needs exactly one product node'), (orphan, 'node resin cannot reach the product'),
                                 (product_not_last, 'must sit in the last stage'), (empty_stage, 'stage raw has no nodes'),
                                 (unknown_target, 'feeds unresolved node missing')]:
            with self.subTest(expected=expected):
                self.spec_case(mutate, expected)

    def test_spec_diagram_position_and_structure_need_grounding_and_paired_assets(self):
        def position_bare(spec):
            del spec['position']['claim-refs']
        def structure_bare(spec):
            del spec['structure']['gaps']
        def missing_asset(spec):
            spec['structure']['assets'][1] = 'asset-missing-mobile'
        def unpaired(spec):
            spec['structure']['assets'] = ['asset-example-structure-desktop', 'asset-example-structure-desktop']
        def depicts(spec):
            spec['structure']['depicts'] = ' '
        def enters(spec):
            spec['position']['enters-at'] = 9
        def position_ref(spec):
            spec['position']['chain'][0]['items'][1]['ref'] = 'product-missing'
        for mutate, expected in [(position_bare, 'position needs claim-refs or gaps'),
                                 (structure_bare, 'structure needs claim-refs or gaps'),
                                 (missing_asset, 'structure asset asset-missing-mobile unresolved'),
                                 (unpaired, 'needs both -desktop and -mobile'), (depicts, 'structure depicts must be nonempty'),
                                 (enters, 'enters-at must be a step number'), (position_ref, 'position ref unresolved')]:
            with self.subTest(expected=expected):
                self.spec_case(mutate, expected)

    def test_spec_diagram_suppliers_are_company_or_display_text(self):
        def both(spec):
            self.node(spec, 'substrate')['suppliers'] = [{'company': 'company-3037-tw', 'name': '欣興'}]
        def listed_company(spec):
            self.node(spec, 'glass-cloth')['suppliers'][0] = {'name': '欣興', 'listing': '3037.TW', 'home': 'TW'}
        def legacy_key(spec):
            self.node(spec, 'glass-cloth')['suppliers'][0] = {'name': '範例', 'listing': '1234.TW', 'home': 'TW'}
        def bad_listing(spec):
            self.node(spec, 'glass-cloth')['suppliers'][0]['listing'] = '3110.TOKYO'
        def home(spec):
            self.node(spec, 'glass-cloth')['suppliers'][0]['home'] = 'XX'
        def no_listing_key(spec):
            del self.node(spec, 'glass-cloth')['suppliers'][0]['listing']
        def unknown_company(spec):
            self.node(spec, 'substrate')['suppliers'] = [{'company': 'company-missing'}]
        for mutate, expected in [(both, 'either a company reference or name text'),
                                 (listed_company, 'listing 3037.TW belongs to map company company-3037-tw'),
                                 (legacy_key, 'listing 1234.TW belongs to map company company-example'),
                                 (bad_listing, 'listing 3110.TOKYO invalid'), (home, 'supplier home must be one of'),
                                 (no_listing_key, 'needs name, listing (or null) and home'),
                                 (unknown_company, 'supplier company unresolved')]:
            with self.subTest(expected=expected):
                self.spec_case(mutate, expected)

    def test_spec_diagram_accepts_display_only_markets_and_parent_listing(self):
        spec = self.spec_fixture()
        self.node(spec, 'glass-cloth')['suppliers'] += [
            {'name': '大族數控', 'listing': '301200.SZ', 'home': 'CN'}, {'name': 'AT&S', 'listing': 'ATS.VI', 'home': 'AT'},
            {'name': 'MacDermid Alpha', 'listing': 'ESI', 'home': 'US', 'listed-as': 'Element Solutions'}]
        self.write_spec()
        self.check()

    def test_spec_diagram_suppliers_need_sources_or_gaps(self):
        def bare(spec):
            del self.node(spec, 'glass-cloth')['claim-refs']
        def unknown_claim(spec):
            self.node(spec, 'glass-cloth')['claim-refs'] = ['missing']
        def bare_equipment(spec):
            del self.node(spec, 'core-build')['equipment'][1]['gaps']
            self.node(spec, 'core-build')['equipment'][1]['suppliers'] = [{'name': '範例', 'listing': None, 'home': 'JP'}]
        for mutate, expected in [(bare, 'node glass-cloth lists suppliers without claim-refs or gaps'),
                                 (unknown_claim, 'claim-ref missing unresolved'),
                                 (bare_equipment, 'equipment 雷射鑽孔機 lists suppliers without claim-refs or gaps')]:
            with self.subTest(expected=expected):
                self.spec_case(mutate, expected)

    def test_spec_diagram_status_is_a_dated_sourced_claim(self):
        status = lambda spec: self.node(spec, 'glass-cloth')['status']
        def late(spec):
            status(spec)['claim-refs'] = ['late']
        def units(spec):
            status(spec)['current']['unit'] = 'month'
        def allocation(spec):
            status(spec)['basis'] = 'allocation'
        def booked(spec):
            equipment = self.node(spec, 'core-build')['equipment'][0]['status']
            equipment['booked-until'] = '2031-13'
        def level(spec):
            status(spec)['level'] = 'red'
        def no_claims(spec):
            status(spec)['claim-refs'] = []
        def high_and_more(spec):
            status(spec)['current']['high'] = 40
        def reversed_span(spec):
            status(spec)['normal'].update({'low': 10, 'high': 8})
        def missing_current(spec):
            del status(spec)['current']
        for mutate, expected in [(late, 'status claim late reviewed after as-of 2026-10-25'),
                                 (units, 'must use the same unit'),
                                 (allocation, 'allocation status must not carry lead times'),
                                 (booked, 'booked-until must be YYYY or YYYY-MM'),
                                 (level, 'status level must be'), (no_claims, 'status claim-refs needs at least 1'),
                                 (high_and_more, 'or-more must be true and cannot carry high'),
                                 (reversed_span, 'high is below low'), (missing_current, 'needs normal and current')]:
            with self.subTest(expected=expected):
                self.spec_case(mutate, expected)

    def test_spec_diagram_equipment_only_on_process_and_product(self):
        def material_equipment(spec):
            self.node(spec, 'glass-cloth')['equipment'] = [{'label': '織布機', 'gaps': ['未研究']}]
        def product_ref(spec):
            self.node(spec, 'substrate')['ref'] = 'product-hbm-stack'
        def unknown_field(spec):
            self.node(spec, 'glass-cloth')['owner'] = 'x'
        for mutate, expected in [(material_equipment, 'equipment is only for process and product nodes'),
                                 (product_ref, 'is this product and takes no ref'),
                                 (unknown_field, 'node must be a mapping of known fields')]:
            with self.subTest(expected=expected):
                self.spec_case(mutate, expected)


if __name__ == '__main__':
    unittest.main()
