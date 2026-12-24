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


@pytest.fixture
def v2(request):
    url = os.environ.get('RESEARCH_PG_TEST_URL')
    if not url:
        pytest.skip('research v2 contracts require isolated PostgreSQL')
    engine = create_engine(url, hide_parameters=True)
    if engine.url.database != 'industry_research_test':
        raise RuntimeError('Refusing v2 fixtures outside research test DB')
    connection = engine.connect()
    transaction = connection.begin()
    token = uuid.uuid4().hex
    published, ready, preparing = [uuid.uuid4() for _ in range(3)]
    keys = ['company-v2-' + token + '-' + str(i) for i in range(3)]
    for release, status in [(published, 'ready'), (ready, 'ready'), (preparing, 'preparing')]:
        insert(connection, 'research_releases', {'release_id': release, 'git_commit': uuid.uuid4().hex + '00000000',
            'reader_profile': getattr(request, 'param', 'legacy'), 'schema_version': 'research-v1', 'content_hash': uuid.uuid4().hex * 2, 'status': status, 'reason': 'v2 isolated test'})
    for index, key in enumerate(keys):
        insert(connection, 'entities', {'entity_id': key, 'kind': 'company'})
        insert(connection, 'entity_snapshots', {'release_id': published if index < 2 else ready,
            'entity_id': key, 'kind': 'company', 'name': '測試公司' + str(index), 'summary': '合成契約資料',
            'markdown': '## 供應角色\n\n測試內容', 'data': {'gaps': ['未研究'], 'aliases': ['同名候選']},
            'semantic_hash': 'a' * 64})
        if index < 2:
            insert(connection, 'legacy_mappings', {'release_id': published, 'kind': 'company',
                'legacy_key': 'AMBIGUOUS', 'entity_id': key})
    insert(connection, 'legacy_mappings', {'release_id': published, 'kind': 'company', 'legacy_key': 'TEST', 'entity_id': keys[0]})
    role, product, concept = 'role-v2-' + token, 'product-v2-' + token, 'concept-v2-' + token
    for key, kind in [(role, 'role'), (product, 'product'), (concept, 'concept')]:
        content = {'related-ids':[keys[1],keys[2]],'comparisons':[{'left':product,'right':concept,
            'conditions':['合成比較條件'],'limitations':['合成比較限制']}]} if kind=='concept' else {}
        insert(connection, 'entities', {'entity_id': key, 'kind': kind})
        insert(connection, 'entity_snapshots', {'release_id': published, 'entity_id': key, 'kind': kind,
            'name': '合成分類', 'summary': '測試', 'markdown': '測試', 'data': content, 'semantic_hash': 'b' * 64})
    insert(connection, 'listings', {'release_id': published, 'listing_id': 'test', 'company_id': keys[0],
        'ticker': '1234.TW', 'market': 'TW', 'exchange': 'XTAI', 'share_class': 'test'})
    insert(connection, 'taxonomy_links', {'release_id': published, 'link_id': 'test-company', 'parent_id': role, 'child_id': keys[0]})
    insert(connection, 'taxonomy_links', {'release_id': published, 'link_id': 'test-product', 'parent_id': role, 'child_id': product})
    insert(connection, 'company_offerings', {'release_id': published, 'offering_id': 'test',
        'company_id': keys[0], 'product_id': product, 'role_id': role, 'conditions': ['測試']})
    structures = {
        'thermal': {'upstream': [], 'downstream': ['odm'], 'themes': ['liquid-cooling'], 'companies': []},
        'pcb': {'upstream': [], 'downstream': ['odm'], 'themes': [], 'companies': []},
        'power': {'upstream': [], 'downstream': ['odm'], 'themes': ['liquid-cooling'], 'companies': []},
        'odm': {'upstream': ['thermal', 'pcb', 'power'], 'downstream': ['thermal'], 'themes': [], 'companies': []}}
    for legacy_id, authored in structures.items():
        key = 'segment-' + legacy_id
        insert(connection, 'entities', {'entity_id': key, 'kind': 'segment'}, True)
        insert(connection, 'entity_snapshots', {'release_id': published, 'entity_id': key, 'kind': 'segment',
            'name': legacy_id, 'summary': '合成結構測試', 'markdown': '測試', 'data': {**authored,'layer':'ai-server','segment':legacy_id}, 'semantic_hash': 'c' * 64})
    insert(connection, 'entities', {'entity_id': 'theme-liquid-cooling', 'kind': 'theme'}, True)
    insert(connection, 'entity_snapshots', {'release_id': published, 'entity_id': 'theme-liquid-cooling', 'kind': 'theme',
        'name': '液冷結構測試', 'summary': '合成資料', 'markdown': '測試', 'data': {'segments': ['thermal', 'power']}, 'semantic_hash': 'd' * 64})
    for source, target, kind in [('thermal', 'odm', 'segment-supply'), ('odm', 'thermal', 'segment-feedback')]:
        insert(connection, 'relations', {'release_id': published, 'relation_id': source + '-to-' + target,
            'source_id': 'segment-' + source, 'target_id': 'segment-' + target, 'kind': kind, 'direction': 'directed',
            'mechanism': '合成結構測試', 'conditions': ['測試'], 'confidence': 'inference', 'data': {}})
    # Synthetic aliases exercise matching, not real company identity assertions.
    for key, aliases in [(keys[0], ['臺積電', '台積電', 'NVIDIA', 'AMD', '1234.TW', '同名候選']),
                          (keys[1], ['AMDOCS', '同名候選']), (product, ['冷板', 'cold plate']),
                          (concept, ['熱阻', 'thermal resistance']), (keys[2], ['未發布搜尋'])]:
        for alias in aliases:
            insert(connection, 'entity_aliases', {'release_id': ready if key == keys[2] else published,
                'entity_id': key, 'alias': alias, 'normalized': normalize(alias), 'alias_kind': 'alias'})
    cited = document(connection, published, 'document-' + token, 'one', '實際引用測試', 'https://example.org/one',
                     'informative', {'locator': 'section', 'excerpt': '合法短摘錄', 'parser-error': 'must not appear'})
    unreferenced = document(connection, published, 'document-unused-' + token, 'one', '未被引用版本',
                            'https://example.org/unused', 'informative', {}, cited=False)
    insert(connection, 'research_claims', {'release_id': published, 'entity_id': keys[0], 'claim_id': 'product',
        'statement': '僅為合成測試主張', 'confidence': 'inference', 'conditions': ['測試'], 'reviewed': '2026-10-16'})
    insert(connection, 'claim_evidence', {'release_id': published, 'entity_id': keys[0], 'claim_id': 'product',
        'ordinal': 0, 'revision_id': cited, 'locator': 'section', 'stance': 'supporting', 'applicable_period': '測試', 'data': {}})
    insert(connection, 'offering_claims', {'release_id': published, 'offering_id': 'test',
        'entity_id': keys[0], 'claim_id': 'product'})
    if getattr(request, 'param', None) != 'concept-v1':
        insert(connection, 'relations', {'release_id': published, 'relation_id': 'old-named-supply',
            'source_id': keys[0], 'target_id': keys[1], 'kind': 'named-supply', 'direction': 'directed',
            'mechanism': '合成舊版供應關係', 'conditions': ['測試'], 'confidence': 'inference', 'data': {}})
    uncited = document(connection, ready, 'document-private-' + token, 'one', '未發布文件', 'https://example.org/private',
                       'informative', {'parser-error': 'must not appear'})
    connection.execute(text("UPDATE research.research_releases SET status='published',published_at=now() WHERE release_id=:id"), {'id': published})
    connection.execute(text('INSERT INTO research.release_head VALUES (true,:id,1,now()) ON CONFLICT(singleton) DO UPDATE SET release_id=excluded.release_id,first_concept_release_id=NULL'), {'id': published})
    connection.execute(text('SET CONSTRAINTS ALL IMMEDIATE'))
    connection.execute(text('SET LOCAL ROLE research_reader'))
    session = Session(bind=connection, expire_on_commit=False, join_transaction_mode='create_savepoint')
    app.dependency_overrides[get_research_session] = lambda: session
    app.dependency_overrides[get_session] = lambda: session
    try:
        with TestClient(app) as client:
            yield client, {'release': str(published), 'ready': str(ready), 'preparing': str(preparing),
                           'keys': keys, 'doc': 'document-' + token, 'cited': cited,
                           'unused_doc': 'document-unused-' + token, 'unreferenced': unreferenced,
                           'role': role, 'product': product, 'concept': concept,
                           'private_doc': 'document-private-' + token, 'uncited': uncited, 'session': session}
    finally:
        app.dependency_overrides.clear()
        session.close()
        transaction.rollback()
        connection.close()
        engine.dispose()


def test_manifest_pagination_pin_and_legacy_coexist(v2):
    client, data = v2
    manifest = client.get('/api/v2/manifest')
    assert manifest.status_code == 200 and manifest.json()['release_id'] == data['release']
    assert manifest.headers['Cache-Control'] == 'no-store'
    first = client.get('/api/v2/companies', params={'limit': 1, 'release_id': data['release']}).json()
    assert len(first['data']['items']) == 1 and first['data']['has_more']
    second = client.get('/api/v2/companies', params={'limit': 1, 'release_id': data['release'], 'cursor': first['data']['next_cursor']}).json()
    assert first['data']['items'][0]['id'] != second['data']['items'][0]['id']
    # Existing synthetic PG companies may exist; all cursor rows remain pinned.
    assert second['release_id'] == data['release']
    assert client.get('/api/health').json()['status'] == 'ok'


def test_unknown_and_unpublished_releases_are_not_reader_content(v2):
    client, data = v2
    for release in (data['ready'], data['preparing'], str(uuid.uuid4())):
        response = client.get('/api/v2/companies', params={'release_id': release})
        assert response.status_code == 404 and response.json()['code'] == 'release-not-found'
    response = client.get('/api/v2/companies/company-missing')
    assert response.status_code == 404
    assert {'code', 'message', 'request_id', 'retryable'} <= response.json().keys()
    assert response.headers['X-Request-ID'] == response.json()['request_id']
    assert client.get('/api/v2/companies', params={'limit': 101}).status_code == 422
    assert client.get('/api/v2/companies', params={'cursor': 'not-json'}).status_code == 422


def test_resolve_unknown_and_ambiguity(v2):
    client, data = v2
    assert client.get('/api/v2/resolve', params={'kind': 'company', 'key': 'TEST'}).json()['data']['id'] == data['keys'][0]
    assert client.get('/api/v2/resolve', params={'kind': 'company', 'key': 'missing'}).status_code == 404
    ambiguous = client.get('/api/v2/resolve', params={'kind': 'company', 'key': 'AMBIGUOUS'})
    assert ambiguous.status_code == 409 and len(ambiguous.json()['candidates']) == 2


def test_document_versions_are_fixed_and_do_not_expose_maintenance(v2):
    client, data = v2
    response = client.get('/api/v2/documents/' + data['doc'] + '/revisions/' + data['cited'])
    assert response.status_code == 200
    assert response.json()['data']['locators'][0]['excerpt'] == '合法短摘錄'
    assert 'parser-error' not in response.text and 'data' not in response.json()['data']
    assert client.get('/api/v2/documents/' + data['doc'] + '/revisions/latest').status_code == 404
    assert client.get('/api/v2/documents/' + data['doc'] + '/revisions/one').json()['data']['revision_id'] == data['cited']
    assert client.get('/api/v2/documents/' + data['private_doc'] + '/revisions/' + data['uncited']).status_code == 404
    assert client.get('/api/v2/documents/' + data['unused_doc'] + '/revisions/' + data['unreferenced']).status_code == 404
    claims = client.get('/api/v2/companies/' + data['keys'][0]).json()['data']['claims']
    assert claims[0]['evidence'][0]['revision_id'] == data['cited']


def test_authored_related_and_comparison_targets_resolve_only_in_same_release(v2):
    client,data=v2
    response=client.get('/api/v2/concepts/'+data['concept'],params={'release_id':data['release']})
    result=response.json()
    assert result['release_id']==data['release']
    related={row['id'] for row in result['data']['related']}
    assert related=={data['keys'][1],data['product']}
    assert data['keys'][2] not in related
    assert data['keys'][2] not in response.text
    assert result['data']['content']['comparisons'][0]['conditions']==['合成比較條件']


def test_detail_and_cursor_do_not_mix_filters(v2):
    client, data = v2
    item = client.get('/api/v2/companies/' + data['keys'][1]).json()['data']
    assert item['markdown'].startswith('## 供應角色') and item['claims'] == []
    assert 'raw' not in item and 'source-identifiers' not in item['content']
    first = client.get('/api/v2/companies', params={'limit': 1}).json()
    response = client.get('/api/v2/companies', params={'market': 'US', 'cursor': first['data']['next_cursor']})
    assert response.status_code == 409 and response.json()['code'] == 'cursor-conflict'


def test_catalog_and_market_role_category_filters(v2):
    client, data = v2
    catalog = client.get('/api/v2/catalog').json()['data']
    assert {data['role'], data['product'], 'segment-thermal', 'theme-liquid-cooling'} <= {r['id'] for r in catalog['items']}
    assert len(catalog['links']) == 2
    for filters in ({'market': 'TW'}, {'role': data['role']}, {'category': data['role']}, {'category':data['product']}):
        result = client.get('/api/v2/companies', params=filters).json()['data']['items']
        assert [r['id'] for r in result] == [data['keys'][0]]
    assert client.get('/api/v2/companies', params={'market': 'US'}).json()['data']['items'] == []


def test_legacy_map_return_is_release_scoped_and_absent_without_mapping(v2):
    client,data=v2
    segment=client.get('/api/v2/segments/segment-thermal',params={'release_id':data['release']}).json()['data']
    assert segment['legacy_return']=={'url':'/?layer=ai-server&segment=thermal','label':'回到「thermal」產業地圖'}
    assert client.get('/api/v2/products/'+data['product']).json()['data']['legacy_return'] is None
    assert client.get('/api/v2/segments/segment-thermal',params={'release_id':data['ready']}).status_code==404


def chain_release(data):
    """Published releases are immutable, so author a separate release: map segment → chain → role → products and a company."""
    connection=data['session'].connection()
    connection.execute(text('RESET ROLE'))
    release,token=uuid.uuid4(),uuid.uuid4().hex
    insert(connection,'research_releases',{'release_id':release,'git_commit':uuid.uuid4().hex+'00000000','schema_version':'research-v1',
        'content_hash':uuid.uuid4().hex*2,'status':'ready','reason':'chain test'})
    keys={'application':'application-trail-'+token,'role':'role-trail-'+token,'product':'product-trail-'+token,
          'other':'product-other-'+token,'company':data['keys'][0]}
    flow={'question':'熱怎麼送出去？','flow-steps':[{'label':'取熱','note':'晶片端','products':[keys['product']]},{'label':'排熱'}]}
    for key,kind,name,content in [('segment-thermal','segment','散熱',{'layer':'ai-server','segment':'thermal'}),(keys['application'],'application','合成供應鏈',flow),
                                  (keys['role'],'role','合成角色',{}),(keys['product'],'product','合成產品',{}),(keys['other'],'product','其他合成產品',{}),
                                  (keys['company'],'company','合成公司',{})]:
        insert(connection,'entities',{'entity_id':key,'kind':kind},True)
        insert(connection,'entity_snapshots',{'release_id':release,'entity_id':key,'kind':kind,'name':name,'summary':'測試',
            'markdown':'測試','data':content,'semantic_hash':'e'*64})
    for parent,child in [('segment-thermal',keys['application']),(keys['application'],keys['role']),(keys['role'],keys['product']),
                         (keys['role'],keys['other']),(keys['role'],keys['company'])]:
        insert(connection,'taxonomy_links',{'release_id':release,'link_id':'trail-'+child,'parent_id':parent,'child_id':child})
    insert(connection,'company_offerings',{'release_id':release,'offering_id':'offering-'+token,'company_id':keys['company'],
        'product_id':keys['product'],'role_id':keys['role'],'conditions':['合成能力條件']})
    connection.execute(text("UPDATE research.research_releases SET status='published',published_at=now() WHERE release_id=:id"),{'id':release})
    connection.execute(text('SET LOCAL ROLE research_reader'))
    return {'release_id':str(release)},keys


def test_reading_trail_runs_from_map_segment_to_supply_chain(v2):
    client,data=v2
    pinned,keys=chain_release(data)
    application,product=keys['application'],keys['product']
    assert client.get('/api/v2/products/'+product,params=pinned).json()['data']['trail']==[
        {'id':'segment-thermal','kind':'segment','name':'散熱','url':'/?layer=ai-server&segment=thermal'},
        {'id':application,'kind':'application','name':'合成供應鏈','url':None}]
    assert client.get('/api/v2/applications/'+application,params=pinned).json()['data']['trail']==[
        {'id':'segment-thermal','kind':'segment','name':'散熱','url':'/?layer=ai-server&segment=thermal'}]
    # A company can sit in several chains, so it gets no single trail.
    assert client.get('/api/v2/companies/'+data['keys'][0],params=pinned).json()['data']['trail']==[]


def test_supply_chain_reads_steps_products_evidence_and_positions(v2):
    client,data=v2
    pinned,keys=chain_release(data)
    index=client.get('/api/v2/chains',params=pinned).json()['data']['items']
    assert [(item['id'],item['question'],item['steps'],item['segments']) for item in index]==[
        (keys['application'],'熱怎麼送出去？',['取熱','排熱'],[{'id':'segment-thermal','name':'散熱'}])]
    assert client.get('/api/v2/chains',params={**pinned,'segment':'segment-thermal'}).json()['data']['items'][0]['id']==keys['application']
    assert client.get('/api/v2/chains',params={**pinned,'segment':'segment-pcb'}).json()['data']['items']==[]
    assert client.get('/api/v2/chains',params={**pinned,'segment':'../admin'}).status_code==422
    application=client.get('/api/v2/applications/'+keys['application'],params=pinned).json()['data']
    chain=application['chain']
    assert application['content']['question']=='熱怎麼送出去？' and application['chains']==[]
    assert [step['label'] for step in chain['steps']]==['取熱','排熱'] and chain['steps'][1]['products']==[]
    assert chain['steps'][0]['products']==[{'id':keys['product'],'name':'合成產品','name_en':None,'summary':'測試','plain':None,
        'definition':None,'why':None,'watch':[],'companies':[{'id':keys['company'],'name':'合成公司','role':'合成角色'}]}]
    assert [item['id'] for item in chain['other_products']]==[keys['other']] and chain['other_products'][0]['companies']==[]
    product=client.get('/api/v2/products/'+keys['product'],params=pinned).json()['data']
    assert product['chain'] is None and [step['here'] for step in product['chains'][0]['steps']]==[True,False]
    role=client.get('/api/v2/roles/'+keys['role'],params=pinned).json()['data']
    assert [step['here'] for step in role['chains'][0]['steps']]==[True,False]
    company=client.get('/api/v2/companies/'+keys['company'],params=pinned).json()['data']
    assert [(chain['id'],chain['products']) for chain in company['chains']]==[(keys['application'],[{'id':keys['product'],'name':'合成產品'}])]


PRIVATE_LISTING=('listed-companies','source-id','synthetic-list','https://example.org/listed','2001-02-03','checked')


def atlas_release(data,extra_products=0,fields=True):
    """Three layers over two industries. Product a is listed and evidenced, b only listed, c only evidenced, d has neither."""
    connection=data['session'].connection()
    connection.execute(text('RESET ROLE'))
    release,token=uuid.uuid4(),uuid.uuid4().hex
    insert(connection,'research_releases',{'release_id':release,'git_commit':uuid.uuid4().hex+'00000000','schema_version':'research-v1',
        'reader_profile':'concept-v1','content_hash':uuid.uuid4().hex*2,'status':'ready','reason':'atlas test'})
    keys={name:kind+'-'+name+'-'+token for name,kind in [('second','application'),('first','application'),('chips','application'),
        ('role','role'),('other','role'),('bare','role'),('a','product'),('b','product'),('c','product'),('d','product'),
        ('zeta','company'),('alpha','company'),('mid','company'),('plain','company')]}
    def listed(*items):
        return {'listed-companies':[{'company':keys[name],'role':role,'source':{'source-id':'synthetic-list','url':'https://example.org/listed',
            'checked':'2001-02-03'}} for name,role in items]} if fields else {}
    layer=lambda order,name:{'atlas-order':order,'atlas-name':name} if fields else {}
    entry={'atlas':{'name-en':'Synthetic A','plain':'合成白話','why':'合成重要性','watch':['觀察一','觀察二']}} if fields else {}
    rows=[('segment-thermal','segment','散熱',{'layer':'ai-server','segment':'thermal'}),('segment-foundry','segment','晶圓代工',{'layer':'semiconductor','segment':'foundry'}),
        (keys['first'],'application','合成液冷應用',{**layer(1,'合成液冷'),'question':'熱怎麼送出去？','flow-steps':[{'label':'取熱','note':'晶片端','products':[keys['b'],keys['a']]},{'label':'排熱'}]}),
        (keys['second'],'application','合成供電應用',layer(2,'合成供電')),(keys['chips'],'application','合成製造應用',layer(3,'合成製造')),
        (keys['role'],'role','合成供應角色',{}),(keys['other'],'role','另一角色',{}),(keys['bare'],'role','只有列名的角色',{}),
        (keys['a'],'product','產品甲',{**entry,'definition':'合成定義',**listed(('zeta','列名角色'),('alpha','甲的列名'))}),
        (keys['b'],'product','產品乙',listed(('zeta','乙的列名'))),(keys['c'],'product','產品丙',{}),(keys['d'],'product','產品丁',{}),
        (keys['zeta'],'company','最後公司',{'aliases':['Zeta'],'listings':[{'ticker':'9999.TW','market':'TW','exchange':'XTAI'}]}),
        (keys['alpha'],'company','甲公司',{'roles':[{'segment-id':'segment-thermal','description':'既有環節角色','tier':1}]}),
        (keys['mid'],'company','中間公司',{'roles':[{'segment-id':'segment-foundry','description':'不相關環節的角色','tier':1},{'segment-id':'segment-thermal','description':'散熱既有角色','tier':1}]}),
        (keys['plain'],'company','無角色公司',{})]
    rows+=[('product-extra-'+str(i)+'-'+token,'product','大量產品',listed(('zeta','列名角色'))) for i in range(extra_products)]
    for key,kind,name,content in rows:
        insert(connection,'entities',{'entity_id':key,'kind':kind},True)
        insert(connection,'entity_snapshots',{'release_id':release,'entity_id':key,'kind':kind,'name':name,'summary':'合成摘要','markdown':'測試',
            'data':content,'semantic_hash':'f'*64})
    links=[('segment-thermal',keys['first']),('segment-thermal',keys['second']),('segment-foundry',keys['second']),('segment-foundry',keys['chips']),
        (keys['first'],keys['role']),(keys['first'],keys['bare']),(keys['second'],keys['other']),(keys['role'],keys['a']),(keys['role'],keys['d']),
        (keys['bare'],keys['b']),(keys['other'],keys['c'])]+[(keys['other'],row[0]) for row in rows if row[0].startswith('product-extra-')]
    for index,(parent,child) in enumerate(links):
        insert(connection,'taxonomy_links',{'release_id':release,'link_id':'atlas-'+str(index),'parent_id':parent,'child_id':child})
    cited=document(connection,release,'document-atlas-'+token,'one','合成能力文件','https://example.org/capability','informative',{'locator':'section'})
    for company in ('alpha','mid','plain'):
        insert(connection,'research_claims',{'release_id':release,'entity_id':keys[company],'claim_id':'capability','statement':'合成能力主張',
            'confidence':'well-supported','conditions':['測試'],'reviewed':'2026-10-16'})
        insert(connection,'claim_evidence',{'release_id':release,'entity_id':keys[company],'claim_id':'capability','ordinal':0,
            'revision_id':cited,'locator':'section','stance':'supporting','applicable_period':'測試','data':{}})
    for company,product,role in [('plain','a','role'),('mid','a','role'),('alpha','a','role'),('mid','c','other')]:
        offering='offering-'+company+'-'+product+'-'+token
        insert(connection,'company_offerings',{'release_id':release,'offering_id':offering,'company_id':keys[company],'product_id':keys[product],
            'role_id':keys[role],'conditions':['合成能力條件']})
        insert(connection,'offering_claims',{'release_id':release,'offering_id':offering,'entity_id':keys[company],'claim_id':'capability'})
    connection.execute(text("UPDATE research.research_releases SET status='published',published_at=now() WHERE release_id=:id"),{'id':release})
    connection.execute(text('SET LOCAL ROLE research_reader'))
    return {'release_id':str(release)},keys


def read(client,path,params):
    response=client.get('/api/v2/'+path,params=params)
    assert response.status_code==200,response.text
    # Listing sources are maintenance data in every reader response, not only the new route.
    assert not [value for value in PRIVATE_LISTING if value in response.text]
    return response.json()['data']


def test_representative_companies_follow_one_rule_on_every_page(v2):
    client,data=v2
    pinned,keys=atlas_release(data)
    # Listings in authored order, then evidence-only companies by ID; a company in both appears once with its listed role.
    expected=[{'id':keys['zeta'],'name':'最後公司','role':'列名角色'},{'id':keys['alpha'],'name':'甲公司','role':'甲的列名'},
              {'id':keys['mid'],'name':'中間公司','role':'散熱既有角色'},{'id':keys['plain'],'name':'無角色公司','role':'合成供應角色'}]
    assert read(client,'products/'+keys['a'],pinned)['representative_companies']=={'items':expected,'truncated':False}
    assert read(client,'products/'+keys['d'],pinned)['representative_companies']=={'items':[],'truncated':False}
    chain=read(client,'applications/'+keys['first'],pinned)['chain']
    assert [item['id'] for item in chain['steps'][0]['products']]==[keys['b'],keys['a']] and chain['steps'][0]['products'][1]['companies']==expected
    layers=read(client,'atlas',pinned)['layers']
    assert layers[0]['groups'][0]['products']==chain['steps'][0]['products']
    role=read(client,'roles/'+keys['role'],pinned)['representative_companies']['items']
    assert [(item['id'],[(product['id'],product['role'],len(product['claim_refs'])) for product in item['products']]) for item in role]==[
        (keys['zeta'],[(keys['a'],'列名角色',0)]),(keys['alpha'],[(keys['a'],'甲的列名',1)]),(keys['mid'],[(keys['a'],'散熱既有角色',1)]),(keys['plain'],[(keys['a'],'合成供應角色',1)])]
    bare=read(client,'roles/'+keys['bare'],pinned)['representative_companies']['items']
    assert bare==[{'id':keys['zeta'],'name':'最後公司','products':[{'id':keys['b'],'name':'產品乙','role':'乙的列名','claim_refs':[]}]}]


def test_listed_company_pages_and_directory_filters(v2):
    client,data=v2
    pinned,keys=atlas_release(data)
    zeta=read(client,'companies/'+keys['zeta'],pinned)['chains']
    assert [(chain['id'],[product['id'] for product in chain['products']],[step['here'] for step in chain['steps']]) for chain in zeta]==[
        (keys['first'],[keys['a'],keys['b']],[True,False])]
    mid=read(client,'companies/'+keys['mid'],pinned)['chains']
    assert [(chain['id'],[product['id'] for product in chain['products']]) for chain in mid]==[(keys['first'],[keys['a']]),(keys['second'],[keys['c']])]
    members=lambda role:{item['id'] for item in read(client,'companies',{**pinned,'role':keys[role]})['items']}
    assert members('role')=={keys[name] for name in ('zeta','alpha','mid','plain')}
    assert members('bare')=={keys['zeta']} and members('other')=={keys['mid']}
    # The application filter follows the same rule through every product below the supply chain.
    covered=lambda chain:{item['id'] for item in read(client,'companies',{**pinned,'category':keys[chain]})['items']}
    assert covered('first')=={keys[name] for name in ('zeta','alpha','mid','plain')} and covered('second')=={keys['mid']}


def test_listings_never_enter_the_relation_graph(v2):
    client,data=v2
    pinned,keys=atlas_release(data)
    assert not read(client,'graphs',{**pinned,'root':keys['zeta']})['edges']
    edges=read(client,'graphs',{**pinned,'root':keys['a']})['edges']
    assert sorted(edge['source'] for edge in edges if edge['kind']=='capability')==sorted(keys[name] for name in ('alpha','mid','plain'))
    assert keys['zeta'] not in str(edges)


def test_atlas_orders_layers_and_keeps_products_outside_steps(v2):
    client,data=v2
    pinned,keys=atlas_release(data)
    result=read(client,'atlas',pinned)
    assert [(layer['id'],layer['order'],layer['name'],layer['title'],layer['industry']) for layer in result['layers']]==[
        (keys['first'],1,'合成液冷','合成液冷應用','ai-server'),
        # One AI-server segment is enough, even when another parent is a semiconductor segment.
        (keys['second'],2,'合成供電','合成供電應用','ai-server'),(keys['chips'],3,'合成製造','合成製造應用','semiconductor')]
    first,second,chips=result['layers']
    assert first['question']=='熱怎麼送出去？' and first['steps']==['取熱','排熱']
    assert [(group['label'],[product['id'] for product in group['products']]) for group in first['groups']]==[
        ('取熱',[keys['b'],keys['a']]),(None,[keys['d']])]
    assert [group['label'] for group in second['groups']]==[None] and chips['groups']==[]
    entry=first['groups'][0]['products'][1]
    assert {key:entry[key] for key in ('name_en','plain','definition','why','watch')}=={'name_en':'Synthetic A',
        'plain':'合成白話','definition':'合成定義','why':'合成重要性','watch':['觀察一','觀察二']}
    companies={item['id']:item for item in result['companies']}
    assert set(companies)=={keys[name] for name in ('zeta','alpha','mid','plain')}
    assert companies[keys['zeta']]=={'id':keys['zeta'],'name':'最後公司','aliases':['Zeta'],'listings':[{'market':'TW','ticker':'9999.TW'}]}


def test_atlas_reads_releases_without_layer_fields(v2):
    client,data=v2
    pinned,keys=atlas_release(data,fields=False)
    layers=read(client,'atlas',pinned)['layers']
    ordered=sorted([(keys['first'],'合成液冷應用'),(keys['second'],'合成供電應用'),(keys['chips'],'合成製造應用')])
    assert [(layer['id'],layer['name']) for layer in layers]==ordered and all(layer['order'] is None for layer in layers)
    product=next(product for layer in layers for group in layer['groups'] for product in group['products'] if product['id']==keys['a'])
    assert product['plain'] is None and product['watch']==[] and [company['id'] for company in product['companies']]==sorted(keys[name] for name in ('alpha','mid','plain'))


def test_atlas_is_pinned_cached_and_retired_with_its_release(v2):
    client,data=v2
    pinned,keys=atlas_release(data)
    response=client.get('/api/v2/atlas',params=pinned)
    assert response.json()['release_id']==pinned['release_id'] and response.headers['Cache-Control'].startswith('public,max-age=86400')
    assert client.get('/api/v2/atlas',params=pinned,headers={'If-None-Match':response.headers['ETag']}).status_code==304
    # Without a pin the current head answers, and only that request stays uncached.
    head=client.get('/api/v2/atlas')
    assert head.json()['release_id']==data['release'] and head.headers['Cache-Control']=='no-store'
    assert client.get('/api/v2/atlas',params={'release_id':data['ready']}).status_code==404
    connection=data['session'].connection()
    connection.execute(text('RESET ROLE'))
    connection.execute(text('UPDATE research.release_head SET release_id=:id,first_concept_release_id=:id'),{'id':pinned['release_id']})
    connection.execute(text('SET LOCAL ROLE research_reader'))
    retired=client.get('/api/v2/atlas',params={'release_id':data['release']})
    assert (retired.status_code,retired.json()['code'])==(410,'release-retired')


def test_atlas_query_count_does_not_grow_with_products(v2):
    from sqlalchemy import event
    client,data=v2
    counts=[]
    for extra in (0,60):
        pinned,_=atlas_release(data,extra_products=extra)
        engine,statements=data['session'].get_bind().engine,[]
        record=lambda conn,cursor,statement,*rest:statements.append(statement)
        event.listen(engine,'before_cursor_execute',record)
        try:
            layers=read(client,'atlas',pinned)['layers']
        finally:
            event.remove(engine,'before_cursor_execute',record)
        assert sum(len(group['products']) for layer in layers for group in layer['groups'])==4+extra
        counts.append(len(statements))
    assert 0<counts[0]==counts[1]<=10


def test_database_failure_is_retryable_and_does_not_leak_details(v2):
    from sqlalchemy.exc import OperationalError
    client, _ = v2
    def unavailable():
        raise OperationalError('private SQL', {}, Exception('private connection detail'))
    app.dependency_overrides[get_research_session] = unavailable
    response = client.get('/api/v2/manifest')
    assert response.status_code == 503 and response.json()['retryable']
    assert response.headers['Retry-After'] == '5'
    assert 'private' not in response.text and response.json()['request_id']


def test_role_company_products_and_claims_use_the_same_release(v2):
    client, data = v2
    params = {'release_id': data['release']}
    role = client.get('/api/v2/roles/' + data['role'], params=params).json()
    companies = role['data']['representative_companies']
    assert role['release_id'] == data['release'] and not companies['truncated']
    assert [company['id'] for company in companies['items']] == data['keys'][:1]
    product, = companies['items'][0]['products']
    assert product['id'] == data['product']
    for ref in product['claim_refs']:
        body = client.get('/api/v2/companies/' + ref['entity_id'], params=params).json()
        claim = next(item for item in body['data']['claims'] if item['id'] == ref['claim_id'])
        citation = claim['evidence'][0]
        response = client.get('/api/v2/documents/' + citation['document_id'] + '/revisions/' + citation['revision_id'], params=params)
        assert response.status_code == 200 and response.json()['release_id'] == data['release']
    assert client.get('/api/v2/companies/company-unknown', params=params).status_code == 404
    graph = client.get('/api/v2/graphs', params={**params, 'root': data['keys'][0]}).json()['data']
    assert any(edge['kind'] == 'capability' and edge['target'] == data['product'] for edge in graph['edges'])
    assert all(edge['kind'] != 'named-supply' for edge in graph['edges'])
