"""Offline contracts of the public event file: the approved source list and the format allowlist."""
import copy
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import re
import pytest
import yaml
from app.public_events import (EVENT_KEYS, FEED_KEYS, LINK_KEYS, PublicEventsError, feed_findings, load_sources, public_title)
from app.registry import canonical_sources

NOW = datetime(2026, 12, 25, 8, tzinfo=timezone.utc)
APPROVED = {'technews-semiconductor', 'technews-components', 'technews-server', 'technews-energy', 'semiengineering'}


def event(**changes):
    return {'title': '合成報導', 'url': 'https://example.org/a', 'source_name': '合成媒體', 'source_nature': 'report',
            'published_at': '2026-12-24T03:00:00+00:00', 'published_precision': 'minute', 'date_semantics': 'publication',
            'links': [{'id': 'segment-thermal', 'kind': 'segment', 'name': '散熱', 'relevance': 'direct'},
                      {'id': 'company-tw-3017', 'kind': 'company', 'name': '奇鋐', 'relevance': 'mention'}], **changes}


def feed(**changes):
    return {'schema_version': 1, 'release_id': '00000000-0000-4000-8000-000000000001', 'as_of': '2026-12-25T01:00:00+00:00',
            'window_days': 60, 'paused': False, 'reported': [event()],
            'observations': [event(url='https://example.org/b', source_nature='rumor')], **changes}


def source_file(tmp_path, change=None):
    data = {'approved': [{'id': 'a', 'terms_url': 'https://example.org/terms', 'checked_at': '2026-12-25', 'basis': '依據'}],
            'pending': [{'id': 'b', 'reason': '原因'}]}
    if change:
        change(data)
    path = tmp_path / 'sources.yaml'
    path.write_text(yaml.safe_dump(data, allow_unicode=True), encoding='utf-8')
    return path


def test_repository_sources_are_registered_and_complete():
    listed = load_sources()
    registered = {entry['id'] for entry in canonical_sources()}
    assert {entry['id'] for entry in listed['approved']} == APPROVED
    assert {entry['id'] for entry in listed['pending']} == {'twse-announcements', 'tpex-announcements', 'sec-submissions', 'tpca-news'}
    assert {entry['id'] for group in ('approved', 'pending') for entry in listed[group]} <= registered


@pytest.mark.parametrize('change,expected', [
    *[(lambda d, key=key: d['approved'][0].pop(key), f'缺少 {key}') for key in ('id', 'terms_url', 'checked_at', 'basis')],
    (lambda d: d['pending'][0].pop('reason'), '缺少 reason'),
    (lambda d: d['approved'][0].update(basis='  '), '缺少 basis'),
    (lambda d: d['approved'].append(dict(d['approved'][0])), '重複的來源 ID'),
    (lambda d: d['pending'].append({'id': 'a', 'reason': '兩邊都有'}), '重複的來源 ID'),
    (lambda d: d['approved'][0].update(terms_url='http://example.org'), 'https'),
    (lambda d: d['approved'][0].update(checked_at='去年'), 'YYYY-MM-DD'),
    (lambda d: d.update(approved=[]), '沒有任何核准來源'),
])
def test_incomplete_or_repeated_source_fails(tmp_path, change, expected):
    assert load_sources(source_file(tmp_path))['approved'][0]['id'] == 'a'
    with pytest.raises(PublicEventsError, match=expected):
        load_sources(source_file(tmp_path, change))


def test_valid_feed_passes():
    assert feed_findings(feed(), NOW) == []
    assert feed_findings(feed(paused=True, reported=[], observations=[], as_of=None), NOW) == []


def paths(value, where=()):
    """Every object in the feed, so no level can be left out of the key checks."""
    if isinstance(value, dict):
        yield where
        for key, item in value.items():
            yield from paths(item, (*where, key))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from paths(item, (*where, index))


def at(value, where):
    for key in where:
        value = value[key]
    return value


@pytest.mark.parametrize('where', list(paths(feed())))
def test_extra_or_missing_key_fails_at_every_level(where):
    extra = feed()
    at(extra, where)['excerpt'] = '不該公開的內文'
    findings = feed_findings(extra, NOW)
    assert len(findings) == 1 and '未允許的欄位 excerpt' in findings[0] and '不該公開的內文' not in findings[0]
    for key in at(feed(), where):
        missing = feed()
        del at(missing, where)[key]
        assert any(f'缺少欄位 {key}' in finding for finding in feed_findings(missing, NOW)), key


def change(where, value):
    payload = feed()
    at(payload, where[:-1])[where[-1]] = value
    return payload


FIRST = ('reported', 0)
RUMOR = ('observations', 0)


@pytest.mark.parametrize('where,value,expected', [
    ((*FIRST, 'source_nature'), 'rumor', 'reported[0].source_nature'),
    ((*RUMOR, 'source_nature'), 'report', 'observations[0].source_nature'),
    ((*FIRST, 'source_nature'), 'blog', 'source_nature'),
    ((*FIRST, 'published_precision'), 'second', 'published_precision'),
    ((*FIRST, 'date_semantics'), 'guess', 'date_semantics'),
    ((*FIRST, 'url'), 'http://example.org/a', 'https'),
    ((*FIRST, 'url'), 'javascript:alert(1)', 'https'),
    ((*FIRST, 'url'), 'https://', 'https'),
    ((*FIRST, 'url'), None, 'https'),
    ((*FIRST, 'url'), 'https://example.org/b', '兩組重複收錄'),
    ((*FIRST, 'title'), '長' * 201, '超過 200 字'),
    ((*FIRST, 'title'), ' ', '非空文字'),
    ((*FIRST, 'source_name'), {'secret': 1}, '非空文字'),
    ((*FIRST, 'published_at'), None, 'published_at'),
    ((*FIRST, 'published_at'), '2026-12-24T03:00:00', '含時區'),
    ((*FIRST, 'published_at'), (NOW + timedelta(minutes=1)).isoformat(), '最近 60 天'),
    ((*FIRST, 'published_at'), (NOW - timedelta(days=61)).isoformat(), '最近 60 天'),
    ((*FIRST, 'links'), None, '必須是清單'),
    ((*FIRST, 'links'), [], '沒有直接對應'),
    ((*FIRST, 'links'), ['segment-thermal'], '必須是物件'),
    ((*FIRST, 'links', 0, 'kind'), 'product', 'kind'),
    ((*FIRST, 'links', 0, 'relevance'), 'background', 'relevance'),
    ((*FIRST, 'links', 0, 'relevance'), 'mention', '沒有直接對應'),
    ((*FIRST, 'links', 0, 'id'), 'theme-thermal', '與 kind 不符'),
    ((*FIRST, 'links', 0, 'id'), 'segment-../../admin', '與 kind 不符'),
    ((*FIRST, 'links', 0, 'name'), '', '非空文字'),
    (('reported',), {}, '必須是清單'),
    (('reported',), ['event'], '必須是物件'),
    (('paused',), 'no', 'paused'),
    (('paused',), True, '暫停提供時不得有事件'),
    (('as_of',), None, 'as_of'),
    (('schema_version',), True, 'schema_version'),
    (('window_days',), 90, 'window_days'),
    (('release_id',), '../secret', 'release_id'),
])
def test_wrong_value_fails(where, value, expected):
    findings = feed_findings(change(where, value), NOW)
    assert any(expected in finding for finding in findings), findings


def test_repeated_link_fails():
    payload = feed()
    payload['reported'][0]['links'].append(copy.deepcopy(payload['reported'][0]['links'][0]))
    assert feed_findings(payload, NOW) == ['reported[0].links: 重複的分類']


def test_not_an_object_fails():
    assert feed_findings([], NOW) == ['feed: 必須是物件']


def test_long_title_is_cut_to_one_line_within_the_limit():
    assert public_title('  HBM4\n量產  時程 ') == 'HBM4 量產 時程'
    assert public_title('長' * 200) == '長' * 200
    cut = public_title('長' * 201)
    assert len(cut) == 200 and cut.endswith('…')
    assert feed_findings(change((*FIRST, 'title'), cut), NOW) == []


def test_public_keys_hold_no_text_or_runtime_field():
    # The names of private fields next to these; adding one to the allowlist must be a reviewed decision.
    private = {'body', 'excerpt', 'raw', 'evidence', 'basis', 'id', 'source_id', 'external_id', 'feeds', 'error', 'status',
               'last_attempt', 'last_success', 'fetched_at', 'ticker', 'kind', 'routine'}
    assert not private & (FEED_KEYS | EVENT_KEYS)
    assert LINK_KEYS == {'id', 'kind', 'name', 'relevance'}


def test_the_frontend_fixture_follows_the_public_format():
    folder = Path(__file__).resolve().parents[2] / 'frontend/tests/static'
    fixture = json.loads((folder / 'feed/events.json').read_text(encoding='utf-8'))
    assert feed_findings(fixture, datetime.fromisoformat(fixture['as_of'])) == []
    events = fixture['reported'] + fixture['observations']
    assert min(len(fixture['reported']), len(fixture['observations'])) > 30
    assert {item['published_precision'] for item in events} == {'minute', 'day', 'unknown'}
    assert {item['source_nature'] for item in events} == {'official', 'report', 'rumor'}
    assert any(link['relevance'] == 'mention' for item in events for link in item['links'])
    # Links must open: the synthetic snapshot is the release this fixture claims.
    snapshot = (folder / 'fixture-snapshot.ts').read_text(encoding='utf-8')
    assert f"RELEASE='{fixture['release_id']}'" in snapshot
    assert all(f"row('{link['id']}','{link['name']}'" in snapshot for item in events for link in item['links'])


def test_documented_fields_match_the_allowlist():
    document = (Path(__file__).resolve().parents[2] / 'docs/public-snapshot.md').read_text(encoding='utf-8')
    rows = re.findall(r'^\| (檔案|事件|分類) \| `(\w+)` \|', document, re.M)
    assert len(rows) == len(set(rows))
    assert {level: {key for name, key in rows if name == level} for level in ('檔案', '事件', '分類')} == {
        '檔案': FEED_KEYS, '事件': EVENT_KEYS, '分類': LINK_KEYS}
