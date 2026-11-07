"""Research-v1 structural validation shared by CLI and release compilation."""
from datetime import date
import hashlib
from pathlib import PurePosixPath
import re
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit
import yaml

KINDS = {'companies': 'company', 'applications': 'application', 'roles': 'role',
         'products': 'product', 'concepts': 'concept', 'research': 'research'}
CONFIDENCES = ('well-supported', 'inference', 'needs-verification')
GAP_STATUSES = ('not-researched', 'not-public', 'not-obtained', 'not-applicable')
ID = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')


def get(mapping, key):
    return mapping.get(key) if isinstance(key, str) else None


class ResearchValidator:
    def __init__(self, root, segments, themes, errors, parse_doc, load_yaml, skip_prose):
        self.root, self.errors = root, errors
        self.parse_doc, self.load_yaml, self.skip_prose = parse_doc, load_yaml, skip_prose
        self.segments = segments
        self.legacy = {'segment-' + k: v for k, v in segments.items()}
        self.legacy.update({'theme-' + k: v for k, v in themes.items()})
        self.entities, self.assets = {}, {}

    def fail(self, path, message):
        self.errors.add(path, 'research-v1: ' + message)

    def text(self, value, path, label):
        ok = isinstance(value, str) and bool(value.strip())
        if not ok:
            self.fail(path, label + ' must be nonempty text')
        return ok

    def array(self, value, path, label, minimum=0, strings=False):
        if not isinstance(value, list):
            self.fail(path, label + ' must be an array')
            return []
        if len(value) < minimum:
            self.fail(path, label + ' needs at least ' + str(minimum) + ' item(s)')
        if strings:
            for item in value:
                self.text(item, path, label)
        return value

    def gaps(self, value, path, minimum):
        # Plain text stays valid (unclassified); a mapping states one of four gap statuses.
        for item in self.array(value, path, 'gaps', minimum):
            if isinstance(item, dict):
                if set(item) != {'status', 'reason'} or item.get('status') not in GAP_STATUSES:
                    self.fail(path, 'gap mapping needs only status (' + '/'.join(GAP_STATUSES) + ') and reason')
                self.text(item.get('reason'), path, 'gap reason')
            else:
                self.text(item, path, 'gaps')

    def day(self, value, path, label, nullable=False):
        if value is None and nullable:
            return
        try:
            if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
                raise ValueError()
        except ValueError:
            self.fail(path, label + ' must be a quoted YYYY-MM-DD')

    def identified(self, items, path, prefix='', label='id'):
        result = {}
        for item in self.array(items, path, label):
            if not isinstance(item, dict):
                self.fail(path, label + ' item must be a mapping')
                continue
            key = item.get('id')
            if not isinstance(key, str) or not ID.fullmatch(key) or not key.startswith(prefix):
                self.fail(path, label + ' invalid id')
                continue
            if key in result:
                self.fail(path, label + ' duplicate id ' + key)
            result[key] = item
        return result

    def manifest(self, filename, keys, version='research-v1'):
        path = self.root / filename
        if not path.exists():
            return {key: [] for key in keys}
        try:
            obj = self.load_yaml(path.read_text(encoding='utf-8'))
            if not isinstance(obj, dict) or obj.get('schema-version') != version:
                raise ValueError('expected ' + version + ' mapping')
            return {key: self.array(obj.get(key), path, key) for key in keys}
        except Exception as exc:
            self.fail(path, 'invalid manifest: ' + str(exc))
            return {key: [] for key in keys}

    def ref(self, value, path, label, kind=None):
        if not isinstance(value, str) or value not in {**self.legacy, **self.entities}:
            self.fail(path, label + ' unresolved entity')
            return False
        if kind and not value.startswith(kind + '-'):
            self.fail(path, label + ' wrong entity kind')
            return False
        return True

    def load(self):
        for folder, kind in KINDS.items():
            for path in sorted((self.root / folder).glob('*.md')):
                if path.is_symlink() or path.resolve().parent != (self.root / folder).resolve():
                    self.fail(path, 'symlink or path escape forbidden')
                    continue
                parsed = self.parse_doc(path, self.errors)
                if not parsed:
                    continue
                obj, body = parsed
                key = obj.get('entity-id')
                if (not isinstance(key, str) or not ID.fullmatch(key) or
                        not key.startswith(kind + '-') or key != path.stem or obj.get('kind') != kind):
                    self.fail(path, 'entity-id / kind / filename mismatch')
                    continue
                if key in self.entities:
                    self.fail(path, 'duplicate entity-id')
                if obj.get('schema-version') != 'research-v1':
                    self.fail(path, 'schema-version must be research-v1')
                for field in ('name-zh', 'summary'):
                    self.text(obj.get(field), path, field)
                self.array(obj.get('aliases'), path, 'aliases', strings=True)
                if 'reviewed' not in obj:
                    self.fail(path, 'missing reviewed')
                self.day(obj.get('reviewed'), path, 'reviewed', True)
                claims = self.identified(obj.get('claims'), path, label='claims')
                self.gaps(obj.get('gaps'), path, 0 if claims else 1)
                self.entities[key] = {**obj, '_body': body, '_path': path, '_claims': claims}

    def evidence(self, value, path, sources, documents):
        for item in self.array(value, path, 'evidence', 1):
            if not isinstance(item, dict):
                self.fail(path, 'evidence must be mapping')
                continue
            if item.get('stance') not in ('supporting', 'counter'):
                self.fail(path, 'evidence stance invalid')
            self.text(item.get('applicable-period'), path, 'applicable-period')
            if 'document-id' in item:
                doc = get(documents, item['document-id']) or {}
                versions = {v['id']: v for v in doc.get('versions', []) if isinstance(v, dict) and isinstance(v.get('id'), str)}
                version = get(versions, item.get('version-id')) or {}
                locators = [v.get('id') for v in version.get('locators', []) if isinstance(v, dict)]
                if not version or item.get('locator') not in locators:
                    self.fail(path, 'evidence fixed document/version/locator unresolved')
                if any(k in item for k in ('source-id', 'url', 'read-scope')):
                    self.fail(path, 'evidence mixed document and page identity')
            else:
                if get(sources, item.get('source-id')) is None:
                    self.fail(path, 'evidence source-id unresolved')
                try:
                    url = urlsplit(item.get('url', ''))
                    if url.scheme != 'https' or not url.hostname or url.username or url.password:
                        raise ValueError()
                except (ValueError, TypeError):
                    self.fail(path, 'evidence url must be credential-free HTTPS')
                for field in ('locator', 'read-scope'):
                    self.text(item.get(field), path, field)
                if 'version-id' in item:
                    self.fail(path, 'evidence version-id without document-id')

    def companies(self):
        owners, official, listings = {}, {}, {}
        for key, obj in self.entities.items():
            if obj['kind'] != 'company':
                continue
            path = obj['_path']
            for old in self.array(obj.get('legacy-keys'), path, 'legacy-keys', strings=True):
                if isinstance(old, str):
                    if old in owners:
                        self.fail(path, 'duplicate legacy-key ' + old)
                    owners[old] = key
            for ident in self.array(obj.get('source-identifiers'), path, 'source-identifiers'):
                if not isinstance(ident, dict):
                    self.fail(path, 'source identifier must be mapping')
                    continue
                if all([self.text(ident.get(f), path, f) for f in ('provider', 'value')]):
                    if ident['provider'] == 'sec-cik' and not re.fullmatch(r'\d{1,10}', ident['value']):
                        self.fail(path, 'sec-cik invalid')
                    pair = (ident['provider'], ident['value'].lstrip('0') if ident['provider'] == 'sec-cik' else ident['value'])
                    if pair in official:
                        self.fail(path, 'duplicate source identity')
                    official[pair] = key
            for listing in self.array(obj.get('listings'), path, 'listings'):
                if not isinstance(listing, dict):
                    self.fail(path, 'listing must be mapping')
                    continue
                if not all([self.text(listing.get(f), path, f) for f in ('ticker', 'exchange', 'share-class')]):
                    continue
                if listing.get('market') not in ('TW', 'US', 'KR', 'JP', 'HK', 'DE', 'NL') or listing['ticker'].startswith('PRIVATE:'):
                    self.fail(path, 'invalid listing market or private ticker')
                if not re.fullmatch(r'[A-Z0-9]{4}|UNKNOWN', listing['exchange']):
                    self.fail(path, 'exchange must be MIC or UNKNOWN')
                for field in ('valid-from', 'valid-to'):
                    if field not in listing:
                        self.fail(path, 'listing missing ' + field)
                    self.day(listing.get(field), path, field, True)
                start, end = listing.get('valid-from') or '0001-01-01', listing.get('valid-to') or '9999-12-31'
                if not isinstance(start, str) or not isinstance(end, str):
                    continue
                if start > end:
                    self.fail(path, 'listing interval reversed')
                identity = (str(listing.get('market')), listing['exchange'], listing['ticker'])
                for old_start, old_end in listings.get(identity, []):
                    if start <= old_end and old_start <= end:
                        self.fail(path, 'overlapping listing interval')
                listings.setdefault(identity, []).append((start, end))
            for role in self.array(obj.get('roles'), path, 'roles'):
                if not isinstance(role, dict):
                    self.fail(path, 'role must be mapping')
                    continue
                self.ref(role.get('segment-id'), path, 'role segment-id', 'segment')
                self.text(role.get('description'), path, 'role description')
                if type(role.get('tier')) is not int or role['tier'] not in (1, 2, 3):
                    self.fail(path, 'role tier invalid')
                segment = get(self.legacy, role.get('segment-id'))
                if segment and role.get('baseline-path') != segment['_path'].relative_to(self.root).as_posix():
                    self.fail(path, 'role baseline-path mismatch')
            if obj.get('research-depth') not in ('basic', 'deep'):
                self.fail(path, 'research-depth invalid')
        if (self.root / 'companies').exists():
            for segment in self.segments.values():
                for company in segment.get('companies', []):
                    if company.get('ticker') not in owners:
                        self.fail(segment['_path'], 'legacy company lost: ' + str(company.get('ticker')))

    def content(self):
        sources, documents = {}, {}
        try:
            groups = self.load_yaml((self.root / 'sources.yaml').read_text(encoding='utf-8'))
            for market in (groups or {}).values():
                for values in market.values() if isinstance(market, dict) else []:
                    if isinstance(values, list):
                        sources.update({s['id']: s for s in values if isinstance(s, dict) and isinstance(s.get('id'), str)})
        except (OSError, ValueError, AttributeError, yaml.YAMLError):
            pass  # Legacy validation handles invalid sources.
        for doc in self.manifest('technical-documents.yaml', ['documents'], 'technical-documents-v1')['documents']:
            if isinstance(doc, dict) and isinstance(doc.get('id'), str):
                documents[doc['id']] = doc
        for obj in self.entities.values():
            path, kind = obj['_path'], obj['kind']
            profile=obj.get('financial-reporting')
            if profile is not None:
                if kind!='company' or not isinstance(profile,dict):
                    self.fail(path,'financial-reporting must be a company mapping')
                else:
                    family=profile.get('primary-source-family')
                    if not isinstance(family,str) or not ID.fullmatch(family):self.fail(path,'financial-reporting primary-source-family invalid')
                    if profile.get('confidence') not in CONFIDENCES:self.fail(path,'financial-reporting confidence invalid')
                    self.day(profile.get('reviewed'),path,'financial-reporting reviewed')
                    self.evidence(profile.get('evidence'),path,sources,documents)
                    calendar={'fiscal-year-end','calendar-valid-from','calendar-valid-to'}
                    if calendar & profile.keys():
                        if not calendar<=profile.keys():self.fail(path,'financial calendar needs year-end and validity interval')
                        try:
                            end=profile.get('fiscal-year-end')
                            if not isinstance(end,str) or not re.fullmatch(r'\d{2}-\d{2}',end):raise ValueError()
                            date.fromisoformat('2001-'+end)
                        except ValueError:self.fail(path,'financial calendar year-end invalid')
                        self.day(profile.get('calendar-valid-from'),path,'calendar-valid-from')
                        self.day(profile.get('calendar-valid-to'),path,'calendar-valid-to',True)
                        start,finish=profile.get('calendar-valid-from'),profile.get('calendar-valid-to')
                        if isinstance(start,str) and isinstance(finish,str) and finish<start:self.fail(path,'financial calendar interval reversed')
            for claim in obj['_claims'].values():
                self.text(claim.get('statement'), path, 'claim statement')
                if claim.get('confidence') not in CONFIDENCES:
                    self.fail(path, 'claim confidence invalid')
                self.array(claim.get('conditions'), path, 'claim conditions', 1, True)
                self.day(claim.get('reviewed'), path, 'claim reviewed')
                self.evidence(claim.get('evidence'), path, sources, documents)
            headings = []
            if kind == 'company':
                headings = ['供應角色', '研究界線']
                if obj.get('research-depth') == 'deep':
                    headings += ['產品與用途', '商業模式', '客戶與供應商', '競爭與替代', '業務曝險', '風險', '財務可取性']
                    if not obj['_claims'] or obj.get('reviewed') is None:
                        self.fail(path, 'deep research needs claims and reviewed')
            elif kind in ('application', 'role', 'product'):
                headings = ['定義與用途', '採用條件與限制'] + (['供應角色與公司'] if kind == 'product' else [])
                for field in ('definition', 'purpose', 'boundary'):
                    self.text(obj.get(field), path, field)
                for field in ('adoption-conditions', 'bottlenecks', 'substitution-limits'):
                    self.array(obj.get(field), path, field, 1, True)
            elif kind in ('concept', 'research'):
                for target in self.array(obj.get('related-ids'), path, 'related-ids', 1 if kind == 'research' else 0):
                    self.ref(target, path, 'related-ids')
                if kind == 'research':
                    headings = ['研究問題', '判斷與限制']
                else:
                    headings = ['中文解釋', '圖解', '適用範圍']
                    for field in ('definition', 'scope'):
                        self.text(obj.get(field), path, field)
                    for asset in self.array(obj.get('diagram-assets'), path, 'diagram-assets', 1):
                        if get(self.assets, asset) is None:
                            self.fail(path, 'diagram-assets unresolved')
                    for comparison in self.array(obj.get('comparisons'), path, 'comparisons'):
                        if not isinstance(comparison, dict):
                            self.fail(path, 'comparison must be mapping')
                            continue
                        for field in ('left', 'right'):
                            target = comparison.get(field)
                            if self.ref(target, path, 'comparison ' + field) and not target.startswith(('product-', 'concept-')):
                                self.fail(path, 'comparison endpoints must be product/concept')
                        for field in ('conditions', 'limitations'):
                            self.array(comparison.get(field), path, 'comparison ' + field, 1, True)
            if not self.skip_prose:
                for heading in headings:
                    if not re.search(r'^## ' + re.escape(heading) + r'\s*$', obj['_body'], re.M):
                        self.fail(path, 'missing prose heading ' + heading)

    def asset_manifest(self):
        manifest_path = self.root / 'research-assets.yaml'
        for key, asset in self.identified(self.manifest('research-assets.yaml', ['assets'])['assets'], manifest_path, 'asset-').items():
            for field in ('alt', 'license', 'attribution'):
                self.text(asset.get(field), manifest_path, 'asset ' + field)
            raw = asset.get('path', '')
            relative = PurePosixPath(raw) if isinstance(raw, str) else PurePosixPath('')
            path = self.root / relative
            if (not isinstance(raw, str) or '\\' in raw or relative.is_absolute() or '..' in relative.parts or
                    not relative.parts or relative.parts[0] != 'assets' or
                    any(p.is_symlink() for p in [path, *path.parents]) or
                    not path.resolve().is_relative_to((self.root / 'assets').resolve()) or not path.is_file()):
                self.fail(manifest_path, 'asset path escape, symlink, or missing file')
                continue
            if path.stat().st_size > 10 * 1024 * 1024:
                self.fail(manifest_path, 'asset exceeds 10 MiB')
                continue
            content = path.read_bytes()
            if asset.get('sha256') != hashlib.sha256(content).hexdigest():
                self.fail(manifest_path, 'asset hash mismatch')
            media = asset.get('media-type')
            magic = {'image/png': content.startswith(b'\x89PNG\r\n\x1a\n'),
                     'image/jpeg': content.startswith(b'\xff\xd8\xff'),
                     'image/webp': content.startswith(b'RIFF') and content[8:12] == b'WEBP'}
            if media == 'image/svg+xml':
                try:
                    if re.search(br'<!\s*(DOCTYPE|ENTITY)', content, re.I):
                        raise ValueError('DTD forbidden')
                    tree = ET.fromstring(content)
                    if tree.tag != '{http://www.w3.org/2000/svg}svg':
                        raise ValueError('not SVG')
                    for node in tree.iter():
                        if node.tag.rsplit('}', 1)[-1].lower() in ('script', 'foreignobject', 'style', 'animate', 'animatetransform', 'set'):
                            raise ValueError('active SVG element')
                        for attr, value in node.attrib.items():
                            name = attr.rsplit('}', 1)[-1].lower()
                            urls = re.findall(r'url\s*\((.*?)\)', value, re.I)
                            if (name.startswith('on') or name == 'style' or
                                    (name in ('href', 'src') and not value.startswith('#')) or
                                    any(not u.strip(' \t\"\'').startswith('#') for u in urls)):
                                raise ValueError('active/external SVG reference')
                except (ET.ParseError, ValueError) as exc:
                    self.fail(manifest_path, 'unsafe SVG: ' + str(exc))
            elif not get(magic, media):
                self.fail(manifest_path, 'asset media-type / bytes mismatch')
            self.assets[key] = asset

    def relations(self):
        path = self.root / 'research-relations.yaml'
        groups = self.manifest('research-relations.yaml', ['taxonomy', 'offerings', 'relations'])
        adjacency, symmetric = {}, set()

        def claims(value, supported=False):
            for item in self.array(value, path, 'claim-refs', 1):
                if not isinstance(item, dict):
                    self.fail(path, 'claim-ref must be mapping')
                    continue
                entity = get(self.entities, item.get('entity-id')) or {}
                claim = get(entity.get('_claims', {}), item.get('claim-id'))
                if not claim:
                    self.fail(path, 'claim-ref unresolved')
                elif supported and claim.get('confidence') != 'well-supported':
                    self.fail(path, 'named-supply needs well-supported claim')

        for group, prefix in [('taxonomy', 'taxonomy-'), ('offerings', 'offering-'), ('relations', 'relation-')]:
            for key, item in self.identified(groups[group], path, prefix, group).items():
                if group == 'taxonomy':
                    parent, child = item.get('parent'), item.get('child')
                    if self.ref(parent, path, 'taxonomy parent') and self.ref(child, path, 'taxonomy child'):
                        adjacency.setdefault(parent, []).append(child)
                elif group == 'offerings':
                    for field, kind in [('company', 'company'), ('product', 'product'), ('role', 'role')]:
                        self.ref(item.get(field), path, field, kind)
                    self.array(item.get('conditions'), path, 'offering conditions', 1, True)
                    claims(item.get('claim-refs'))
                else:
                    source, target, kind = item.get('source'), item.get('target'), item.get('kind')
                    self.ref(source, path, 'relation source')
                    self.ref(target, path, 'relation target')
                    if kind not in ('capability', 'named-supply', 'partnership', 'competition', 'demand-feedback'):
                        self.fail(path, 'relation kind invalid')
                    if item.get('direction') not in ('directed', 'symmetric'):
                        self.fail(path, 'relation direction invalid')
                    if item.get('direction') == 'symmetric':
                        if kind not in ('partnership', 'competition'):
                            self.fail(path, 'only partnership/competition may be symmetric')
                        pair = (str(kind), *sorted([str(source), str(target)]))
                        if pair in symmetric:
                            self.fail(path, 'duplicate symmetric relation')
                        symmetric.add(pair)
                    if kind == 'named-supply':
                        self.ref(source, path, 'named-supply source', 'company')
                        self.ref(target, path, 'named-supply target', 'company')
                        if item.get('confidence') != 'well-supported':
                            self.fail(path, 'named-supply confidence must be well-supported')
                    if kind == 'capability':
                        self.ref(source, path, 'capability source', 'company')
                        self.ref(target, path, 'capability target', 'product')
                    for field in ('product', 'application'):
                        if field in item:
                            self.ref(item[field], path, 'relation ' + field, field)
                    self.text(item.get('mechanism'), path, 'relation mechanism')
                    self.array(item.get('conditions'), path, 'relation conditions', 1, True)
                    if item.get('confidence') not in CONFIDENCES:
                        self.fail(path, 'relation confidence invalid')
                    self.day(item.get('reviewed'), path, 'relation reviewed')
                    claims(item.get('claim-refs'), kind == 'named-supply')
        # Kahn traversal remains bounded even for deeply nested authored trees.
        from collections import deque
        indegree = {node: 0 for node in adjacency}
        for children in adjacency.values():
            for child in children:
                indegree[child] = indegree.get(child, 0) + 1
        ready = deque(node for node, degree in indegree.items() if degree == 0)
        visited = 0
        while ready:
            node = ready.popleft()
            visited += 1
            for child in adjacency.get(node, []):
                indegree[child] -= 1
                if indegree[child] == 0:
                    ready.append(child)
        if visited != len(indegree):
            self.fail(path, 'taxonomy cycle')
        return groups

    def flows(self, taxonomy):
        """Reading-order fields on applications; steps may only name products classified under that application."""
        children = {}
        for item in taxonomy:
            if isinstance(item, dict) and isinstance(item.get('parent'), str) and isinstance(item.get('child'), str):
                children.setdefault(item['parent'], []).append(item['child'])
        for key, obj in self.entities.items():
            path = obj['_path']
            if obj['kind'] != 'application':
                for field in ('question', 'flow-steps'):
                    if field in obj:
                        self.fail(path, field + ' is only for applications')
                continue
            if 'question' in obj:
                self.text(obj.get('question'), path, 'question')
            if 'flow-steps' not in obj:
                continue
            owned, pending = set(), list(children.get(key, []))
            while pending:  # visited set keeps this bounded even if a taxonomy cycle was reported above
                node = pending.pop()
                if node not in owned:
                    owned.add(node)
                    pending.extend(children.get(node, []))
            named = set()
            for step in self.array(obj.get('flow-steps'), path, 'flow-steps', 2):
                if not isinstance(step, dict) or not set(step) <= {'label', 'note', 'products'}:
                    self.fail(path, 'flow step must map only label, note and products')
                    continue
                self.text(step.get('label'), path, 'flow step label')
                if 'note' in step:
                    self.text(step.get('note'), path, 'flow step note')
                for product in self.array(step.get('products', []), path, 'flow step products'):
                    if not self.ref(product, path, 'flow step product', 'product'):
                        continue
                    if product not in owned:
                        self.fail(path, 'flow step product ' + product + ' is not classified under ' + key)
                    elif product in named:
                        self.fail(path, 'flow step product ' + product + ' repeated')
                    named.add(product)


    def spec_diagrams(self):
        """Product-only spec diagrams: chain position, structure art, and an acyclic process tree into one product."""
        taken = {}  # tickers already owned by a map company: text suppliers must reference that company instead
        for key, obj in self.entities.items():
            if obj['kind'] == 'company':
                for old in obj.get('legacy-keys') or []:
                    if isinstance(old, str):
                        taken.setdefault(old, key)
                for listing in obj.get('listings') or []:
                    if isinstance(listing, dict) and isinstance(listing.get('ticker'), str):
                        taken.setdefault(listing['ticker'], key)
        for segment in self.segments.values():
            for company in segment.get('companies') or []:
                if isinstance(company, dict) and isinstance(company.get('ticker'), str):
                    taken.setdefault(company['ticker'], 'segment ' + str(segment.get('segment')))
        for key, obj in self.entities.items():
            if 'spec-diagram' not in obj:
                continue
            path = obj['_path']
            if obj['kind'] != 'product':
                self.fail(path, 'spec-diagram is only for products')
                continue
            SpecDiagramCheck(self, path, obj, taken).run()


SPEC_KEYS = {'as-of', 'position', 'structure', 'stages', 'nodes'}
SPEC_NODE_KEYS = {'id', 'stage', 'kind', 'label', 'note', 'ref', 'feeds', 'suppliers', 'status', 'equipment', 'claim-refs', 'gaps'}
SPEC_EQUIPMENT_KEYS = {'id', 'label', 'note', 'suppliers', 'status', 'claim-refs', 'gaps'}
SPEC_STATUS_KEYS = {'level', 'basis', 'normal', 'current', 'booked-until', 'summary', 'claim-refs'}
SPEC_LEVELS = ('tight', 'strained', 'normal')
SPEC_BASES = ('lead-time', 'allocation', 'booked-until')
SPEC_UNITS = ('week', 'month')
SPEC_HOMES = ('TW', 'US', 'JP', 'KR', 'CN', 'HK', 'DE', 'NL', 'AT')
# Display-only listing forms. The map's own ticker forms, plus China A-shares and Vienna, which company listings do not accept.
SPEC_LISTINGS = tuple(re.compile(p) for p in (
    r'\d{4}\.TWO?', r'[A-Z]{1,5}', r'\d{6}\.KS', r'[0-9A-Z]{4}\.T', r'\d{4,5}\.HK',
    r'[A-Z0-9]{1,6}\.DE', r'[A-Z0-9]{1,6}\.AS', r'\d{6}\.(?:SZ|SS)', r'[A-Z]{2,5}\.VI'))


class SpecDiagramCheck:
    def __init__(self, validator, path, obj, taken):
        self.v, self.path, self.obj, self.taken = validator, path, obj, taken
        self.spec = obj['spec-diagram']

    def fail(self, message):
        self.v.fail(self.path, 'spec-diagram ' + message)

    def run(self):
        spec = self.spec
        if not isinstance(spec, dict):
            self.fail('must be a mapping')
            return
        if not SPEC_KEYS <= set(spec) <= SPEC_KEYS | {'process-guide'}:
            self.fail('needs as-of, position, structure, stages and nodes; only process-guide is optional')
        self.v.day(spec.get('as-of'), self.path, 'spec-diagram as-of')
        self.as_of = spec.get('as-of') if isinstance(spec.get('as-of'), str) else None
        self.position(spec.get('position'))
        self.structure(spec.get('structure'))
        self.tree(spec.get('stages'), spec.get('nodes'))

    def claim_refs(self, value, label, minimum=0):
        found = []
        for ref in self.v.array(value if value is not None else [], self.path, 'spec-diagram ' + label + ' claim-refs', minimum):
            claim = get(self.obj['_claims'], ref)
            if claim is None:
                self.fail(label + ' claim-ref ' + str(ref) + ' unresolved')
            else:
                found.append(claim)
        return found

    def grounded(self, item, label):
        """A part of the diagram needs claims or a stated gap explaining what was checked."""
        claims = self.claim_refs(item.get('claim-refs'), label)
        gaps = item.get('gaps')
        if gaps is not None:
            self.v.gaps(gaps, self.path, 0)
        if not claims and not gaps:
            self.fail(label + ' needs claim-refs or gaps')

    def position(self, position):
        if not isinstance(position, dict):
            self.fail('position must be a mapping')
            return
        if not set(position) <= {'chain', 'enters-at', 'entry-note', 'claim-refs', 'gaps'}:
            self.fail('position has unknown fields')
        chain = self.v.array(position.get('chain'), self.path, 'spec-diagram position chain', 2)
        for step in chain:
            if not isinstance(step, dict) or set(step) != {'items'}:
                self.fail('position step must map only items')
                continue
            for item in self.v.array(step.get('items'), self.path, 'spec-diagram position items', 1):
                if not isinstance(item, dict) or not set(item) <= {'label', 'note', 'ref'}:
                    self.fail('position item must map only label, note and ref')
                    continue
                self.v.text(item.get('label'), self.path, 'spec-diagram position label')
                if 'note' in item:
                    self.v.text(item.get('note'), self.path, 'spec-diagram position note')
                if 'ref' in item:
                    self.v.ref(item.get('ref'), self.path, 'spec-diagram position ref')
        enters = position.get('enters-at')
        if type(enters) is not int or not 1 <= enters <= len(chain):
            self.fail('position enters-at must be a step number within chain')
        self.v.text(position.get('entry-note'), self.path, 'spec-diagram position entry-note')
        self.grounded(position, 'position')

    def structure(self, structure):
        if not isinstance(structure, dict):
            self.fail('structure must be a mapping')
            return
        if not set(structure) <= {'depicts', 'assets', 'claim-refs', 'gaps'}:
            self.fail('structure has unknown fields')
        self.v.text(structure.get('depicts'), self.path, 'spec-diagram structure depicts')
        assets = self.v.array(structure.get('assets'), self.path, 'spec-diagram structure assets', 2)
        stems = {}
        for asset in assets:
            if get(self.v.assets, asset) is None:
                self.fail('structure asset ' + str(asset) + ' unresolved')
                continue
            stem, _, variant = asset.rpartition('-')
            if variant not in ('desktop', 'mobile'):
                self.fail('structure asset ' + asset + ' must end with -desktop or -mobile')
                continue
            stems.setdefault(stem, set()).add(variant)
        for stem, variants in stems.items():
            if variants != {'desktop', 'mobile'}:
                self.fail('structure asset ' + stem + ' needs both -desktop and -mobile')
        self.grounded(structure, 'structure')

    def supplier(self, item, label):
        if not isinstance(item, dict):
            self.fail(label + ' supplier must be a mapping')
            return
        if 'claim-refs' in item:
            self.claim_refs(item['claim-refs'], label + ' supplier', 1)
        if 'company' in item:
            if not set(item) <= {'company', 'claim-refs'}:
                self.fail(label + ' supplier is either a company reference or name text, not both')
            self.v.ref(item.get('company'), self.path, 'spec-diagram ' + label + ' supplier company', 'company')
            return
        if not {'name', 'listing', 'home'} <= set(item) or not set(item) <= {'name', 'listing', 'home', 'listed-as', 'claim-refs'}:
            self.fail(label + ' supplier text needs name, listing (or null) and home, optional listed-as')
            return
        self.v.text(item.get('name'), self.path, 'spec-diagram ' + label + ' supplier name')
        listing = item.get('listing')
        if listing is not None:
            if not isinstance(listing, str) or not any(form.fullmatch(listing) for form in SPEC_LISTINGS):
                self.fail(label + ' supplier listing ' + str(listing) + ' invalid')
            elif listing in self.taken:
                self.fail(label + ' supplier listing ' + listing + ' belongs to map company ' + self.taken[listing] +
                          '; use a company reference')
        if item.get('home') not in SPEC_HOMES:
            self.fail(label + ' supplier home must be one of ' + '/'.join(SPEC_HOMES))
        if 'listed-as' in item:
            self.v.text(item.get('listed-as'), self.path, 'spec-diagram ' + label + ' supplier listed-as')

    def span(self, value, label, current):
        if not isinstance(value, dict):
            self.fail(label + ' lead time must be a mapping')
            return None
        allowed = {'low', 'high', 'unit'} | ({'or-more'} if current else set())
        if not set(value) <= allowed or 'low' not in value or 'unit' not in value:
            self.fail(label + ' lead time needs low and unit' + (', optional high or or-more' if current else ', optional high'))
            return None
        numbers = [value.get('low')] + ([value['high']] if 'high' in value else [])
        if any(type(n) not in (int, float) or n <= 0 for n in numbers):
            self.fail(label + ' lead time numbers must be positive')
            return None
        if 'high' in value and value['high'] < value['low']:
            self.fail(label + ' lead time high is below low')
        if 'or-more' in value and (value['or-more'] is not True or 'high' in value):
            self.fail(label + ' or-more must be true and cannot carry high')
        if value.get('unit') not in SPEC_UNITS:
            self.fail(label + ' lead time unit must be week or month')
        return value.get('unit')

    def status(self, status, label):
        if not isinstance(status, dict):
            self.fail(label + ' status must be a mapping')
            return
        if not set(status) <= SPEC_STATUS_KEYS:
            self.fail(label + ' status has unknown fields')
        if status.get('level') not in SPEC_LEVELS:
            self.fail(label + ' status level must be ' + '/'.join(SPEC_LEVELS))
        basis = status.get('basis')
        if basis not in SPEC_BASES:
            self.fail(label + ' status basis must be ' + '/'.join(SPEC_BASES))
        self.v.text(status.get('summary'), self.path, 'spec-diagram ' + label + ' status summary')
        for claim in self.claim_refs(status.get('claim-refs'), label + ' status', 1):
            reviewed = claim.get('reviewed')
            if self.as_of and isinstance(reviewed, str) and reviewed > self.as_of:
                self.fail(label + ' status claim ' + str(claim.get('id')) + ' reviewed after as-of ' + self.as_of)
        if basis == 'lead-time':
            if 'booked-until' in status or 'normal' not in status or 'current' not in status:
                self.fail(label + ' lead-time status needs normal and current, not booked-until')
                return
            units = {self.span(status['normal'], label + ' normal', False), self.span(status['current'], label + ' current', True)}
            if None not in units and len(units) != 1:
                self.fail(label + ' normal and current lead times must use the same unit')
        elif basis == 'allocation':
            if {'normal', 'current', 'booked-until'} & set(status):
                self.fail(label + ' allocation status must not carry lead times or booked-until')
        elif basis == 'booked-until':
            if {'normal', 'current'} & set(status):
                self.fail(label + ' booked-until status must not carry lead times')
            until = status.get('booked-until')
            if not isinstance(until, str) or not re.fullmatch(r'\d{4}(-(0[1-9]|1[0-2]))?', until):
                self.fail(label + ' booked-until must be YYYY or YYYY-MM')

    def part(self, item, label):
        """Shared checks for a node or a piece of equipment: suppliers, their grounding and the status."""
        suppliers = self.v.array(item.get('suppliers', []), self.path, 'spec-diagram ' + label + ' suppliers')
        for supplier in suppliers:
            self.supplier(supplier, label)
        claims = self.claim_refs(item.get('claim-refs'), label)
        if 'gaps' in item:
            self.v.gaps(item.get('gaps'), self.path, 0)
        if suppliers and not claims and not item.get('gaps'):
            self.fail(label + ' lists suppliers without claim-refs or gaps')
        if 'status' in item:
            self.status(item['status'], label)

    def unique_id(self, key, seen, label):
        if not isinstance(key, str) or not ID.fullmatch(key) or key in seen:
            self.fail(label + ' id invalid or duplicate: ' + str(key))
        else:
            seen.add(key)

    def process_guide(self, guide, nodes):
        if not isinstance(guide, dict) or not set(guide) <= {'default', 'phases'}:
            self.fail('process-guide must map phases and optional default')
            return
        phases, steps = set(), set()
        for phase in self.v.array(guide.get('phases'), self.path, 'process-guide phases', 1):
            if not isinstance(phase, dict) or not set(phase) <= {'id', 'label', 'note', 'steps'}:
                self.fail('process-guide phase has invalid fields')
                continue
            self.unique_id(phase.get('id'), phases, 'phase')
            self.v.text(phase.get('label'), self.path, 'process-guide phase label')
            if 'note' in phase:
                self.v.text(phase['note'], self.path, 'process-guide phase note')
            for step in self.v.array(phase.get('steps'), self.path, 'process-guide steps', 1):
                if not isinstance(step, dict) or not set(step) <= {'id', 'label', 'purpose', 'parts', 'claim-refs'}:
                    self.fail('process-guide step has invalid fields')
                    continue
                self.unique_id(step.get('id'), steps, 'step')
                self.v.text(step.get('label'), self.path, 'process-guide step label')
                self.v.text(step.get('purpose'), self.path, 'process-guide step purpose')
                self.claim_refs(step.get('claim-refs'), 'step ' + str(step.get('id')))
                for ref in self.v.array(step.get('parts', []), self.path, 'process-guide step parts'):
                    if not isinstance(ref, dict) or not set(ref) <= {'node', 'equipment'}:
                        self.fail('process-guide part needs node and optional equipment')
                        continue
                    node = get(nodes, ref.get('node'))
                    if node is None:
                        self.fail('step ' + str(step.get('id')) + ' unresolved node ' + str(ref.get('node')))
                    elif 'equipment' in ref:
                        pieces = node.get('equipment', [])
                        if not isinstance(ref['equipment'], str) or not isinstance(pieces, list) or not any(
                            isinstance(piece, dict) and piece.get('id') == ref['equipment'] for piece in pieces
                        ):
                            self.fail('step ' + str(step.get('id')) + ' unresolved equipment ' + str(ref['equipment']))
        if 'default' in guide and (not isinstance(guide['default'], str) or guide['default'] not in steps):
            self.fail('process-guide default must reference a step')

    @staticmethod
    def stage(node):
        return node.get('stage') if isinstance(node.get('stage'), str) else None

    def tree(self, stages, nodes):
        order = {}
        for stage in self.v.array(stages, self.path, 'spec-diagram stages', 2):
            if not isinstance(stage, dict) or set(stage) != {'id', 'label'}:
                self.fail('stage must map only id and label')
                continue
            key = stage.get('id')
            if not isinstance(key, str) or not ID.fullmatch(key) or key in order:
                self.fail('stage id invalid or duplicate: ' + str(key))
                continue
            self.v.text(stage.get('label'), self.path, 'spec-diagram stage label')
            order[key] = len(order)
        by_id, products, used = {}, [], set()
        for node in self.v.array(nodes, self.path, 'spec-diagram nodes', 2):
            if not isinstance(node, dict) or not set(node) <= SPEC_NODE_KEYS:
                self.fail('node must be a mapping of known fields')
                continue
            key = node.get('id')
            if not isinstance(key, str) or not ID.fullmatch(key) or key in by_id:
                self.fail('node id invalid or duplicate: ' + str(key))
                continue
            by_id[key] = node
            label = 'node ' + key
            stage = node.get('stage') if isinstance(node.get('stage'), str) else None
            if stage not in order:
                self.fail(label + ' stage unresolved')
            used.add(stage)
            kind = node.get('kind')
            if kind not in ('material', 'process', 'product'):
                self.fail(label + ' kind must be material/process/product')
            self.v.text(node.get('label'), self.path, 'spec-diagram ' + label + ' label')
            if 'note' in node:
                self.v.text(node.get('note'), self.path, 'spec-diagram ' + label + ' note')
            if 'ref' in node:
                if kind == 'product':
                    self.fail(label + ' is this product and takes no ref')
                else:
                    self.v.ref(node.get('ref'), self.path, 'spec-diagram ' + label + ' ref')
            if kind == 'product':
                products.append(key)
                if node.get('feeds'):
                    self.fail(label + ' is the product and feeds nothing')
            self.v.array(node.get('feeds', []), self.path, 'spec-diagram ' + label + ' feeds')
            self.part(node, label)
            if 'equipment' in node:
                if kind == 'material':
                    self.fail(label + ' equipment is only for process and product nodes')
                equipment_ids = set()
                for index, piece in enumerate(self.v.array(node['equipment'], self.path, 'spec-diagram ' + label + ' equipment', 1)):
                    if not isinstance(piece, dict) or not set(piece) <= SPEC_EQUIPMENT_KEYS:
                        self.fail(label + ' equipment must be a mapping of known fields')
                        continue
                    if 'id' in piece:
                        self.unique_id(piece.get('id'), equipment_ids, label + ' equipment')
                    self.v.text(piece.get('label'), self.path, 'spec-diagram ' + label + ' equipment label')
                    if 'note' in piece:
                        self.v.text(piece.get('note'), self.path, 'spec-diagram ' + label + ' equipment note')
                    self.part(piece, label + ' equipment ' + str(piece.get('label') or index + 1))
        if 'process-guide' in self.spec:
            self.process_guide(self.spec['process-guide'], by_id)
        for stage in order:
            if stage not in used:
                self.fail('stage ' + stage + ' has no nodes')
        if len(products) != 1:
            self.fail('needs exactly one product node, found ' + str(len(products)))
        elif order.get(self.stage(by_id[products[0]])) not in (None, len(order) - 1):
            self.fail('node ' + products[0] + ' (the product) must sit in the last stage')
        edges = {}
        for key, node in by_id.items():
            for target in node.get('feeds') if isinstance(node.get('feeds'), list) else []:
                if not isinstance(target, str) or target not in by_id:
                    self.fail('node ' + key + ' feeds unresolved node ' + str(target))
                    continue
                if target == key:
                    self.fail('node ' + key + ' feeds itself')
                    continue
                source_stage, target_stage = order.get(self.stage(node)), order.get(self.stage(by_id[target]))
                if source_stage is not None and target_stage is not None and target_stage < source_stage:
                    self.fail('node ' + key + ' feeds ' + target + ' in an earlier stage')
                edges.setdefault(key, []).append(target)
        indegree = {key: 0 for key in by_id}
        for targets in edges.values():
            for target in targets:
                indegree[target] += 1
        ready, seen = [key for key, degree in indegree.items() if degree == 0], 0
        while ready:
            key = ready.pop()
            seen += 1
            for target in edges.get(key, []):
                indegree[target] -= 1
                if indegree[target] == 0:
                    ready.append(target)
        if seen != len(by_id):
            self.fail('process tree has a cycle')
        if len(products) == 1:
            reverse = {}
            for source, targets in edges.items():
                for target in targets:
                    reverse.setdefault(target, []).append(source)
            reached, pending = set(), [products[0]]
            while pending:
                key = pending.pop()
                if key not in reached:
                    reached.add(key)
                    pending.extend(reverse.get(key, []))
            for key in by_id:
                if key not in reached:
                    self.fail('node ' + key + ' cannot reach the product')


def validate_research(map_dir, segments, themes, errors, parse_doc, load_yaml, skip_prose=False):
    validator = ResearchValidator(map_dir, segments, themes, errors, parse_doc, load_yaml, skip_prose)
    validator.load()
    validator.companies()
    validator.asset_manifest()
    validator.content()
    relations = validator.relations()
    validator.flows(relations['taxonomy'])
    validator.spec_diagrams()
    return {'entities': validator.entities, 'assets': validator.assets, **relations}
