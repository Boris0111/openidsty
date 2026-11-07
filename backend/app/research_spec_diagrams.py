"""Product spec diagrams for readers: one place computes multipliers, source numbers and supplier identity, so the
private service and the public snapshot (which exports these payloads) always show the same values."""
import re
from decimal import Decimal, ROUND_HALF_UP
from sqlalchemy import text

UNITS = {'week': '週', 'month': '個月'}
# Short market labels shown after a supplier code; Taiwan has none because its style already marks it.
MARKET_LABELS = {'TW': '', 'US': '美', 'JP': '日', 'KR': '韓', 'HK': '港', 'DE': '德', 'NL': '荷', 'CN': '中', 'AT': '奧'}
LISTING_FORMS = ((re.compile(r'^(\d{4})\.TWO?$'), 'TW'), (re.compile(r'^([A-Z]{1,5})$'), 'US'),
                 (re.compile(r'^(\d{6})\.KS$'), 'KR'), (re.compile(r'^([0-9A-Z]{4})\.T$'), 'JP'),
                 (re.compile(r'^(\d{4,5})\.HK$'), 'HK'), (re.compile(r'^([A-Z0-9]{1,6})\.DE$'), 'DE'),
                 (re.compile(r'^([A-Z0-9]{1,6})\.AS$'), 'NL'), (re.compile(r'^(\d{6})\.(?:SZ|SS)$'), 'CN'),
                 (re.compile(r'^([A-Z]{2,5})\.VI$'), 'AT'))
MARKET_ORDER = ('TW', 'US', 'JP', 'KR', 'HK', 'DE', 'NL')


def listing_code(ticker):
    """'3110.T' -> ('3110 日', 'JP'); '1802.TW' -> ('1802', 'TW'); None -> ('未上市', None)."""
    if ticker is None:
        return '未上市', None
    for form, market in LISTING_FORMS:
        match = form.match(ticker)
        if match:
            label = MARKET_LABELS[market]
            return (match.group(1) + (' ' + label if label else '')), market
    return ticker, None


def number(value):
    """Decimal without a trailing .0: 3.0 -> '3', 3.75 -> '3.75', 30 -> '30'."""
    return format(Decimal(str(value)).normalize(), 'f')


def span_text(span):
    unit = UNITS[span['unit']]
    if span.get('or-more'):
        return number(span['low']) + ' ' + unit + '以上'
    if 'high' in span and span['high'] != span['low']:
        return number(span['low']) + '–' + number(span['high']) + ' ' + unit
    return number(span['low']) + ' ' + unit


def multiplier(normal, current):
    """Current over normal lead time as a range: low = current.low / normal.high, high = current.high / normal.low.
    An open-ended current ('or more') or one without high uses current.low for both ends."""
    tenth = Decimal('0.1')
    normal_low = Decimal(str(normal['low']))
    normal_high = Decimal(str(normal.get('high', normal['low'])))
    current_low = Decimal(str(current['low']))
    current_high = current_low if current.get('or-more') or 'high' not in current else Decimal(str(current['high']))
    low = (current_low / normal_high).quantize(tenth, ROUND_HALF_UP)
    high = (current_high / normal_low).quantize(tenth, ROUND_HALF_UP)
    shown = number(low) if low == high else number(low) + '–' + number(high)
    return {'low': float(low), 'high': float(high), 'display': '≈' + shown + ' 倍'}


def reader_gaps(values):
    return [gap['reason'] if isinstance(gap, dict) else gap for gap in values or []]


class SourceNumbers:
    """S1, S2, … in order of first appearance: position, structure, then the tree by stage, node and equipment."""

    def __init__(self):
        self.order = []

    def take(self, refs):
        labels = []
        for ref in refs or []:
            if ref not in self.order:
                self.order.append(ref)
            labels.append('S' + str(self.order.index(ref) + 1))
        return labels


def process_guide(spec, numbers):
    """Keep authored operations separate from material flow. Old releases list their actual nodes."""
    guide = spec.get('process-guide')
    if not guide:
        phases = [{'id': stage['id'], 'label': stage['label'], 'steps': [
            {'id': node['id'], 'label': node['label'], 'purpose': '', 'parts': [{'node': node['id']}], 'sources': []}
            for node in spec['nodes'] if node['stage'] == stage['id']]} for stage in spec['stages']]
        return {'phases': phases, 'default': None, 'node_list': True}
    phases = []
    for phase in guide['phases']:
        steps = [{'id': step['id'], 'label': step['label'], 'purpose': step['purpose'],
                  'parts': step.get('parts', []), 'sources': numbers.take(step.get('claim-refs'))}
                 for step in phase['steps']]
        phases.append({'id': phase['id'], 'label': phase['label'], 'note': phase.get('note'), 'steps': steps})
    return {'phases': phases, 'default': guide.get('default'), 'node_list': False}


def spec_diagram_payload(session, release, row):
    spec = row['data']['spec-diagram']
    stage_index = {stage['id']: index for index, stage in enumerate(spec['stages'])}
    nodes = sorted(spec['nodes'], key=lambda node: stage_index[node['stage']])  # stable: authored order within a stage
    numbers = SourceNumbers()
    position_sources = numbers.take(spec['position'].get('claim-refs'))
    structure_sources = numbers.take(spec['structure'].get('claim-refs'))

    def part_sources(item):
        labels = numbers.take(item.get('claim-refs'))
        status = numbers.take((item.get('status') or {}).get('claim-refs'))
        for supplier in item.get('suppliers', []):
            numbers.take(supplier.get('claim-refs'))
        return labels, status

    numbered = []
    for node in nodes:
        numbered.append((node, part_sources(node), [(piece, part_sources(piece)) for piece in node.get('equipment', [])]))

    companies, references = set(), set()
    for item in (entry for step in spec['position']['chain'] for entry in step['items']):
        if item.get('ref'):
            references.add(item['ref'])
    for node in nodes:
        if node.get('ref'):
            references.add(node['ref'])
        for part in [node, *node.get('equipment', [])]:
            companies.update(s['company'] for s in part.get('suppliers', []) if 'company' in s)
    entities = lookup_entities(session, release, references | companies)
    listings = lookup_listings(session, release, companies)
    fed_by = {}
    for node in nodes:
        for target in node.get('feeds', []):
            fed_by.setdefault(target, []).append(node['id'])

    def supplier(item):
        sources = {'sources': numbers.take(item['claim-refs'])} if 'claim-refs' in item else {}
        if 'company' in item:
            found = entities.get(item['company']) or {'id': item['company'], 'name': item['company']}
            owned = listings.get(item['company'], [])
            primary = owned[0]['ticker'] if owned else None
            code, _ = listing_code(primary) if primary else ('未上市', None)
            return {**sources, 'kind': 'company', 'id': item['company'], 'name': found['name'], 'code': code,
                    'taiwan': any(entry['market'] == 'TW' for entry in owned)}
        code, _ = listing_code(item['listing'])
        return {**sources, 'kind': 'text', 'name': item['name'], 'code': code, 'listing': item['listing'], 'home': item['home'],
                'listed_as': item.get('listed-as'), 'taiwan': item['home'] == 'TW'}

    def status(value, labels):
        if not value:
            return None
        result = {'level': value['level'], 'basis': value['basis'], 'summary': value['summary'], 'sources': labels}
        if value['basis'] == 'lead-time':
            result.update({'normal_text': span_text(value['normal']), 'current_text': span_text(value['current']),
                           'multiplier': multiplier(value['normal'], value['current'])})
        elif value['basis'] == 'booked-until':
            result['booked_until'] = value['booked-until']
        return result

    def part(item, sources):
        own, status_labels = sources
        return {'label': item['label'], 'note': item.get('note'), 'suppliers': [supplier(s) for s in item.get('suppliers', [])],
                'status': status(item.get('status'), status_labels), 'sources': own, 'gaps': reader_gaps(item.get('gaps'))}

    def reference(key):
        found = entities.get(key)
        return {'id': key, 'kind': found['kind'], 'name': found['name']} if found else None

    payload_nodes = []
    for node, sources, equipment in numbered:
        payload_nodes.append({**part(node, sources), 'id': node['id'], 'stage': node['stage'], 'kind': node['kind'],
                              'ref': reference(node['ref']) if node.get('ref') else None,
                              'feeds': list(node.get('feeds', [])), 'fed_by': fed_by.get(node['id'], []),
                              'equipment': [{**part(piece, piece_sources), 'id': piece.get('id')} for piece, piece_sources in equipment]})
    from .research_v2 import asset_payload
    structure = spec['structure']
    return {
        'as_of': spec['as-of'],
        'position': {'chain': [{'items': [{'label': item['label'], 'note': item.get('note'),
                                           'ref': reference(item['ref']) if item.get('ref') else None}
                                          for item in step['items']]} for step in spec['position']['chain']],
                     'enters_at': spec['position']['enters-at'], 'entry_note': spec['position']['entry-note'],
                     'sources': position_sources, 'gaps': reader_gaps(spec['position'].get('gaps'))},
        'structure': {'depicts': structure['depicts'], 'assets': asset_payload(session, release, structure['assets']),
                      'sources': structure_sources, 'gaps': reader_gaps(structure.get('gaps'))},
        'stages': [{'id': stage['id'], 'label': stage['label']} for stage in spec['stages']],
        'nodes': payload_nodes,
        'process_guide': process_guide(spec, numbers),
        'sources': source_list(session, release, row['entity_id'], numbers.order),
    }


def lookup_entities(session, release, keys):
    if not keys:
        return {}
    rows = session.execute(text('''SELECT entity_id, kind, name FROM research.entity_snapshots
        WHERE release_id=:r AND entity_id=ANY(CAST(:ids AS text[]))'''), {'r': release['release_id'], 'ids': sorted(keys)}).mappings().all()
    return {row['entity_id']: {'id': row['entity_id'], 'kind': row['kind'], 'name': row['name']} for row in rows}


def lookup_listings(session, release, companies):
    """Current listings per company, Taiwan first, so the code shown is the one Taiwanese readers know."""
    if not companies:
        return {}
    rows = session.execute(text('''SELECT company_id, ticker, market FROM research.listings
        WHERE release_id=:r AND company_id=ANY(CAST(:ids AS text[])) AND valid_to IS NULL
        ORDER BY company_id, ticker'''), {'r': release['release_id'], 'ids': sorted(companies)}).mappings().all()
    result = {}
    for row in rows:
        result.setdefault(row['company_id'], []).append(dict(row))
    for owned in result.values():
        owned.sort(key=lambda entry: MARKET_ORDER.index(entry['market']) if entry['market'] in MARKET_ORDER else len(MARKET_ORDER))
    return result


def source_list(session, release, entity_id, order):
    """The numbered sources, read by claim id so the list is complete even when the page's claim list is truncated."""
    if not order:
        return []
    params = {'r': release['release_id'], 'id': entity_id, 'claims': order}
    claims = {row['claim_id']: row for row in session.execute(text('''SELECT claim_id, statement, confidence, reviewed
        FROM research.research_claims WHERE release_id=:r AND entity_id=:id AND claim_id=ANY(CAST(:claims AS text[]))'''),
        params).mappings().all()}
    evidence = session.execute(text('''SELECT e.claim_id, e.ordinal, e.locator, e.stance, e.applicable_period, e.data AS cited,
        d.document_id, d.revision_id, d.title, d.url, d.doc_kind, d.data, s.name AS source_name
        FROM research.claim_evidence e JOIN research.document_revisions d USING(revision_id)
        LEFT JOIN research.release_sources s ON s.release_id=e.release_id AND s.source_id=e.data->>'source-id'
        WHERE e.release_id=:r AND e.entity_id=:id AND e.claim_id=ANY(CAST(:claims AS text[]))
        ORDER BY e.claim_id, e.ordinal'''), params).mappings().all()
    result = []
    for index, claim_id in enumerate(order):
        claim = claims.get(claim_id)
        if claim is None:
            continue
        citations = []
        for row in evidence:
            if row['claim_id'] != claim_id:
                continue
            fixed = 'document-id' in (row['cited'] or {})
            document = (row['data'] or {}).get('document', {}) if fixed else {}
            version = (row['data'] or {}).get('version', {}) if fixed else {}
            citations.append({
                'title': document.get('title') or row['title'] if fixed else (row['source_name'] or row['url']),
                'publisher': document.get('publisher') if fixed else None,
                'document_kind': row['doc_kind'] if fixed else None,
                'document_id': row['document_id'] if fixed else None,
                'revision_id': row['revision_id'] if fixed else None,
                'version_label': version.get('label') if fixed else None,
                'published': version.get('published') if fixed else None,
                'url': row['url'], 'locator': row['locator'], 'stance': row['stance'],
                'applicable_period': row['applicable_period']})
        result.append({'label': 'S' + str(index + 1), 'claim_id': claim_id, 'statement': claim['statement'],
                       'confidence': claim['confidence'], 'reviewed': claim['reviewed'], 'evidence': citations})
    return result


def spec_diagram_refs(session, release, row):
    """Where this product (by node ref) or company (as a supplier) appears in other products' spec diagrams."""
    entity_id, kind = row['entity_id'], row['kind']
    if kind not in ('product', 'company'):
        return []
    rows = session.execute(text('''SELECT entity_id, name, data->'spec-diagram' AS spec FROM research.entity_snapshots
        WHERE release_id=:r AND kind='product' AND data->'spec-diagram' IS NOT NULL AND entity_id<>:id
        ORDER BY entity_id LIMIT 200'''), {'r': release['release_id'], 'id': entity_id}).mappings().all()
    found = []
    for product in rows:
        for node in product['spec'].get('nodes', []):
            parts = [node, *node.get('equipment', [])]
            matches = [part for part in parts if kind == 'company' and
                       any(s.get('company') == entity_id for s in part.get('suppliers', []))]
            if kind == 'product' and node.get('ref') == entity_id:
                matches = [node]
            if matches:
                link = {'product_id': product['entity_id'], 'product_name': product['name'],
                        'node_id': node['id'], 'node_label': node['label']}
                refs = [{'node': node['id']} if part is node else {'node': node['id'], 'equipment': part.get('id')}
                        for part in matches]
                steps = [step for phase in product['spec'].get('process-guide', {}).get('phases', [])
                         for step in phase['steps'] if any(ref in step.get('parts', []) for ref in refs)]
                if steps:
                    link['step_id'] = steps[0]['id']
                found.append(link)
    return found
