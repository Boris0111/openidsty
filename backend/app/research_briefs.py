"""Project independently verified research highlights and official company disclosures."""
from collections import defaultdict
from datetime import date, datetime, time, timedelta
import hashlib
import json
import re
from urllib.parse import urlencode, urlsplit
from uuid import UUID
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
import yaml

from .research_db import get_research_session
from .research_v2 import envelope, require_release
from .config import DATA_DIR
from .research_brief_policy import DISCLOSURES, MONITORED_RESEARCH, RESEARCH_SOURCES, highlight_matches, make_highlight

router = APIRouter(prefix='/api/v2', tags=['research-briefs'])
TAIPEI = ZoneInfo('Asia/Taipei')
SOURCES = DISCLOSURES
COVERAGE_SOURCES = {**SOURCES, **{source: RESEARCH_SOURCES[source][0] for source in MONITORED_RESEARCH}}
SEC_FORMS = {'8-K', '8-K/A', '6-K', '6-K/A'}
MAX_ITEMS = 10000


def fingerprint(value):
    encoded = json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode('utf-8')
    return hashlib.sha256(encoded).hexdigest()


def official_item(row):
    raw = row['raw']
    source = row['source_id']
    published = row['published_at'].astimezone(TAIPEI)
    title = ' '.join(row['title'].split())[:450]
    company_id = row['entity_id']
    if source == 'sec-submissions':
        form = raw.get('form')
        accession = row['external_id']
        if form not in SEC_FORMS or not re.fullmatch(r'\d{10}-\d{2}-\d{6}', accession):
            return None
        url = urlsplit(row['url'])
        match = re.fullmatch(r'/Archives/edgar/data/(\d+)/'+accession.replace('-', '')+r'/[A-Za-z0-9._-]+', url.path)
        if url.scheme != 'https' or url.netloc != 'www.sec.gov' or not match or url.query or url.fragment:
            return None
        if not any(
            source_id.get('provider') == 'sec-cik'
            and str(source_id.get('value', '')).lstrip('0') == match.group(1)
            for source_id in row['source_identifiers']
        ):
            return None
        url = row['url']
        locator = f'{form} · accession {accession}'
        day = published.date()
        identity = (source, accession)
        summary = f'{row["name"]} 提交 {form} 申報。'
    else:
        issuer = str(raw.get('公司代號', '')).strip()
        day_stamp = str(raw.get('發言日期', '')).strip()
        clock = str(raw.get('發言時間', '')).strip().zfill(6)
        subject = ' '.join(str(raw.get('主旨') or '').split())
        if not re.fullmatch(r'[0-9A-Z]{4,6}', issuer) or not re.fullmatch(r'\d{7}', day_stamp) or not re.fullmatch(r'\d{6}', clock) or not subject:
            return None
        if issuer != str(row['ticker']).split('.')[0] or clock != published.strftime('%H%M%S'):
            return None
        day = published.date()
        roc_year = day.year - 1911
        if day_stamp != f'{roc_year:03d}{day.month:02d}{day.day:02d}':
            return None
        params = urlencode({'TYPEK':'all','co_id':issuer,'encodeURIComponent':'1','firstin':'1',
                            'inpuType':'co_id','off':'1','step':'1','year':roc_year})
        url = 'https://mops.twse.com.tw/mops/web/t05st01?' + params
        locator = f'{issuer} · {published:%Y-%m-%d %H:%M:%S} · {subject[:250]}'
        identity = (source, issuer, day_stamp, clock, subject)
        summary = f'{row["name"]} 公告重大訊息。'
    segments = sorted({role['segment-id'] for role in row['roles'] if 'segment-id' in role})
    item = {'id': fingerprint(identity)[:24], 'date': day.isoformat(), 'company_id': company_id,
            'company': row['name'], 'kind': row['kind'], 'title': title, 'summary': summary,
            'source': source, 'url': url, 'locator': locator, 'segments': segments}
    return item, fingerprint([item, row['external_id']])


def project_rows(rows):
    groups = defaultdict(dict)
    withheld = {source: 0 for source in SOURCES}
    for row in rows:
        projected = official_item(row)
        if projected is None:
            withheld[row['source_id']] += 1
            continue
        item, version = projected
        groups[item['id']][version] = item
    items = []
    for entries in groups.values():
        if len(entries) == 1:
            items.append(next(iter(entries.values())))
        else:
            withheld[next(iter(entries.values()))['source']] += len(entries)
    items.sort(key=lambda item: (item['date'], item['company_id'], item['id']), reverse=True)
    return items, withheld


def research_items(session, start, end):
    rows = session.execute(text("""
        SELECT source_id,url,raw->'research_brief' AS item
        FROM public.events
        WHERE lifecycle='published' AND published_at>=:earliest AND published_at<:latest
          AND source_id=ANY(CAST(:sources AS text[])) AND raw->'research_brief' IS NOT NULL
        ORDER BY published_at DESC,id DESC LIMIT 501
    """), {'earliest': datetime.combine(start,time.min,TAIPEI)-timedelta(days=1),
            'latest': datetime.combine(end,time.min,TAIPEI), 'sources':list(MONITORED_RESEARCH)}).mappings().all()
    withheld = {source: 0 for source in MONITORED_RESEARCH}
    items = {}
    for row in rows[:500]:
        item = row['item']
        if (not isinstance(item,dict) or item.get('source')!=row['source_id'] or item.get('url')!=row['url']
                or not highlight_matches(item)):
            withheld[row['source_id']] += 1
            continue
        if start.isoformat() <= item['date'] < end.isoformat():
            items.setdefault(item['id'],item)

    editorial = DATA_DIR/'research-brief-editorial.yaml'
    if editorial.is_file():
        for row in yaml.safe_load(editorial.read_text(encoding='utf-8')):
            row = dict(row)
            item = make_highlight(row.pop('source'),row.pop('date'),row.pop('url'),row)
            if start.isoformat() <= item['date'] < end.isoformat():
                items[item['id']] = item
    return list(items.values()), withheld, len(rows)>500


@router.get('/research-briefs')
def brief_rows(release_id: UUID | None = None, days: int = Query(7, ge=1, le=90),
               session=Depends(get_research_session)):
    release = require_release(session, release_id)
    lookback = datetime.now(TAIPEI).date()
    start = lookback - timedelta(days=days)
    rows = session.execute(text("""
        SELECT e.source_id,e.external_id,e.ticker,e.title,e.kind,e.url,e.raw,e.published_at,
               s.entity_id,s.name,coalesce(s.data->'roles','[]') AS roles,
               coalesce(s.data->'source-identifiers','[]') AS source_identifiers
        FROM public.events e
        JOIN research.event_entity_links l ON l.event_id=e.id
          AND l.relevance='direct' AND l.source_nature='official'
        JOIN research.entity_snapshots s ON s.release_id=:release AND s.entity_id=l.entity_id AND s.kind='company'
        WHERE e.published_at >= :start AND e.published_at < :end AND e.lifecycle='published'
          AND ((e.source_id IN ('twse-announcements','tpex-announcements') AND e.kind='announcement')
            OR (e.source_id='sec-submissions' AND e.kind='filing'))
        ORDER BY e.published_at DESC,e.id DESC
        LIMIT :limit
    """), {'release':release['release_id'], 'start':datetime.combine(start,time.min,TAIPEI),
            'end':datetime.combine(lookback,time.min,TAIPEI), 'limit':MAX_ITEMS+1}).mappings().all()
    items, withheld = project_rows(rows[:MAX_ITEMS])
    highlights, brief_withheld, brief_truncated = research_items(session,start,lookback)
    withheld.update(brief_withheld)
    items = sorted([*items,*highlights],key=lambda item:(item['date'],item['id']),reverse=True)
    statistics = session.execute(text("""
        SELECT id,status,last_success FROM public.sources WHERE id=ANY(CAST(:sources AS text[]))
    """), {'sources':list(COVERAGE_SOURCES)}).mappings().all()
    statuses = {row['id']:row for row in statistics}
    coverage = []
    for source, name in COVERAGE_SOURCES.items():
        state = statuses.get(source)
        last = state['last_success'] if state else None
        status = state['status'] if state else None
        fresh = last is not None and datetime.now(TAIPEI)-last <= timedelta(hours=26 if source=='sec-submissions' else 3)
        coverage.append({'source':source,'name':name,'status':'observed' if fresh and status=='success' else 'gap',
                         'last_success':last.isoformat() if last else None,'withheld':withheld[source]})
    data = {'start':start.isoformat(),'through':(lookback-timedelta(days=1)).isoformat(),
            'coverage':coverage,'items':items,'truncated':len(rows)>MAX_ITEMS or brief_truncated}
    return envelope(release, {**data,'revision':fingerprint(data)})
