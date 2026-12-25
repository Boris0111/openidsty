"""Public event export against isolated PostgreSQL: what is included, what never leaves the database, and its cost."""
import json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
import uuid
import pytest
import yaml
from sqlalchemy import event as sqlalchemy_event, text
from test_research_v2 import v2  # noqa: F401
from app.public_events import PublicEventsError, collect, export, feed_findings, summary
from app.research_compile import insert

NOW = datetime(2026, 12, 25, 8, tzinfo=timezone.utc)
SECRET_BODY, SECRET_EVIDENCE = '不得公開的內文片段', '不得公開的分類依據'
THERMAL = ('segment-thermal', 'direct')


@pytest.fixture
def world(v2):  # noqa: F811
    client, data = v2
    session, connection = data['session'], data['session'].connection()
    token = uuid.uuid4().hex
    approved, second, other = (name + '-' + token for name in ('media', 'second', 'exchange'))

    def write(statement, params=None):
        connection.execute(text('RESET ROLE'))
        result = connection.execute(text(statement), params or {})
        connection.execute(text('SET LOCAL ROLE research_reader'))
        return result
    segment = 'synthetic-' + token[:20]
    write("INSERT INTO public.segments(id,layer,name,position,data,prose) VALUES(:id,'ai-server','合成',1,'{}','')", {'id': segment})
    for identifier, fetched in ((approved, NOW - timedelta(hours=3)), (second, NOW - timedelta(hours=1)), (other, NOW)):
        write("""INSERT INTO public.sources(id,name,url,status,data,new_count,last_attempt,last_success,error)
            VALUES(:id,'執行中的名稱','https://example.org/','failed','{}',0,:now,:fetched,'HTTP 403 private')""",
              {'id': identifier, 'now': NOW, 'fetched': fetched})
    connection.execute(text('RESET ROLE'))
    # A published release that is not the current head: the public site may show an older one.
    release, company = uuid.uuid4(), data['keys'][0]
    insert(connection, 'research_releases', {'release_id': release, 'git_commit': uuid.uuid4().hex + '00000000', 'reader_profile': 'legacy',
        'schema_version': 'research-v1', 'content_hash': uuid.uuid4().hex * 2, 'status': 'preparing', 'reason': 'public events test'})
    for entity, kind, name in (('segment-thermal', 'segment', '散熱'), ('segment-pcb', 'segment', '電路板'),
                               ('theme-liquid-cooling', 'theme', '液冷'), (company, 'company', '測試公司')):
        insert(connection, 'entity_snapshots', {'release_id': release, 'entity_id': entity, 'kind': kind, 'name': name,
            'summary': '合成', 'markdown': '合成', 'data': {}, 'semantic_hash': 'e' * 64})
    insert(connection, 'release_sources', {'release_id': release, 'source_id': approved, 'name': '研究版本的來源名稱',
                                           'url': 'https://example.org/', 'data': {}})
    connection.execute(text("UPDATE research.research_releases SET status='published',published_at=now() WHERE release_id=:id"), {'id': release})
    insert(connection, 'entities', {'entity_id': 'segment-newer-' + token, 'kind': 'segment'})
    connection.execute(text('SET LOCAL ROLE research_reader'))

    def event(title, links=(THERMAL,), source=approved, nature='report', at=NOW - timedelta(days=1), **changes):
        row = {'source': source, 'external': uuid.uuid4().hex, 'title': title, 'body': SECRET_BODY, 'lifecycle': 'published',
               'published_at': at, 'reported_at': None, 'precision': 'minute', 'semantics': 'publication', 'routine': False,
               'url': f'https://example.org/{uuid.uuid4().hex}', **changes}
        identifier = write('''INSERT INTO public.events(source_id,external_id,title,body,kind,lifecycle,published_at,reported_at,
            published_precision,date_semantics,routine,fetched_at,url,mentioned,raw,feeds)
            VALUES(:source,:external,:title,:body,'industry_news',:lifecycle,:published_at,:reported_at,:precision,:semantics,
            :routine,now(),:url,'[]',CAST(:raw AS json),'[]') RETURNING id''',
            {**row, 'raw': json.dumps({'excerpt': SECRET_BODY})}).scalar_one()
        connection.execute(text('RESET ROLE'))
        for link in links:
            entity, relevance, own = (*link, nature)[:3]
            insert(connection, 'event_entity_links', {'event_id': identifier, 'entity_id': entity, 'relevance': relevance,
                                                      'source_nature': own})
        connection.execute(text('SET LOCAL ROLE research_reader'))
        # Classification keeps the matched source text beside the event, one join away from the export.
        write('INSERT INTO public.event_segments(event_id,segment_id,relevance,evidence) VALUES(:id,:segment,\'direct\',CAST(:evidence AS json))',
              {'id': identifier, 'segment': segment, 'evidence': json.dumps([SECRET_EVIDENCE])})
        return row

    def run(sources=(approved, second)):
        return collect(session, str(release), sources, NOW)
    return SimpleNamespace(run=run, event=event, session=session, connection=connection, release=str(release), ready=data['ready'],
                           company=company, unreleased=data['keys'][2], approved=approved, second=second, other=other, newer='segment-newer-' + token)


def titles(result, group='reported'):
    return [item['title'] for source in result['sources'].values() for item in source[group]]


def feed_of(result):
    """The smallest composition, enough to put exported events through the public allowlist."""
    return {'schema_version': 1, 'release_id': result['release_id'], 'as_of': NOW.isoformat(), 'window_days': 60, 'paused': False,
            **{group: [item for source in result['sources'].values() for item in source[group]] for group in ('reported', 'observations')}}


def test_export_holds_only_public_fields_and_no_stored_text(world):
    company = world.company
    row = world.event('台積電擴產', [THERMAL, (company, 'mention'), (company, 'direct'), ('theme-liquid-cooling', 'direct'),
                                     ('segment-pcb', 'background')])
    result = world.run()
    text_form = json.dumps(result, ensure_ascii=False)
    assert SECRET_BODY not in text_form and SECRET_EVIDENCE not in text_form and '403' not in text_form
    item, = result['sources'][world.approved]['reported']
    # Statistical background is left out, and a company that is both subject and mention appears once, as the subject.
    assert item == {'title': '台積電擴產', 'url': row['url'], 'source_name': '研究版本的來源名稱', 'source_nature': 'report',
                    'published_at': '2026-12-24T08:00:00+00:00', 'published_precision': 'minute', 'date_semantics': 'publication',
                    'links': [{'id': 'segment-thermal', 'kind': 'segment', 'name': '散熱', 'relevance': 'direct'},
                              {'id': 'theme-liquid-cooling', 'kind': 'theme', 'name': '液冷', 'relevance': 'direct'},
                              {'id': company, 'kind': 'company', 'name': '測試公司', 'relevance': 'direct'}]}
    assert feed_findings(feed_of(result), NOW) == []


def test_only_dated_recent_direct_non_routine_events_are_included(world):
    world.event('收錄')
    world.event('申報日期', at=None, reported_at=NOW - timedelta(days=2), precision='unknown', semantics='report_date')
    world.event('邊界內', at=NOW - timedelta(days=60))
    world.event('例行', routine=True)
    world.event('草稿', lifecycle='candidate')
    world.event('日期不明', at=None, precision='unknown', semantics='unknown')
    world.event('太舊', at=NOW - timedelta(days=60, minutes=1))
    world.event('未來', at=NOW + timedelta(minutes=1))
    world.event('只有背景', [('segment-thermal', 'background')])
    world.event('只有公司', [(world.company, 'direct')])
    world.event('只有提及環節', [('segment-thermal', 'mention')])
    world.event('沒有分類', [])
    result = world.run()
    assert titles(result) == ['收錄', '申報日期', '邊界內']
    reported = result['sources'][world.approved]['reported'][1]
    assert (reported['published_at'], reported['date_semantics']) == ('2026-12-23T08:00:00+00:00', 'report_date')


def test_entities_outside_the_public_release_are_not_output(world):
    world.event('新環節與新公司', [THERMAL, (world.newer, 'direct'), (world.unreleased, 'mention')])
    world.event('只對應新環節', [(world.newer, 'direct')])
    result = world.run()
    assert titles(result) == ['新環節與新公司']
    assert [link['id'] for link in result['sources'][world.approved]['reported'][0]['links']] == ['segment-thermal']


def test_any_rumor_link_keeps_the_event_out_of_the_reports(world):
    world.event('傳聞', nature='rumor')
    # Published only in another release: not output here, yet it still decides that the event is a rumor.
    world.event('部分傳聞', [('segment-thermal', 'direct', 'report'), ('segment-power', 'direct', 'rumor')])
    world.event('官方', nature='official')
    result = world.run()
    assert titles(result) == ['官方'] and sorted(titles(result, 'observations')) == ['傳聞', '部分傳聞']
    assert {item['source_nature'] for item in result['sources'][world.approved]['observations']} == {'rumor'}
    assert result['sources'][world.approved]['reported'][0]['source_nature'] == 'official'


def test_unapproved_sources_are_only_counted(world):
    world.event('核准')
    world.event('未核准甲', source=world.other)
    world.event('未核准乙', source=world.other)
    world.event('未核准例行', source=world.other, routine=True)
    result = world.run()
    assert titles(result) == ['核准'] and set(result['sources']) == {world.approved, world.second}
    assert result['skipped'][world.other] == 2 and '未核准' not in json.dumps(result, ensure_ascii=False)
    counts = summary(result)
    assert (counts['reported'], counts['observations']) == (1, 0) and counts['skipped'][world.other] == 2


def test_update_time_is_the_successful_fetch_not_the_attempt(world):
    sources = world.run()['sources']
    # Both sources were last attempted at NOW and failed; readers must see when content was really fetched.
    assert sources[world.approved]['last_success'] == '2026-12-25T05:00:00+00:00'
    assert sources[world.second]['last_success'] == '2026-12-25T07:00:00+00:00'
    assert sources[world.second]['name'] == '執行中的名稱'


def test_query_count_does_not_grow_with_events(world):
    counted = []
    sqlalchemy_event.listen(world.connection, 'before_cursor_execute', lambda *args: counted.append(args[2]))
    world.event('一則')
    counted.clear()
    world.run()
    single = len(counted)
    for index in range(30):
        world.event(f'多則 {index}', [THERMAL, ('segment-pcb', 'direct')])
    counted.clear()
    assert len(titles(world.run())) == 31
    assert len(counted) == single
    assert not any('body' in statement or 'e.raw' in statement or 'evidence' in statement for statement in counted)


def test_export_uses_the_given_release_and_keeps_the_previous_file_on_failure(world, tmp_path):
    world.event('收錄')
    listed = tmp_path / 'sources.yaml'
    listed.write_text(yaml.safe_dump({'approved': [{'id': world.approved, 'terms_url': 'https://example.org/terms',
                                                    'checked_at': '2026-12-25', 'basis': '測試'}]}), encoding='utf-8')
    result = export(tmp_path / 'events', world.release, session=world.session, sources=listed, now=NOW)
    written = tmp_path / 'events/export.json'
    assert json.loads(written.read_text(encoding='utf-8')) == result and result['release_id'] == world.release
    before = written.read_bytes()
    with pytest.raises(PublicEventsError, match='找不到這個已發布研究版本'):
        export(tmp_path / 'events', world.ready, session=world.session, sources=listed, now=NOW)
    assert written.read_bytes() == before and [path.name for path in written.parent.iterdir()] == ['export.json']
