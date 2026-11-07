"""Product spec diagrams: offline rules for codes and multipliers, then release-scoped payloads on isolated PostgreSQL."""
import hashlib
import os
import uuid
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session
from app.main import app
from app.db import get_session
from app.research_db import get_research_session
from app.research_compile import insert, document, normalize
from app.research_spec_diagrams import listing_code, multiplier, span_text


# --- offline: no database -----------------------------------------------------------------------------

def test_multiplier_matches_the_weekly_report_figures():
    """The three lead times on the 2026-10-25 ABF figure: ≈3.8, ≈1.2–1.5 and ≈3–4."""
    assert multiplier({'low': 8, 'unit': 'week'}, {'low': 30, 'unit': 'week', 'or-more': True})['display'] == '≈3.8 倍'
    assert multiplier({'low': 8, 'high': 10, 'unit': 'week'}, {'low': 12, 'unit': 'week', 'or-more': True})['display'] == '≈1.2–1.5 倍'
    result = multiplier({'low': 3, 'high': 4, 'unit': 'month'}, {'low': 12, 'unit': 'month'})
    assert result == {'low': 3.0, 'high': 4.0, 'display': '≈3–4 倍'}


def test_multiplier_rounds_half_up_and_uses_current_high():
    assert multiplier({'low': 4, 'unit': 'week'}, {'low': 5, 'unit': 'week'})['display'] == '≈1.3 倍'  # 1.25 -> 1.3
    assert multiplier({'low': 10, 'unit': 'week'}, {'low': 12, 'high': 16, 'unit': 'week'})['display'] == '≈1.2–1.6 倍'


def test_span_text_and_listing_codes():
    assert span_text({'low': 8, 'high': 10, 'unit': 'week'}) == '8–10 週'
    assert span_text({'low': 30, 'unit': 'week', 'or-more': True}) == '30 週以上'
    assert span_text({'low': 3, 'high': 4, 'unit': 'month'}) == '3–4 個月'
    assert span_text({'low': 2.5, 'unit': 'month'}) == '2.5 個月'
    assert [listing_code(code)[0] for code in ('1802.TW', '8299.TWO', '3110.T', 'MKSI', '301200.SZ', 'ATS.VI', '009150.KS', None)] == \
        ['1802', '8299', '3110 日', 'MKSI 美', '301200 中', 'ATS 奧', '009150 韓', '未上市']


def test_process_guide_fallback_and_authored_order():
    from app.research_spec_diagrams import process_guide, SourceNumbers
    tree = spec('test')
    numbers = SourceNumbers()
    legacy = process_guide(tree, numbers)
    assert legacy['node_list'] and legacy['default'] is None
    assert [step['id'] for phase in legacy['phases'] for step in phase['steps']] == [
        'yarn', 'prepreg', 'film', 'build', 'substrate']
    tree['process-guide'] = {'default': 'press', 'phases': [{'id': 'build', 'label': '增層', 'steps': [
        {'id': 'press', 'label': '壓膜', 'purpose': '形成絕緣層', 'parts': [{'node': 'film'}], 'claim-refs': ['z-structure']}]}]}
    guide = process_guide(tree, numbers)
    assert not guide['node_list'] and guide['default'] == 'press'
    step = guide['phases'][0]['steps'][0]
    assert step['parts'] == [{'node': 'film'}] and step['sources'] == ['S1']


# --- isolated PostgreSQL ------------------------------------------------------------------------------

SVG = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><rect width="10" height="10"/></svg>'


def spec(token):
    """Nodes are authored out of stage order on purpose: numbering must follow stages, not file order."""
    return {
        'as-of': '2026-10-25',
        'position': {'chain': [{'items': [{'label': 'GPU 晶片'}, {'label': '高速 CCL', 'ref': 'product-ccl-' + token}]},
                               {'items': [{'label': 'CoWoS 先進封裝', 'note': 'oS 接到載板'}]}],
                     'enters-at': 2, 'entry-note': '在 oS 這一步接入', 'claim-refs': ['z-official']},
        'structure': {'depicts': 'CoWoS 平台用載板示意', 'assets': ['asset-spec-' + token + '-desktop', 'asset-spec-' + token + '-mobile'],
                      'claim-refs': ['z-structure']},
        'stages': [{'id': 'raw', 'label': '上游原料'}, {'id': 'material', 'label': '材料'}, {'id': 'process', 'label': '製程'},
                   {'id': 'product', 'label': '成品'}],
        'nodes': [
            {'id': 'prepreg', 'stage': 'material', 'kind': 'material', 'label': '預浸材', 'feeds': ['build'],
             'ref': 'product-ccl-' + token, 'claim-refs': ['z-prepreg'],
             'suppliers': [{'name': '範例台灣未上市廠', 'listing': None, 'home': 'TW'},
                           {'name': '大族數控', 'listing': '301200.SZ', 'home': 'CN'},
                           {'name': 'MacDermid Alpha', 'listing': 'ESI', 'home': 'US', 'listed-as': 'Element Solutions'}],
             'status': {'level': 'strained', 'basis': 'lead-time', 'normal': {'low': 8, 'high': 10, 'unit': 'week'},
                        'current': {'low': 12, 'unit': 'week', 'or-more': True}, 'summary': '非長約', 'claim-refs': ['z-prepreg-lead']}},
            {'id': 'yarn', 'stage': 'raw', 'kind': 'material', 'label': '玻纖紗', 'feeds': ['prepreg'], 'claim-refs': ['z-yarn'],
             'suppliers': [{'name': '範例材料商', 'listing': '9999.T', 'home': 'JP'}],
             'status': {'level': 'tight', 'basis': 'lead-time', 'normal': {'low': 8, 'unit': 'week'},
                        'current': {'low': 30, 'unit': 'week', 'or-more': True}, 'summary': '新產能未開出', 'claim-refs': ['z-yarn-lead']}},
            {'id': 'film', 'stage': 'material', 'kind': 'material', 'label': '增層膜', 'feeds': ['build'],
             'gaps': [{'status': 'not-researched', 'reason': '尚未核對'}],
             'status': {'level': 'tight', 'basis': 'allocation', 'summary': '配額', 'claim-refs': ['z-yarn']}},
            {'id': 'build', 'stage': 'process', 'kind': 'process', 'label': '增層製程', 'feeds': ['substrate'],
             'equipment': [{'label': '真空壓膜機', 'claim-refs': ['z-press'],
                            'suppliers': [{'name': '範例設備商', 'listing': '9998.T', 'home': 'JP'}],
                            'status': {'level': 'tight', 'basis': 'booked-until', 'booked-until': '2031', 'summary': '排到 2031',
                                       'claim-refs': ['z-press']}},
                           {'label': '雷射鑽孔機', 'gaps': ['尚未核對設備供應商。']}]},
            {'id': 'substrate', 'stage': 'product', 'kind': 'product', 'label': 'ABF 載板', 'claim-refs': ['z-makers'],
             'suppliers': [{'company': 'company-spec-' + token + '-tw'}, {'company': 'company-spec-' + token + '-jp'}],
             'status': {'level': 'tight', 'basis': 'lead-time', 'normal': {'low': 3, 'high': 4, 'unit': 'month'},
                        'current': {'low': 12, 'unit': 'month'}, 'summary': '交期拉長', 'claim-refs': ['z-makers']}},
        ]}


@pytest.fixture
def spec_release(tmp_path, monkeypatch):
    url = os.environ.get('RESEARCH_PG_TEST_URL')
    if not url:
        pytest.skip('spec diagram payloads require isolated PostgreSQL')
    engine = create_engine(url, hide_parameters=True)
    if engine.url.database != 'industry_research_test':
        raise RuntimeError('Refusing spec diagram fixtures outside research test DB')
    connection = engine.connect()
    transaction = connection.begin()
    token = uuid.uuid4().hex[:12]
    published, other = uuid.uuid4(), uuid.uuid4()
    for release in (published, other):
        insert(connection, 'research_releases', {'release_id': release, 'git_commit': uuid.uuid4().hex + '00000000',
            'schema_version': 'research-v1', 'content_hash': uuid.uuid4().hex * 2, 'status': 'ready', 'reason': 'spec diagram test'})
    abf, ccl, plain = 'product-abf-' + token, 'product-ccl-' + token, 'product-plain-' + token
    tw, jp = 'company-spec-' + token + '-tw', 'company-spec-' + token + '-jp'
    authored = spec(token)
    authored['nodes'][3]['equipment'][0].update(id='press', suppliers=[{'company': tw, 'claim-refs': ['z-press']}])
    authored['process-guide'] = {'default': 'laminate', 'phases': [{'id': 'build', 'label': '增層', 'steps': [
        {'id': 'prepare', 'label': '備料', 'purpose': '備料', 'parts': [{'node': 'prepreg'}]},
        {'id': 'laminate', 'label': '壓膜', 'purpose': '形成絕緣層', 'parts': [{'node': 'build', 'equipment': 'press'}]},
        {'id': 'test', 'label': '檢驗', 'purpose': '檢查導通', 'parts': [{'node': 'substrate'}]}]}]}
    snapshots = [(abf, 'product', {'spec-diagram': authored}), (ccl, 'product', {}), (plain, 'product', {}),
                 (tw, 'company', {'gaps': ['未研究']}), (jp, 'company', {'gaps': ['未研究']})]
    for key, kind, data in snapshots:
        insert(connection, 'entities', {'entity_id': key, 'kind': kind})
        insert(connection, 'entity_snapshots', {'release_id': published, 'entity_id': key, 'kind': kind, 'name': key + ' 名稱',
            'summary': '合成測試', 'markdown': '測試', 'data': data, 'semantic_hash': 'e' * 64})
    # Another release mentions the same company; its diagram must never leak into this release's reverse links.
    insert(connection, 'entities', {'entity_id': 'product-elsewhere-' + token, 'kind': 'product'})
    insert(connection, 'entity_snapshots', {'release_id': other, 'entity_id': tw, 'kind': 'company', 'name': '別版', 'summary': '測試',
        'markdown': '測試', 'data': {}, 'semantic_hash': 'f' * 64})
    insert(connection, 'entity_snapshots', {'release_id': other, 'entity_id': 'product-elsewhere-' + token, 'kind': 'product',
        'name': '別版產品', 'summary': '測試', 'markdown': '測試', 'data': {'spec-diagram': spec(token)}, 'semantic_hash': 'f' * 64})
    for company, ticker, market, exchange in [(tw, '3037.TW', 'TW', 'XTAI'), (jp, '4062.T', 'JP', 'XTKS')]:
        insert(connection, 'listings', {'release_id': published, 'listing_id': company, 'company_id': company,
            'ticker': ticker, 'market': market, 'exchange': exchange, 'share_class': '普通股'})
    insert(connection, 'release_sources', {'release_id': published, 'source_id': 'spec-news-' + token, 'name': '範例產業媒體',
        'url': 'https://example.org/', 'data': {}})
    roadmap = document(connection, published, 'doc-roadmap-' + token, 'v1', '平台 roadmap', 'https://example.org/roadmap', 'roadmap',
                       {'document': {'title': '平台 roadmap', 'publisher': '範例原廠', 'doc-kind': 'roadmap'},
                        'version': {'id': 'v1', 'label': '2025 版', 'published': '2025-06'}})
    # Over a hundred unrelated claims push the referenced ones past claims_payload's cut; S numbering must not care.
    claim_ids = ['a-bulk-%03d' % index for index in range(105)] + [
        'z-official', 'z-structure', 'z-yarn', 'z-yarn-lead', 'z-prepreg', 'z-prepreg-lead', 'z-press', 'z-makers']
    for claim in claim_ids:
        insert(connection, 'research_claims', {'release_id': published, 'entity_id': abf, 'claim_id': claim,
            'statement': '合成主張 ' + claim, 'confidence': 'inference', 'conditions': ['測試'], 'reviewed': '2026-10-20'})
        if claim == 'z-official':
            revision, data = roadmap, {'document-id': 'doc-roadmap-' + token, 'version-id': 'v1', 'locator': 'overview'}
        else:
            data = {'source-id': 'spec-news-' + token, 'url': 'https://example.org/' + claim, 'locator': '第二段', 'read-scope': '全文'}
            revision = document(connection, published, 'page-' + token + claim, 'v', '第二段', data['url'], 'informative', data)
        insert(connection, 'claim_evidence', {'release_id': published, 'entity_id': abf, 'claim_id': claim, 'ordinal': 0,
            'revision_id': revision, 'locator': data['locator'], 'stance': 'supporting', 'applicable_period': '2026 年 10 月', 'data': data})
    sha = hashlib.sha256(SVG).hexdigest()
    monkeypatch.setenv('RESEARCH_ASSET_ROOT', str(tmp_path / 'assets'))
    (tmp_path / 'assets').mkdir()
    (tmp_path / 'assets' / sha).write_bytes(SVG)
    insert(connection, 'assets', {'sha256': sha, 'storage_key': sha, 'media_type': 'image/svg+xml', 'byte_size': len(SVG)}, True)
    for variant in ('desktop', 'mobile'):
        insert(connection, 'release_assets', {'release_id': published, 'asset_id': 'asset-spec-' + token + '-' + variant, 'sha256': sha,
            'metadata': {'alt': '載板結構示意', 'attribution': '原創', 'license': '原創'}})
    insert(connection, 'entity_aliases', {'release_id': published, 'entity_id': tw, 'alias': '範例台灣上市廠',
        'normalized': normalize('範例台灣上市廠'), 'alias_kind': 'alias'})
    connection.execute(text("UPDATE research.research_releases SET status='published',published_at=now() WHERE release_id=ANY(CAST(:ids AS uuid[]))"),
                       {'ids': [str(published), str(other)]})
    connection.execute(text('INSERT INTO research.release_head VALUES (true,:id,1,now()) ON CONFLICT(singleton) DO UPDATE SET release_id=excluded.release_id'),
                       {'id': published})
    connection.execute(text('SET CONSTRAINTS ALL IMMEDIATE'))
    connection.execute(text('SET LOCAL ROLE research_reader'))
    session = Session(bind=connection, expire_on_commit=False, join_transaction_mode='create_savepoint')
    app.dependency_overrides[get_research_session] = lambda: session
    app.dependency_overrides[get_session] = lambda: session
    try:
        with TestClient(app) as client:
            yield client, {'release': str(published), 'other': str(other), 'abf': abf, 'ccl': ccl, 'plain': plain,
                           'tw': tw, 'jp': jp, 'token': token, 'session': session}
    finally:
        app.dependency_overrides.clear()
        session.close()
        transaction.rollback()
        connection.close()
        engine.dispose()


def detail(client, data, collection, key):
    response = client.get(f'/api/v2/{collection}/{key}', params={'release_id': data['release']})
    assert response.status_code == 200
    return response.json()['data']


def test_spec_diagram_payload_numbers_sources_and_computes_multipliers(spec_release):
    client, data = spec_release
    item = detail(client, data, 'products', data['abf'])
    diagram = item['spec_diagram']
    assert diagram['as_of'] == '2026-10-25'
    assert diagram['process_guide']['default'] == 'laminate'
    assert diagram['process_guide']['phases'][0]['steps'][1]['parts'] == [{'node': 'build', 'equipment': 'press'}]
    assert [node['id'] for node in diagram['nodes']] == ['yarn', 'prepreg', 'film', 'build', 'substrate']
    nodes = {node['id']: node for node in diagram['nodes']}
    assert nodes['yarn']['status']['multiplier']['display'] == '≈3.8 倍'
    assert (nodes['prepreg']['status']['normal_text'], nodes['prepreg']['status']['current_text']) == ('8–10 週', '12 週以上')
    assert nodes['prepreg']['status']['multiplier']['display'] == '≈1.2–1.5 倍'
    assert nodes['substrate']['status']['multiplier']['display'] == '≈3–4 倍'
    assert 'multiplier' not in nodes['film']['status'] and nodes['film']['status']['basis'] == 'allocation'
    press = nodes['build']['equipment'][0]
    assert press['suppliers'][0]['sources'] == ['S7']
    assert press['status']['booked_until'] == '2031' and 'multiplier' not in press['status']
    assert nodes['build']['equipment'][1]['status'] is None and nodes['build']['equipment'][1]['gaps'] == ['尚未核對設備供應商。']
    # Position, structure, then the tree by stage: yarn (raw) before prepreg (material) despite file order.
    assert diagram['position']['sources'] == ['S1'] and diagram['structure']['sources'] == ['S2']
    assert (nodes['yarn']['sources'], nodes['yarn']['status']['sources']) == (['S3'], ['S4'])
    assert (nodes['prepreg']['sources'], nodes['prepreg']['status']['sources']) == (['S5'], ['S6'])
    assert nodes['film']['status']['sources'] == ['S3'] and press['sources'] == ['S7'] and nodes['substrate']['sources'] == ['S8']
    assert [source['label'] for source in diagram['sources']] == ['S' + str(n) for n in range(1, 9)]
    assert diagram['sources'][0]['claim_id'] == 'z-official'
    official = diagram['sources'][0]['evidence'][0]
    assert (official['document_kind'], official['publisher'], official['published'], official['version_label']) == \
        ('roadmap', '範例原廠', '2025-06', '2025 版')
    news = diagram['sources'][2]['evidence'][0]
    assert news['title'] == '範例產業媒體' and news['document_kind'] is None and news['applicable_period'] == '2026 年 10 月'
    # The page's own claim list is cut at 100; the referenced claims sort last and are still all numbered.
    assert item['truncated'] and 'z-makers' not in {claim['id'] for claim in item['claims']}
    assert nodes['yarn']['fed_by'] == [] and nodes['prepreg']['fed_by'] == ['yarn'] and set(nodes['build']['fed_by']) == {'prepreg', 'film'}
    assert nodes['prepreg']['ref'] == {'id': data['ccl'], 'kind': 'product', 'name': data['ccl'] + ' 名稱'}
    assert diagram['position']['chain'][0]['items'][1]['ref']['id'] == data['ccl'] and diagram['position']['enters_at'] == 2
    assert len(diagram['structure']['assets']) == 2 and diagram['structure']['depicts'] == 'CoWoS 平台用載板示意'


def test_spec_diagram_suppliers_resolve_companies_and_mark_taiwan(spec_release):
    client, data = spec_release
    nodes = {node['id']: node for node in detail(client, data, 'products', data['abf'])['spec_diagram']['nodes']}
    makers = nodes['substrate']['suppliers']
    assert makers[0] == {'kind': 'company', 'id': data['tw'], 'name': data['tw'] + ' 名稱', 'code': '3037', 'taiwan': True}
    assert makers[1]['code'] == '4062 日' and makers[1]['taiwan'] is False
    unlisted, china, parent = nodes['prepreg']['suppliers']
    assert (unlisted['code'], unlisted['taiwan'], unlisted['kind']) == ('未上市', True, 'text')
    assert (china['code'], china['taiwan']) == ('301200 中', False)
    assert (parent['code'], parent['listed_as']) == ('ESI 美', 'Element Solutions')


def test_spec_diagram_reverse_links_stay_in_the_release(spec_release):
    client, data = spec_release
    expected = {'product_id': data['abf'], 'product_name': data['abf'] + ' 名稱'}
    assert detail(client, data, 'products', data['ccl'])['spec_diagram_refs'] == [{**expected, 'node_id': 'prepreg', 'node_label': '預浸材', 'step_id': 'prepare'}]
    assert detail(client, data, 'companies', data['tw'])['spec_diagram_refs'] == [
        {**expected, 'node_id': 'build', 'node_label': '增層製程', 'step_id': 'laminate'},
        {**expected, 'node_id': 'substrate', 'node_label': 'ABF 載板', 'step_id': 'test'}]
    plain = detail(client, data, 'products', data['plain'])
    assert plain['spec_diagram'] is None and plain['spec_diagram_refs'] == []
    assert detail(client, data, 'products', data['abf'])['spec_diagram_refs'] == []
    other = client.get(f'/api/v2/companies/{data["tw"]}', params={'release_id': data['other']}).json()['data']
    assert other['spec_diagram_refs'] == [{'product_id': 'product-elsewhere-' + data['token'], 'product_name': '別版產品',
                                           'node_id': 'substrate', 'node_label': 'ABF 載板'}]


def test_display_only_suppliers_never_become_search_results(spec_release):
    client, data = spec_release
    for query in ('範例台灣未上市廠', '大族數控', 'MacDermid'):
        found = client.get('/api/v2/search', params={'q': query, 'release_id': data['release']}).json()['data']
        assert found['items'] == [], query
    assert any(row['id'] == data['tw'] for row in
               client.get('/api/v2/search', params={'q': '範例台灣上市廠', 'release_id': data['release']}).json()['data']['items'])


def test_snapshot_export_keeps_the_spec_diagram_and_its_structure_art(spec_release, tmp_path):
    import json
    from app.public_snapshot import export, leak_findings
    client, data = spec_release
    root, _ = export(tmp_path / 'out', session=data['session'])
    assert leak_findings(root) == []
    stored = json.loads((root / f'v2/products/{data["abf"]}.json').read_text(encoding='utf-8'))
    api = client.get(f'/api/v2/products/{data["abf"]}', params={'release_id': data['release']}).json()
    assert stored['data']['spec_diagram']['nodes'] == api['data']['spec_diagram']['nodes']
    urls = [asset['url'] for asset in stored['data']['spec_diagram']['structure']['assets']]
    assert urls and all(url.startswith(f'/snapshot/{data["release"]}/assets/') for url in urls)
    assert all((root / url.split(f'/snapshot/{data["release"]}/', 1)[1]).exists() for url in urls)
