from datetime import datetime, timezone

from app.research_briefs import official_item, project_rows


def disclosure():
    return {'source_id':'twse-announcements','ticker':'2330.TW','external_id':'tw-fixture-one',
            'entity_id':'company-tsmc','name':'測試發行人','title':'測試發行人：重大訊息','kind':'announcement',
            'published_at':datetime(2026,12,4,1,30,tzinfo=timezone.utc),
            'url':'https://openapi.twse.com.tw/','roles':[{'segment-id':'segment-foundry'}],
            'raw':{'公司代號':'2330','發言日期':'1151204','發言時間':'093000','主旨':'重大訊息'}}


def test_official_locator_uses_date_time_and_issuer():
    row = disclosure()
    item, _ = official_item(row)
    assert item['date'] == '2026-12-04'
    assert 'co_id=2330' in item['url'] and 'year=115' in item['url']
    assert '09:30:00' in item['locator']
    assert 'raw' not in item


def test_missing_locator_and_conflicting_tw_versions_are_withheld():
    row = disclosure()
    items, withheld = project_rows([row,row])
    assert len(items) == 1 and not withheld[row['source_id']]
    items, withheld = project_rows([row,{**row,'external_id':'tw-fixture-two'}])
    assert not items and withheld[row['source_id']] == 2
    assert official_item({**row,'raw':{**row['raw'],'發言時間':'invalid'}}) is None


def test_sec_exact_accession_and_cik_are_required():
    row = {**disclosure(),'source_id':'sec-submissions','kind':'filing','external_id':'0000012345-26-000001',
           'url':'https://www.sec.gov/Archives/edgar/data/12345/000001234526000001/filing.htm',
           'raw':{'form':'8-K'},'source_identifiers':[{'provider':'sec-cik','value':'0000012345'}]}
    assert official_item(row)[0]['source'] == 'sec-submissions'
    assert official_item({**row,'url':row['url'].replace('/12345/','/12346/')}) is None
    assert official_item({**row,'raw':{'form':'10-K'}}) is None
