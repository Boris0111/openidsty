"""Public event file: approved sources, the only definition of its format, and the export from the database.

The host composes and checks /feed/events.json with scripts/public_site.py, whose Python has the standard library
only. Keep every third-party and database import inside the functions that need it.
Run inside the API container: python -m app.public_events --release-id <id> --out /export
"""
import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

SCHEMA_VERSION = 1
WINDOW_DAYS = 60
TITLE_LIMIT = 200
FEED_PATH = 'feed/events.json'
EXPORT_NAME = 'export.json'
GROUPS = ('reported', 'observations')
FEED_KEYS = {'schema_version', 'release_id', 'as_of', 'window_days', 'paused', *GROUPS}
EVENT_KEYS = {'title', 'url', 'source_name', 'source_nature', 'published_at', 'published_precision', 'date_semantics', 'links'}
LINK_KEYS = {'id', 'kind', 'name', 'relevance'}
NATURES = {'reported': ('official', 'report'), 'observations': ('rumor',)}
PRECISIONS = ('minute', 'day', 'unknown')
SEMANTICS = ('publication', 'report_date', 'activity_date', 'unknown')
KINDS = ('segment', 'theme', 'company')
RELEVANCES = ('direct', 'mention')
RELEASE_ID = re.compile(r'[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}')
SOURCE_FIELDS = {'approved': {'id', 'terms_url', 'checked_at', 'basis'}, 'pending': {'id', 'reason'}}


class PublicEventsError(RuntimeError):
    pass


def load_sources(path=None):
    """The reviewed approvals and the sources held back; an incomplete or repeated entry fails the export."""
    import yaml
    from .config import DATA_DIR
    path = Path(path or DATA_DIR / 'public-event-sources.yaml')
    listed = yaml.safe_load(path.read_text(encoding='utf-8')) or {}
    errors, seen = [], set()
    for group, required in SOURCE_FIELDS.items():
        for index, entry in enumerate(listed.get(group) or []):
            where = f'{group}[{index}] {entry.get("id", "")}'.rstrip()
            missing = sorted(key for key in required if not str(entry.get(key) or '').strip())
            if missing:
                errors.append(f'{where}: 缺少 {", ".join(missing)}')
            if entry.get('id') in seen:
                errors.append(f'{where}: 重複的來源 ID')
            seen.add(entry.get('id'))
            if group == 'approved' and not str(entry.get('terms_url') or '').startswith('https://'):
                errors.append(f'{where}: terms_url 必須是 https 網址')
            if group == 'approved' and not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(entry.get('checked_at') or '')):
                errors.append(f'{where}: checked_at 必須是 YYYY-MM-DD')
    if not listed.get('approved'):
        errors.append('approved: 沒有任何核准來源')
    if errors:
        raise PublicEventsError('來源核准清單有誤：\n' + '\n'.join(errors))
    return listed


def parse_time(value):
    """A timezone-aware ISO time, or None; the browser and the window check both need an unambiguous instant."""
    try:
        parsed = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return None
    return parsed if parsed.tzinfo else None


def public_title(value):
    """One line, at most TITLE_LIMIT characters; a longer value means the source page changed, not a real headline."""
    title = ' '.join(str(value or '').split())
    return title if len(title) <= TITLE_LIMIT else title[:TITLE_LIMIT - 1] + '…'


def window_start(now):
    return now - timedelta(days=WINDOW_DAYS)


def feed_findings(feed, now=None):
    """Every way a feed departs from the public format; empty means it may be published."""
    now = now or datetime.now(timezone.utc)
    findings = []

    def keys(value, allowed, where):
        if not isinstance(value, dict):
            findings.append(f'{where}: 必須是物件')
            return False
        findings.extend(f'{where}: 未允許的欄位 {key}' for key in sorted(set(value) - allowed))
        findings.extend(f'{where}: 缺少欄位 {key}' for key in sorted(allowed - set(value)))
        return set(value) == allowed

    def text(value, where, limit=None):
        if not isinstance(value, str) or not value.strip():
            findings.append(f'{where}: 必須是非空文字')
        elif limit and len(value) > limit:
            findings.append(f'{where}: 超過 {limit} 字')

    def one_of(value, allowed, where):
        # A bool equals 0 or 1 and an unhashable value would raise, so compare strings only.
        if not isinstance(value, str) or value not in allowed:
            findings.append(f'{where}: 不允許的值 {value!r}')

    def link(value, where):
        if not keys(value, LINK_KEYS, where):
            return
        one_of(value['kind'], KINDS, f'{where}.kind')
        one_of(value['relevance'], RELEVANCES, f'{where}.relevance')
        text(value['name'], f'{where}.name')
        if not isinstance(value['id'], str) or not re.fullmatch(f'{value["kind"]}-' + r'[A-Za-z0-9._:-]+', value['id']):
            findings.append(f'{where}.id: 與 kind 不符 {value["id"]!r}')

    def event(value, group, where):
        if not keys(value, EVENT_KEYS, where):
            return
        text(value['title'], f'{where}.title', TITLE_LIMIT)
        text(value['source_name'], f'{where}.source_name')
        if not isinstance(value['url'], str) or not re.fullmatch(r'https://[^\s/]+\S*', value['url']):
            findings.append(f'{where}.url: 必須是 https 網址')
        one_of(value['source_nature'], NATURES[group], f'{where}.source_nature')
        one_of(value['published_precision'], PRECISIONS, f'{where}.published_precision')
        one_of(value['date_semantics'], SEMANTICS, f'{where}.date_semantics')
        published = parse_time(value['published_at'])
        if not published:
            findings.append(f'{where}.published_at: 必須是含時區的時間')
        elif not window_start(now) <= published <= now:
            findings.append(f'{where}.published_at: 不在最近 {WINDOW_DAYS} 天內')
        if not isinstance(value['links'], list):
            findings.append(f'{where}.links: 必須是清單')
            return
        before = len(findings)
        for index, item in enumerate(value['links']):
            link(item, f'{where}.links[{index}]')
        if len(findings) == before:
            identifiers = [item['id'] for item in value['links']]
            if len(set(identifiers)) != len(identifiers):
                findings.append(f'{where}.links: 重複的分類')
            if not any(item['relevance'] == 'direct' and item['kind'] != 'company' for item in value['links']):
                findings.append(f'{where}.links: 沒有直接對應的環節或題材')

    if not keys(feed, FEED_KEYS, 'feed'):
        return findings
    if type(feed['schema_version']) is not int or feed['schema_version'] != SCHEMA_VERSION:
        findings.append(f'feed.schema_version: 必須是 {SCHEMA_VERSION}')
    if type(feed['window_days']) is not int or feed['window_days'] != WINDOW_DAYS:
        findings.append(f'feed.window_days: 必須是 {WINDOW_DAYS}')
    if not isinstance(feed['release_id'], str) or not RELEASE_ID.fullmatch(feed['release_id']):
        findings.append('feed.release_id: 不是研究版本 ID')
    if type(feed['paused']) is not bool:
        findings.append('feed.paused: 必須是 true 或 false')
    # Only a paused file may lack the time: it can be written when no export has ever succeeded.
    if not parse_time(feed['as_of']) and not (feed['paused'] is True and feed['as_of'] is None):
        findings.append('feed.as_of: 必須是含時區的時間')
    urls = {}
    for group in GROUPS:
        if not isinstance(feed[group], list):
            findings.append(f'feed.{group}: 必須是清單')
            continue
        if feed['paused'] is True and feed[group]:
            findings.append(f'feed.{group}: 暫停提供時不得有事件')
        for index, item in enumerate(feed[group]):
            event(item, group, f'{group}[{index}]')
        urls[group] = {item['url'] for item in feed[group] if isinstance(item, dict) and isinstance(item.get('url'), str)}
    findings.extend(f'兩組重複收錄同一則：{url}' for url in sorted(urls.get('reported', set()) & urls.get('observations', set())))
    return findings


def collect(session, release_id, approved, now=None):
    """Approved, dated, non-routine events of the window, grouped by source; never selects the stored text."""
    from sqlalchemy import text
    from .research_http import ResearchError
    from .research_v2 import require_release
    try:
        release = str(require_release(session, release_id)['release_id'])
    except ResearchError as error:
        raise PublicEventsError(f'研究版本 {release_id} 不能用於公開事件：{error.message}') from None
    now = now or datetime.now(timezone.utc)
    params = {'release': release, 'approved': sorted(approved), 'since': window_start(now), 'now': now}
    # Released segments and themes only: an event whose sole direct link is newer research has nowhere to point.
    eligible = '''e.lifecycle='published' AND NOT e.routine
        AND COALESCE(e.published_at,e.reported_at) BETWEEN :since AND :now
        AND EXISTS(SELECT 1 FROM research.event_entity_links l JOIN research.entity_snapshots s
            ON s.release_id=:release AND s.entity_id=l.entity_id
            WHERE l.event_id=e.id AND l.relevance='direct' AND s.kind IN ('segment','theme'))'''
    sources = {row['id']: {'name': row['name'], 'last_success': utc(row['last_success']), **{group: [] for group in GROUPS}}
               for row in session.execute(text('''SELECT s.id,COALESCE(rs.name,s.name) AS name,s.last_success FROM public.sources s
                   LEFT JOIN research.release_sources rs ON rs.release_id=:release AND rs.source_id=s.id
                   WHERE s.id=ANY(CAST(:approved AS text[])) ORDER BY s.id'''), params).mappings()}
    rows = session.execute(text(f'''SELECT e.id,e.source_id,e.title,e.url,COALESCE(e.published_at,e.reported_at) AS published_at,
        e.published_precision,e.date_semantics FROM public.events e
        WHERE e.source_id=ANY(CAST(:approved AS text[])) AND {eligible}
        ORDER BY COALESCE(e.published_at,e.reported_at) DESC,e.id DESC'''), params).mappings().all()
    # LEFT JOIN keeps links to entities only other releases have: not shown, but they still decide whether it is a rumor.
    links = session.execute(text(f'''SELECT l.event_id,l.entity_id,l.relevance,l.source_nature,s.kind,s.name
        FROM research.event_entity_links l JOIN public.events e ON e.id=l.event_id
        LEFT JOIN research.entity_snapshots s ON s.release_id=:release AND s.entity_id=l.entity_id
        WHERE e.source_id=ANY(CAST(:approved AS text[])) AND {eligible}
        ORDER BY l.event_id,l.relevance,l.entity_id'''), params).mappings().all()
    skipped = {row['source_id']: row['count'] for row in session.execute(text(f'''SELECT e.source_id,count(*) AS count FROM public.events e
        WHERE NOT e.source_id=ANY(CAST(:approved AS text[])) AND {eligible} GROUP BY e.source_id ORDER BY e.source_id'''), params).mappings()}
    natures, public_links = {}, {}
    for row in links:
        natures.setdefault(row['event_id'], set()).add(row['source_nature'])
        if row['kind'] in KINDS and row['relevance'] in RELEVANCES:
            # Ordered by relevance, so an entity that is both the subject and mentioned keeps `direct`.
            public_links.setdefault(row['event_id'], {}).setdefault(row['entity_id'], {
                'id': row['entity_id'], 'kind': row['kind'], 'name': row['name'], 'relevance': row['relevance']})
    order = {kind: index for index, kind in enumerate(KINDS)}
    for row in rows:
        nature = next(value for value in ('rumor', 'official', 'report') if value in natures[row['id']])
        source = sources[row['source_id']]
        source['observations' if nature == 'rumor' else 'reported'].append({
            'title': public_title(row['title']), 'url': row['url'], 'source_name': source['name'], 'source_nature': nature,
            'published_at': utc(row['published_at']), 'published_precision': row['published_precision'],
            'date_semantics': row['date_semantics'],
            'links': sorted(public_links[row['id']].values(), key=lambda item: (item['relevance'], order[item['kind']], item['id']))})
    return {'schema_version': SCHEMA_VERSION, 'release_id': release, 'exported_at': utc(now), 'window_days': WINDOW_DAYS,
            'sources': sources, 'skipped': skipped}


def utc(value):
    return value.astimezone(timezone.utc).isoformat(timespec='seconds') if value else None


def export(out, release_id, session=None, sources=None, now=None):
    """Write <out>/export.json, the host's input; a failed export leaves the previous one in place."""
    approved = [entry['id'] for entry in load_sources(sources)['approved']]
    if session is None:
        from .public_snapshot import reader_session
        with reader_session() as own:
            result = collect(own, release_id, approved, now)
    else:
        result = collect(session, release_id, approved, now)
    folder = Path(out)
    folder.mkdir(parents=True, exist_ok=True)
    partial = folder / f'.{EXPORT_NAME}.partial'
    partial.write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':')), encoding='utf-8', newline='\n')
    partial.replace(folder / EXPORT_NAME)
    return result


def summary(result):
    counts = {group: sum(len(source[group]) for source in result['sources'].values()) for group in GROUPS}
    return {'release_id': result['release_id'], 'exported_at': result['exported_at'], **counts, 'skipped': result['skipped']}


def main():
    parser = argparse.ArgumentParser(description='Export recent events of approved sources for the public site.')
    parser.add_argument('--out', required=True)
    parser.add_argument('--release-id', required=True, help='the release the public site shows, not necessarily the current one')
    args = parser.parse_args()
    if not RELEASE_ID.fullmatch(args.release_id):
        parser.error('--release-id must be a full research release ID')
    try:
        result = export(args.out, args.release_id)
    except PublicEventsError as error:
        print(error, file=sys.stderr)
        raise SystemExit(1)
    print(json.dumps(summary(result), ensure_ascii=False))


if __name__ == '__main__':
    main()
