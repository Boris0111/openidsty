"""Published research reader contracts. All queries are release-scoped and bounded."""
import base64
import json
import re
import uuid
from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from .research_db import get_research_session
from .research_http import ResearchError
from .research_compile import digest

router = APIRouter(prefix='/api/v2', tags=['research-v2'])
COLLECTIONS = {'companies': 'company', 'products': 'product', 'themes': 'theme', 'concepts': 'concept',
               'research': 'research', 'applications': 'application', 'roles': 'role', 'segments': 'segment'}
CATALOG_KINDS = ['application', 'segment', 'role', 'theme', 'product', 'concept', 'research']


def require_release(session, release_id):
    if release_id is None:
        row = session.execute(text("SELECT r.*,h.generation,h.first_concept_release_id FROM research.release_head h JOIN research.research_releases r USING(release_id) WHERE r.status='published'")).mappings().first()
        if not row:
            raise ResearchError(503, 'research-unavailable', '新版研究尚未完成初始化。', True)
    else:
        row = session.execute(text("SELECT r.*, (SELECT first_concept_release_id FROM research.release_head WHERE singleton) AS first_concept_release_id FROM research.research_releases r WHERE r.release_id=:id AND r.status='published'"), {'id': release_id}).mappings().first()
        if not row:
            raise ResearchError(404, 'release-not-found', '找不到這個已發布研究版本。')
    if row['first_concept_release_id'] and row['reader_profile'] == 'legacy':
        raise ResearchError(410, 'release-retired', '這個固定版本已退場，請開啟新版研究。')
    return row


def reader_gaps(values):
    """Readers see each gap's reason; the four-way status is maintenance data."""
    return [gap['reason'] if isinstance(gap, dict) else gap for gap in values or []]


def envelope(release, data):
    return {'release_id': str(release['release_id']), 'schema_version': release['schema_version'], 'data': data}


def as_of(session):
    return session.execute(text('SELECT transaction_timestamp()')).scalar_one()


def entity(session, release, entity_id):
    row = session.execute(text('SELECT * FROM research.entity_snapshots WHERE release_id=:r AND entity_id=:id'),
                          {'r': release['release_id'], 'id': entity_id}).mappings().first()
    if not row:
        raise ResearchError(404, 'entity-not-found', '找不到這筆研究。')
    return row


def summary(row):
    return {'id': row['entity_id'], 'kind': row['kind'], 'name': row['name'],
            'summary': row['summary'], 'reviewed': row['reviewed']}


def cursor_value(cursor, release, collection, filters):
    if not cursor:
        return ''
    try:
        decoded = json.loads(base64.urlsafe_b64decode(cursor + '=' * (-len(cursor) % 4)))
        if (set(decoded) != {'release', 'collection', 'filter', 'last'} or
                not isinstance(decoded['last'], str) or not re.fullmatch('[a-z0-9-]{1,200}', decoded['last'])):
            raise ValueError()
        if (decoded['release'], decoded['collection'], decoded['filter']) != (str(release['release_id']), collection, digest(filters)):
            raise ResearchError(409, 'cursor-conflict', '分頁條件或研究版本已改變，請從第一頁重新讀取。')
        return decoded['last']
    except (ValueError, TypeError, KeyError, UnicodeError):
        raise ResearchError(422, 'invalid-cursor', '分頁識別格式不正確。') from None


def page(session, release, collection, kinds, limit, cursor, market=None, role=None, category=None):
    if market and market not in ('TW', 'US', 'KR', 'JP', 'HK', 'DE', 'NL'):
        raise ResearchError(422, 'invalid-market', '市場條件不正確。')
    for selected in (role, category):
        if selected:
            entity(session, release, selected)
    filters = {'market': market, 'role': role, 'category': category}
    last = cursor_value(cursor, release, collection, filters)
    parameters = {'r': release['release_id'], 'kinds': kinds, 'limit': limit + 1,
                  'last': last, **filters}
    rows = session.execute(text('''
        WITH RECURSIVE descendants(entity_id) AS (
          SELECT CAST(:category AS text)
          UNION SELECT t.child_id FROM research.taxonomy_links t
          JOIN descendants d ON t.parent_id=d.entity_id WHERE t.release_id=:r
        )
        SELECT s.entity_id,s.kind,s.name,s.summary,s.reviewed FROM research.entity_snapshots s
        WHERE s.release_id=:r AND s.kind=ANY(CAST(:kinds AS text[])) AND s.entity_id>:last
          AND (CAST(:market AS text) IS NULL OR EXISTS (
            SELECT 1 FROM research.listings l WHERE l.release_id=:r AND l.company_id=s.entity_id AND l.market=:market))
          AND (CAST(:role AS text) IS NULL OR EXISTS (
            SELECT 1 FROM research.company_offerings o WHERE o.release_id=:r AND o.company_id=s.entity_id AND o.role_id=:role)
            OR EXISTS (SELECT 1 FROM research.taxonomy_links t WHERE t.release_id=:r AND t.parent_id=:role AND t.child_id=s.entity_id)
            OR EXISTS (SELECT 1 FROM research.taxonomy_links t JOIN research.entity_snapshots p
              ON p.release_id=t.release_id AND p.entity_id=t.child_id AND p.kind='product'
              WHERE t.release_id=:r AND t.parent_id=:role
                AND p.data->'listed-companies' @> jsonb_build_array(jsonb_build_object('company',s.entity_id))))
          AND (CAST(:category AS text) IS NULL OR s.entity_id IN (SELECT entity_id FROM descendants)
            OR EXISTS (SELECT 1 FROM research.company_offerings o WHERE o.release_id=:r AND o.company_id=s.entity_id
              AND (o.product_id IN (SELECT entity_id FROM descendants) OR o.role_id IN (SELECT entity_id FROM descendants)))
            OR EXISTS (SELECT 1 FROM research.entity_snapshots p WHERE p.release_id=:r AND p.kind='product'
              AND p.entity_id IN (SELECT entity_id FROM descendants)
              AND p.data->'listed-companies' @> jsonb_build_array(jsonb_build_object('company',s.entity_id))))
        ORDER BY s.entity_id LIMIT :limit
    '''), parameters).mappings().all()
    more = len(rows) > limit
    rows = rows[:limit]
    next_cursor = None
    if more:
        value = {'release': str(release['release_id']), 'collection': collection, 'filter': digest(filters), 'last': rows[-1]['entity_id']}
        next_cursor = base64.urlsafe_b64encode(json.dumps(value).encode()).decode().rstrip('=')
    return {'items': [summary(row) for row in rows], 'next_cursor': next_cursor, 'has_more': more}


@router.get('/manifest')
def manifest(session=Depends(get_research_session)):
    release = require_release(session, None)
    return envelope(release, {'published_at': release['published_at'], 'generation': release['generation'], 'reader_profile': release['reader_profile']})


@router.get('/catalog')
def catalog(release_id: uuid.UUID | None = None, limit: int = Query(50, ge=1, le=100),
            cursor: str | None = Query(None, max_length=1024), session=Depends(get_research_session)):
    release = require_release(session, release_id)
    result = page(session, release, 'catalog', CATALOG_KINDS, limit, cursor)
    keys = [row['id'] for row in result['items']]
    links = session.execute(text('SELECT link_id,parent_id,child_id FROM research.taxonomy_links WHERE release_id=:r AND parent_id=ANY(CAST(:ids AS text[])) ORDER BY link_id LIMIT 401'), {'r': release['release_id'], 'ids': keys}).mappings().all()
    result['links'] = [dict(row) for row in links[:400]]
    result['links_truncated'] = len(links) > 400
    return envelope(release, result)


def asset_payload(session, release, ids):
    rows = session.execute(text('SELECT asset_id,sha256,metadata FROM research.release_assets WHERE release_id=:r AND asset_id=ANY(CAST(:ids AS text[])) ORDER BY asset_id'),
        {'r': release['release_id'], 'ids': list(ids)}).mappings().all()
    return [{'id': asset['asset_id'], 'url': '/api/v2/assets/' + asset['sha256'] + '?release_id=' + str(release['release_id']),
             'alt': asset['metadata']['alt'], 'attribution': asset['metadata']['attribution']} for asset in rows]


@router.get('/chains')
def chains(release_id: uuid.UUID | None = None, segment: str | None = Query(None, max_length=120, pattern='^segment-[a-z0-9-]+$'),
           session=Depends(get_research_session)):
    """Every application read as a supply chain: question, steps and the diagram concept, for the index and the map."""
    release = require_release(session, release_id)
    rows = session.execute(text('''SELECT a.entity_id,a.name,a.summary,a.data->>'question' AS question,a.data->'flow-steps' AS steps,
        COALESCE((SELECT json_agg(json_build_object('id',s.entity_id,'name',s.name) ORDER BY s.entity_id) FROM research.taxonomy_links t
            JOIN research.entity_snapshots s ON s.release_id=t.release_id AND s.entity_id=t.parent_id AND s.kind='segment'
            WHERE t.release_id=a.release_id AND t.child_id=a.entity_id),'[]') AS segments,
        (SELECT c.data->'diagram-assets' FROM research.taxonomy_links t JOIN research.entity_snapshots c
            ON c.release_id=t.release_id AND c.entity_id=t.child_id AND c.kind='concept'
            WHERE t.release_id=a.release_id AND t.parent_id=a.entity_id ORDER BY c.entity_id LIMIT 1) AS diagram
        FROM research.entity_snapshots a WHERE a.release_id=:r AND a.kind='application' ORDER BY a.entity_id LIMIT 200'''),
        {'r': release['release_id']}).mappings().all()
    if segment:
        rows = [row for row in rows if any(item['id'] == segment for item in row['segments'])]
    assets = {asset['id']: asset for asset in asset_payload(session, release, {key for row in rows for key in row['diagram'] or []})}
    items = []
    for row in rows:
        pictures = [assets[key] for key in row['diagram'] or [] if key in assets]
        items.append({'id': row['entity_id'], 'name': row['name'], 'summary': row['summary'], 'question': row['question'],
            'segments': row['segments'], 'steps': [step['label'] for step in row['steps'] or []], 'assets': pictures})
    return envelope(release, {'items': items})


@router.get('/atlas')
def atlas(release_id: uuid.UUID | None = None, session=Depends(get_research_session)):
    """The whole supply chain on one page: every application as a layer, its product entries and their companies.
    Search and filters run in the browser, so the public snapshot serves the same single response."""
    release = require_release(session, release_id)
    params = {'r': release['release_id']}
    rows = session.execute(text('''SELECT a.entity_id,a.name,a.summary,a.data->'atlas-order' AS position,a.data->>'atlas-name' AS layer_name,
        a.data->>'question' AS question,a.data->'flow-steps' AS steps,
        ARRAY(SELECT DISTINCT s.data->>'layer' FROM research.taxonomy_links t JOIN research.entity_snapshots s
            ON s.release_id=t.release_id AND s.entity_id=t.parent_id AND s.kind='segment'
            WHERE t.release_id=a.release_id AND t.child_id=a.entity_id) AS industries
        FROM research.entity_snapshots a WHERE a.release_id=:r AND a.kind='application' ORDER BY a.entity_id'''), params).mappings().all()
    # Releases published before layers existed keep ID order and the application's own name.
    rows = sorted(rows, key=lambda row: (row['position'] is None, row['position'] or 0))
    owned = application_products(session, release, [row['entity_id'] for row in rows])
    entries = product_entries(session, release, {key for keys in owned.values() for key in keys})
    layers = []
    for row in rows:
        steps, others = steps_and_rest(row['steps'], owned.get(row['entity_id'], []), entries)
        groups = [step for step in steps if step['products']] + ([{'label': None, 'note': None, 'products': others}] if others else [])
        layers.append({'id': row['entity_id'], 'order': row['position'], 'name': row['layer_name'] or row['name'], 'title': row['name'],
            'question': row['question'], 'summary': row['summary'],
            'industry': next((key for key in ('ai-server', 'semiconductor') if key in row['industries']), None),
            'steps': [step['label'] for step in steps], 'groups': groups})
    companies = session.execute(text('''SELECT entity_id,name,data->'aliases' AS aliases,data->'listings' AS listings
        FROM research.entity_snapshots WHERE release_id=:r AND entity_id=ANY(CAST(:ids AS text[])) ORDER BY entity_id'''),
        {**params, 'ids': sorted({company['id'] for entry in entries.values() for company in entry['companies']})}).mappings().all()
    return envelope(release, {'layers': layers, 'companies': [{'id': row['entity_id'], 'name': row['name'], 'aliases': row['aliases'] or [],
        'listings': [{'market': listing['market'], 'ticker': listing['ticker']} for listing in row['listings'] or []]} for row in companies]})


@router.get('/resolve')
def resolve(kind: str = Query(..., max_length=20), key: str = Query(..., min_length=1, max_length=200),
            release_id: uuid.UUID | None = None, session=Depends(get_research_session)):
    if kind not in COLLECTIONS.values():
        raise ResearchError(422, 'invalid-kind', '研究類別不正確。')
    release = require_release(session, release_id)
    rows = session.execute(text('''
        SELECT DISTINCT s.entity_id,s.kind,s.name,s.summary,s.reviewed FROM research.entity_snapshots s
        WHERE s.release_id=:r AND s.kind=:kind AND (s.entity_id=:key OR
          EXISTS(SELECT 1 FROM research.legacy_mappings m WHERE m.release_id=:r AND m.entity_id=s.entity_id AND m.kind=:kind AND m.legacy_key=:key) OR
          EXISTS(SELECT 1 FROM research.listings l WHERE l.release_id=:r AND l.company_id=s.entity_id AND l.ticker=:key))
        ORDER BY s.entity_id LIMIT 101
    '''), {'r': release['release_id'], 'kind': kind, 'key': key}).mappings().all()
    if not rows:
        raise ResearchError(404, 'entity-not-found', '找不到這個代號或研究入口。')
    if len(rows) > 1:
        raise ResearchError(409, 'ambiguous-identity', '這個入口對應多個主體，請選擇公司。', candidates=[summary(row) for row in rows[:100]], truncated=len(rows) > 100)
    return envelope(release, summary(rows[0]))


def citation_payload(row):
    data = row['data']
    version = data.get('version', data)
    return {'document_id': row['document_id'], 'revision_id': row['revision_id'], 'title': row['title'],
        'url': row['url'], 'document_kind': row['doc_kind'], 'published': version.get('published'),
        'reviewed': version.get('reviewed'), 'scope': version.get('scope'),
        'read_scope': version.get('read-scope'), 'access_limitations': version.get('access-limitations'),
        'locators': version.get('locators', [{'id': version.get('locator'), 'section': version.get('locator'),
                                            'excerpt': version.get('excerpt')}])}


@router.get('/documents/{document_id}/revisions/{revision_id}')
def document_revision(document_id: str, revision_id: str, release_id: uuid.UUID | None = None,
                      session=Depends(get_research_session)):
    release = require_release(session, release_id)
    rows = session.execute(text('''SELECT d.* FROM research.document_revisions d
        JOIN research.release_documents rd USING(revision_id)
        WHERE rd.release_id=:r AND d.document_id=:doc
          AND (d.revision_id=:revision OR d.version_key=:revision) LIMIT 2'''),
        {'r': release['release_id'], 'doc': document_id, 'revision': revision_id}).mappings().all()
    if not rows or revision_id == 'latest':
        raise ResearchError(404, 'citation-not-found', '找不到這份研究所引用的文件版本。')
    if len(rows) > 1:
        raise ResearchError(409, 'ambiguous-citation', '這個舊引用對應多個版本，請使用研究內的固定版本連結。')
    return envelope(release, citation_payload(rows[0]))


def claims_payload(session, release, entity_id):
    claims = session.execute(text('SELECT * FROM research.research_claims WHERE release_id=:r AND entity_id=:id ORDER BY claim_id LIMIT 101'), {'r': release['release_id'], 'id': entity_id}).mappings().all()
    evidence = session.execute(text('''SELECT e.claim_id,e.ordinal,e.locator,e.stance,e.applicable_period,
        d.revision_id,d.document_id,d.title,d.url,d.doc_kind,d.data FROM research.claim_evidence e
        JOIN research.document_revisions d USING(revision_id)
        WHERE e.release_id=:r AND e.entity_id=:id ORDER BY e.claim_id,e.ordinal LIMIT 401'''),
        {'r': release['release_id'], 'id': entity_id}).mappings().all()
    result = []
    for claim in claims[:100]:
        citations = [{**citation_payload(row), 'locator': row['locator'], 'stance': row['stance'],
                      'applicable_period': row['applicable_period']} for row in evidence[:400] if row['claim_id'] == claim['claim_id']]
        result.append({'id': claim['claim_id'], 'statement': claim['statement'], 'confidence': claim['confidence'],
                      'conditions': claim['conditions'], 'reviewed': claim['reviewed'], 'evidence': citations})
    return result, len(claims) > 100 or len(evidence) > 400


@router.get('/{collection}')
def objects(collection: str, release_id: uuid.UUID | None = None,
            limit: int = Query(50, ge=1, le=100), cursor: str | None = Query(None, max_length=1024),
            market: str | None = Query(None, max_length=8), role: str | None = Query(None, max_length=200),
            category: str | None = Query(None, max_length=200), session=Depends(get_research_session)):
    if collection not in COLLECTIONS:
        raise ResearchError(404, 'collection-not-found', '找不到這個研究目錄。')
    release = require_release(session, release_id)
    return envelope(release, page(session, release, collection, [COLLECTIONS[collection]], limit, cursor, market, role, category))


@router.get('/{collection}/{entity_id}')
def detail(collection: str, entity_id: str, release_id: uuid.UUID | None = None,
           session=Depends(get_research_session)):
    if collection not in COLLECTIONS:
        raise ResearchError(404, 'collection-not-found', '找不到這個研究目錄。')
    release = require_release(session, release_id)
    row = entity(session, release, entity_id)
    if row['kind'] != COLLECTIONS[collection]:
        raise ResearchError(404, 'entity-not-found', '找不到這筆研究。')
    return envelope(release, detail_payload(session, release, row))


def product_companies(session, release, product_ids):
    """The one merge rule behind every representative-company list: industry listings in authored order, then
    companies known only from capability evidence, by ID. Each company appears once per product.

    `listed` and `role_ids` are for callers; readers never see a listing's source or which kind a company came from."""
    params = {'r': release['release_id'], 'ids': sorted(product_ids)}
    rows = session.execute(text('''WITH named AS (
          SELECT s.entity_id AS product_id, l.item->>'company' AS company_id, l.item->>'role' AS role, l.position, NULL::text AS role_id
          FROM research.entity_snapshots s CROSS JOIN LATERAL jsonb_array_elements(s.data->'listed-companies') WITH ORDINALITY AS l(item,position)
          WHERE s.release_id=:r AND s.kind='product' AND s.entity_id=ANY(CAST(:ids AS text[]))
          UNION ALL
          SELECT o.product_id, o.company_id, NULL, NULL, o.role_id FROM research.company_offerings o
          WHERE o.release_id=:r AND o.product_id=ANY(CAST(:ids AS text[])))
        SELECT n.product_id, n.company_id, c.name, c.data->'roles' AS roles, min(n.role) AS listed_role, min(n.position) AS position,
          array_remove(array_agg(DISTINCT n.role_id ORDER BY n.role_id),NULL) AS role_ids
        FROM named n JOIN research.entity_snapshots c ON c.release_id=:r AND c.entity_id=n.company_id
        GROUP BY n.product_id, n.company_id, c.name, c.data->'roles'
        ORDER BY n.product_id, min(n.position) NULLS LAST, n.company_id'''), params).mappings().all()
    # A listing states its role; otherwise reuse the company's authored role in the product's segments, then the supply role's name.
    unstated = [row for row in rows if not row['listed_role']]
    segments, names = {}, {}
    if unstated:
        for origin, segment in session.execute(text('''WITH RECURSIVE up(origin, id, depth) AS (
                SELECT o, o, 0 FROM unnest(CAST(:ids AS text[])) o
                UNION SELECT u.origin, t.parent_id, u.depth + 1 FROM research.taxonomy_links t
                JOIN up u ON u.id=t.child_id WHERE t.release_id=:r AND u.depth<6)
                SELECT DISTINCT origin, id FROM up WHERE starts_with(id,'segment-')'''),
                {**params, 'ids': sorted({row['product_id'] for row in unstated})}):
            segments.setdefault(origin, set()).add(segment)
        names = dict(session.execute(text('SELECT entity_id,name FROM research.entity_snapshots WHERE release_id=:r AND entity_id=ANY(CAST(:ids AS text[]))'),
            {**params, 'ids': sorted({key for row in unstated for key in row['role_ids']})}).all())
    result = {}
    for row in rows:
        above = segments.get(row['product_id'], ())
        authored = [role['description'] for role in row['roles'] or [] if role['segment-id'] in above]
        named = [names[key] for key in row['role_ids'] if key in names]
        result.setdefault(row['product_id'], []).append({'id': row['company_id'], 'name': row['name'],
            'role': row['listed_role'] or next(iter(authored + named), None),
            'listed': row['position'] is not None, 'role_ids': row['role_ids']})
    return result


def public_company(company):
    return {key: company[key] for key in ('id', 'name', 'role')}


def product_entries(session, release, product_ids):
    """One product entry shape for the overview and each supply chain; parts a release never authored stay null."""
    rows = session.execute(text('''SELECT entity_id,name,summary,data->>'definition' AS definition,data->'atlas' AS atlas
        FROM research.entity_snapshots WHERE release_id=:r AND kind='product' AND entity_id=ANY(CAST(:ids AS text[])) ORDER BY entity_id'''),
        {'r': release['release_id'], 'ids': sorted(product_ids)}).mappings().all()
    companies = product_companies(session, release, product_ids)
    entries = {}
    for row in rows:
        atlas = row['atlas'] or {}
        entries[row['entity_id']] = {'id': row['entity_id'], 'name': row['name'], 'name_en': atlas.get('name-en'),
            'summary': row['summary'], 'plain': atlas.get('plain'), 'definition': row['definition'],
            'why': atlas.get('why'), 'watch': atlas.get('watch') or [],
            'companies': [public_company(company) for company in companies.get(row['entity_id'], [])]}
    return entries


def application_products(session, release, application_ids):
    """Products classified under each application, by ID."""
    rows = session.execute(text('''WITH RECURSIVE down(origin, id, depth) AS (
        SELECT o, o, 0 FROM unnest(CAST(:ids AS text[])) o
        UNION SELECT d.origin, t.child_id, d.depth + 1 FROM research.taxonomy_links t
        JOIN down d ON d.id=t.parent_id WHERE t.release_id=:r AND d.depth<4)
        SELECT DISTINCT d.origin, s.entity_id FROM down d JOIN research.entity_snapshots s
        ON s.release_id=:r AND s.entity_id=d.id AND s.kind='product' ORDER BY d.origin, s.entity_id'''),
        {'r': release['release_id'], 'ids': sorted(application_ids)}).all()
    result = {}
    for application, product in rows:
        result.setdefault(application, []).append(product)
    return result


def steps_and_rest(flow_steps, product_ids, entries):
    """Authored steps with their products, then the products no step names."""
    owned, placed, steps = set(product_ids), set(), []
    for step in flow_steps or []:
        listed = [key for key in step.get('products', []) if key in owned]
        placed.update(listed)
        steps.append({'label': step['label'], 'note': step.get('note'), 'products': [entries[key] for key in listed]})
    return steps, [entries[key] for key in product_ids if key not in placed]


def role_companies(session, release, role_id):
    """Representative companies of the products classified under, or supplied through, one role."""
    params = {'r': release['release_id'], 'id': role_id}
    products = session.execute(text('''SELECT p.entity_id,p.name,
          EXISTS (SELECT 1 FROM research.taxonomy_links t WHERE t.release_id=:r AND t.parent_id=:id AND t.child_id=p.entity_id) AS classified
        FROM research.entity_snapshots p WHERE p.release_id=:r AND p.kind='product' AND (
          EXISTS (SELECT 1 FROM research.taxonomy_links t WHERE t.release_id=:r AND t.parent_id=:id AND t.child_id=p.entity_id)
          OR EXISTS (SELECT 1 FROM research.company_offerings o WHERE o.release_id=:r AND o.role_id=:id AND o.product_id=p.entity_id))
        ORDER BY p.entity_id'''), params).mappings().all()
    references = {}
    for row in session.execute(text('''SELECT DISTINCT o.company_id,o.product_id,ref.entity_id,ref.claim_id FROM research.company_offerings o
            JOIN research.offering_claims ref ON ref.release_id=o.release_id AND ref.offering_id=o.offering_id
            WHERE o.release_id=:r AND o.role_id=:id ORDER BY ref.entity_id,ref.claim_id'''), params).mappings():
        references.setdefault((row['company_id'], row['product_id']), []).append({'entity_id': row['entity_id'], 'claim_id': row['claim_id']})
    merged = product_companies(session, release, [row['entity_id'] for row in products])
    companies = {}
    for product in products:
        for company in merged.get(product['entity_id'], []):
            if not (company['listed'] and product['classified'] or role_id in company['role_ids']):
                continue
            companies.setdefault(company['id'], {'id': company['id'], 'name': company['name'], 'products': []})['products'].append(
                {'id': product['entity_id'], 'name': product['name'], 'role': company['role'],
                 'claim_refs': references.get((company['id'], product['entity_id']), [])})
    return {'items': list(companies.values())[:100], 'truncated': len(companies) > 100}


def detail_payload(session, release, row):
    """Same curated reader contract for published content and owner-only previews."""
    entity_id = row['entity_id']
    data = row['data']
    fields = ('definition', 'purpose', 'boundary', 'adoption-conditions', 'bottlenecks', 'substitution-limits', 'question',
              'scope', 'comparisons', 'related-ids', 'diagram-assets', 'gaps', 'aliases', 'listings',
              'roles', 'status', 'milestones', 'kpis', 'signals', 'upstream', 'downstream', 'themes', 'segments')
    content = {key.replace('-', '_'): data[key] for key in fields if key in data}
    if release.get('reader_profile') == 'legacy' and 'research-depth' in data:
        content['research_depth'] = data['research-depth']
    if 'gaps' in content:
        content['gaps'] = reader_gaps(content['gaps'])
    if 'roles' in content:
        content['roles'] = [{'segment_id': role['segment-id'], 'description': role['description']} for role in content['roles']]
    if data.get('assessment'):
        content['assessment'] = {key: data['assessment'][key] for key in ('summary', 'confidence', 'reviewed', 'conditions', 'gaps', 'paths') if key in data['assessment']}
    if data.get('technical-profile'):
        content['technical_profile'] = {key.replace('-', '_'): value for key, value in data['technical-profile'].items()}
    claims, truncated = claims_payload(session, release, entity_id)
    references = set(data.get('related-ids', []))
    for comparison in data.get('comparisons', []):
        references.update((comparison['left'],comparison['right']))
    related = session.execute(text('''SELECT s.entity_id,s.kind,s.name,s.summary,s.reviewed
        FROM research.entity_snapshots s WHERE s.release_id=:r AND s.entity_id<>:id
        AND (s.entity_id=ANY(CAST(:references AS text[])) OR EXISTS (
            SELECT 1 FROM research.taxonomy_links t WHERE t.release_id=:r AND
            ((t.parent_id=:id AND t.child_id=s.entity_id) OR (t.child_id=:id AND t.parent_id=s.entity_id))))
        ORDER BY s.entity_id LIMIT 101'''), {'r': release['release_id'], 'id': entity_id,
            'references':sorted(references)}).mappings().all()
    available = {entity_id, *(item['entity_id'] for item in related[:100])}
    if 'related_ids' in content:
        content['related_ids'] = [key for key in content['related_ids'] if key in available]
    if 'comparisons' in content:
        content['comparisons'] = [item for item in content['comparisons'] if item['left'] in available and item['right'] in available]
    assets = asset_payload(session, release, data['diagram-assets']) if data.get('diagram-assets') else []
    chain = supply_chain(session, release, row) if row['kind'] == 'application' else None
    representatives = None
    if row['kind'] == 'role':
        representatives = role_companies(session, release, entity_id)
    elif row['kind'] == 'product':
        merged = product_companies(session, release, [entity_id]).get(entity_id, [])
        representatives = {'items': [public_company(company) for company in merged], 'truncated': False}
    return {**summary(row), 'representative_companies': representatives, 'markdown': row['markdown'], 'content': content, 'claims': claims,
        'assets': assets, 'chain': chain,
        'chains': [] if chain else chain_memberships(session, release, row),
        'legacy_return': legacy_return(session,release,entity_id),
        'trail': reading_trail(session, release, row) if row['kind'] != 'company' else [],
        'related': [summary(item) for item in related[:100]], 'truncated': truncated or len(related) > 100,
        'content_version': row['semantic_hash']}


def reading_trail(session, release, row):
    """Breadcrumb from the industry map: nearest segment and supply chain above this object."""
    from urllib.parse import urlencode
    rows = session.execute(text('''WITH RECURSIVE up(id, depth) AS (
        SELECT CAST(:id AS text), 0 UNION SELECT t.parent_id, u.depth + 1 FROM research.taxonomy_links t
        JOIN up u ON u.id=t.child_id WHERE t.release_id=:release AND u.depth<6)
        SELECT DISTINCT ON (s.kind) s.entity_id, s.kind, s.name, s.data->>'layer' AS layer, s.data->>'segment' AS segment
        FROM up u JOIN research.entity_snapshots s ON s.entity_id=u.id AND s.release_id=:release
        WHERE u.depth>0 AND s.kind IN ('segment','application') ORDER BY s.kind, u.depth, s.entity_id'''),
        {'id': row['entity_id'], 'release': release['release_id']}).mappings().all()
    found = {item['kind']: item for item in rows}
    trail = []
    segment = found.get('segment')
    if segment and segment['layer'] in ('ai-server', 'semiconductor') and segment['segment']:
        trail.append({'id': segment['entity_id'], 'kind': 'segment', 'name': segment['name'],
                      'url': '/?' + urlencode({'layer': segment['layer'], 'segment': segment['segment']})})
    if 'application' in found:
        trail.append({'id': found['application']['entity_id'], 'kind': 'application', 'name': found['application']['name'], 'url': None})
    return trail


def supply_chain(session, release, row):
    """An application read as one chain: ordered steps with their products and representative companies, then the rest."""
    params = {'id': row['entity_id'], 'release': release['release_id']}
    products = application_products(session, release, [row['entity_id']]).get(row['entity_id'], [])
    steps, others = steps_and_rest(row['data'].get('flow-steps'), products, product_entries(session, release, products))
    concept = session.execute(text('''SELECT s.entity_id, s.name, s.data->'diagram-assets' AS assets FROM research.taxonomy_links t
        JOIN research.entity_snapshots s ON s.release_id=t.release_id AND s.entity_id=t.child_id AND s.kind='concept'
        WHERE t.release_id=:release AND t.parent_id=:id ORDER BY s.entity_id LIMIT 1'''), params).mappings().first()
    diagram = ({'concept': {'id': concept['entity_id'], 'name': concept['name']}, 'assets': asset_payload(session, release, concept['assets'])}
               if concept and concept['assets'] else None)
    return {'question': row['data'].get('question'), 'steps': steps,
            'other_products': others, 'diagram': diagram}


def chain_memberships(session, release, row):
    """Supply chains above this object and its step in each; a company also lists the products it represents there."""
    entity_id, kind = row['entity_id'], row['kind']
    if kind not in ('product', 'role', 'company', 'concept'):
        return []
    params = {'id': entity_id, 'release': release['release_id']}
    offered = [] if kind != 'company' else session.execute(text(
        '''SELECT product_id FROM research.company_offerings WHERE release_id=:release AND company_id=:id
        UNION SELECT entity_id FROM research.entity_snapshots WHERE release_id=:release AND kind='product'
          AND data->'listed-companies' @> jsonb_build_array(jsonb_build_object('company',CAST(:id AS text))) ORDER BY 1'''),
        params).scalars().all()
    rows = session.execute(text('''WITH RECURSIVE up(origin, id, depth) AS (
        SELECT o, o, 0 FROM unnest(CAST(:starts AS text[])) o
        UNION SELECT u.origin, t.parent_id, u.depth + 1 FROM research.taxonomy_links t
        JOIN up u ON u.id=t.child_id WHERE t.release_id=:release AND u.depth<6)
        SELECT u.origin, s.entity_id, s.name, s.data->>'question' AS question, s.data->'flow-steps' AS steps
        FROM up u JOIN research.entity_snapshots s ON s.release_id=:release AND s.entity_id=u.id AND s.kind='application'
        ORDER BY s.entity_id, u.origin LIMIT 200'''), {**params, 'starts': [entity_id, *offered]}).mappings().all()
    names = dict(session.execute(text('SELECT entity_id,name FROM research.entity_snapshots WHERE release_id=:release AND entity_id=ANY(CAST(:ids AS text[]))'),
        {**params, 'ids': offered}).all()) if offered else {}
    marks = {entity_id} if kind == 'product' else set()
    if kind == 'role':
        marks = set(session.execute(text("SELECT child_id FROM research.taxonomy_links WHERE release_id=:release AND parent_id=:id AND child_id LIKE 'product-%'"),
            params).scalars().all())
    found = {}
    for item in rows:
        found.setdefault(item['entity_id'], {**item, 'origins': set()})['origins'].add(item['origin'])
    result = []
    for chain in found.values():
        here = {origin for origin in chain['origins'] if origin in names} if kind == 'company' else marks
        result.append({'id': chain['entity_id'], 'name': chain['name'], 'question': chain['question'],
            'steps': [{'label': step['label'], 'here': bool(here & set(step.get('products', [])))} for step in chain['steps'] or []],
            'products': [{'id': key, 'name': names[key]} for key in sorted(here)] if kind == 'company' else []})
    return result


def legacy_return(session,release,entity_id):
    from urllib.parse import urlencode
    parents=session.execute(text('''WITH RECURSIVE parents(id) AS (
        SELECT CAST(:id AS text) UNION SELECT t.parent_id FROM research.taxonomy_links t
        JOIN parents p ON p.id=t.child_id WHERE t.release_id=:release)
        SELECT s.name,s.data->>'layer' AS layer,s.data->>'segment' AS segment
        FROM parents p JOIN research.entity_snapshots s ON s.entity_id=p.id AND s.release_id=:release
        WHERE s.kind='segment' ORDER BY s.entity_id LIMIT 1'''),{'id':entity_id,'release':release['release_id']}).mappings().first()
    if not parents or parents['layer'] not in ('ai-server','semiconductor') or not parents['segment']:return None
    return {'url':'/?'+urlencode({'layer':parents['layer'],'segment':parents['segment']}),'label':'回到「'+parents['name']+'」產業地圖'}
