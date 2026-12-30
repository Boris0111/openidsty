"""The public website's deployed output and its daily event file (docs/public-snapshot.md).

research_lab.py runs this in the deployment directory, whose Python has the standard library only. A registered site
folder is the base of every update: it is copied, feed/events.json is added, and nothing else may differ. The daily
update has no way to name another folder, so newer research or code never reaches the public site through it.
Docker, wrangler, HTTP and the clock are passed in, so every failure can be tested without them.
"""
import contextlib
from datetime import datetime, timedelta, timezone
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

# Appended, not first: backend/ also has folders named like the host's own.
sys.path.append(str(Path(__file__).resolve().parents[1] / 'backend'))
from app.public_events import (EXPORT_NAME, FEED_PATH, GROUPS, RELEASE_ID, SCHEMA_VERSION, WINDOW_DAYS,  # noqa: E402
                               feed_findings, parse_time, window_start)
from app.public_snapshot import leak_findings  # noqa: E402

PROJECT, BRANCH = 'industryflow', 'main'
PRODUCTION_URL = f'https://{PROJECT}.pages.dev'
DEPLOYMENT_URL = re.compile(rf'https://[a-z0-9-]+\.{PROJECT}\.pages\.dev')
DEPLOYMENT_ID = re.compile(r'[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}')
CREDENTIALS = {'CLOUDFLARE_API_TOKEN': r'[A-Za-z0-9_-]{20,}', 'CLOUDFLARE_ACCOUNT_ID': r'[0-9a-f]{32}'}
# Readers get the event file with max-age=300, so the public address may lag a deployment by five minutes.
VERIFY_ATTEMPTS, VERIFY_WAIT = 22, 15
# One page of the Pages API; a shorter list is the complete one.
LIST_PAGE = 25
# Fixed offset: Windows has no time zone database for zoneinfo, and Taipei has no daylight saving time.
TAIPEI = timezone(timedelta(hours=8))
ALL = 'all'


class PublicSiteError(RuntimeError):
    pass


# --- The event file ---

def paused_feed(release_id):
    return {'schema_version': SCHEMA_VERSION, 'release_id': release_id, 'as_of': None, 'window_days': WINDOW_DAYS,
            'paused': True, **{group: [] for group in GROUPS}}


def compose_feed(export, disabled, now):
    """The public event file: the export without the disabled sources and without what has left the window since."""
    sources = [source for identifier, source in export['sources'].items()
               if not disabled[ALL] and identifier not in disabled['sources']]
    if disabled[ALL] or (export['sources'] and not sources):
        return paused_feed(export['release_id'])
    groups = {group: sorted((event for source in sources for event in source[group]
                             if window_start(now) <= parse_time(event['published_at']) <= now),
                            key=lambda event: (parse_time(event['published_at']), event['url']), reverse=True)
              for group in GROUPS}
    if not groups['reported']:
        raise PublicSiteError('來源仍啟用，但官方與報導沒有任何事件；不部署')
    times = [source['last_success'] for source in sources if parse_time(source['last_success'])]
    return {**paused_feed(export['release_id']), 'as_of': max(times, key=parse_time, default=None), 'paused': False, **groups}


def encode_feed(feed, now):
    """The exact bytes to publish; anything outside the public format stops the update."""
    findings = feed_findings(feed, now)
    if findings:
        raise PublicSiteError('事件檔不符合公開格式：\n' + '\n'.join(findings[:50]))
    return json.dumps(feed, ensure_ascii=False, separators=(',', ':')).encode('utf-8')


def read_export(path, release_id):
    """The last export if it can still be used for this site, otherwise None."""
    try:
        export = json.loads(Path(path).read_text(encoding='utf-8'))
        usable = (export['schema_version'] == SCHEMA_VERSION and export['release_id'] == release_id
                  and all(isinstance(source[group], list) for source in export['sources'].values() for group in GROUPS))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None
    return export if usable else None


# --- Disabled sources ---

def approved_sources(path):
    """Approved IDs of data/public-event-sources.yaml, read as text because this Python has no YAML parser."""
    section = re.search(r'^approved:\n(.*?)(?=^[a-z]|\Z)', Path(path).read_text(encoding='utf-8'), re.M | re.S)
    return set(re.findall(r'^\s*- id: (\S+)\s*$', section.group(1), re.M)) if section else set()


def read_disabled(path):
    """Missing means nothing is disabled; an unreadable list stops the update instead of publishing a disabled source."""
    if not Path(path).exists():
        return {ALL: False, 'sources': []}
    try:
        stored = json.loads(Path(path).read_text(encoding='utf-8'))
        if type(stored[ALL]) is bool and all(isinstance(item, str) for item in stored['sources']):
            return {ALL: stored[ALL], 'sources': sorted(set(stored['sources']))}
    except (ValueError, KeyError, TypeError):
        pass
    raise PublicSiteError(f'{path} 無法讀取；修正或以 --disable {ALL} 重寫後再更新')


def adjust_disabled(disabled, known, disable=None, enable=None):
    """The list after one --disable or --enable. Enabling one source while all are off keeps the others off."""
    if (disable or enable) not in known | {ALL}:
        raise PublicSiteError(f'沒有來源 {disable or enable}；可用的 ID：' + '、'.join(sorted(known)))
    if disable == ALL:
        return {ALL: True, 'sources': []}
    if enable == ALL:
        return {ALL: False, 'sources': []}
    if disable:
        return {**disabled, 'sources': sorted({*disabled['sources'], disable} if not disabled[ALL] else [])}
    return {ALL: False, 'sources': sorted((known if disabled[ALL] else set(disabled['sources'])) - {enable})}


# --- The site folder ---

def inventory(folder):
    """Relative path -> SHA-256 of every file. A folder that cannot be listed raises instead of being left out."""
    def fail(error):
        raise error
    files = {}
    for parent, _, names in os.walk(folder, onerror=fail):
        for name in names:
            path = Path(parent) / name
            files[path.relative_to(folder).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return files


def digest(files):
    return hashlib.sha256(''.join(f'{path}\0{sha}\n' for path, sha in sorted(files.items())).encode('utf-8')).hexdigest()


def differences(expected, actual):
    return [*(f'缺少 {path}' for path in sorted(set(expected) - set(actual))),
            *(f'多出 {path}' for path in sorted(set(actual) - set(expected))),
            *(f'內容不同 {path}' for path in sorted(set(expected) & set(actual)) if expected[path] != actual[path])]


def build_marker(files):
    """A file whose path names one build, so finding it at the public address proves which build is served."""
    markers = [path for path in files if re.fullmatch(r'_next/static/[^/]+/_buildManifest\.js', path)]
    return markers[0] if len(markers) == 1 else None


def describe_site(folder, commit):
    """The registration of a build:static output; refuses folders that are not one."""
    folder = Path(folder).resolve()
    if not folder.is_dir():
        raise PublicSiteError(f'找不到網站輸出 {folder}')
    files = inventory(folder)
    releases = {path.split('/')[1] for path in files if path.startswith('snapshot/')}
    problems = [f'缺少 {name}' for name in ('index.html', '404.html', '_headers') if name not in files]
    if len(releases) != 1 or not RELEASE_ID.fullmatch(next(iter(releases), '')):
        problems.append('snapshot/ 必須剛好有一個研究版本')
    if not build_marker(files):
        problems.append('找不到 _next/static 的 build manifest')
    if any(path.startswith('feed/') for path in files):
        problems.append('含有 feed/；保存的網站輸出不應有事件檔')
    if problems:
        raise PublicSiteError(f'{folder} 不是可用的網站輸出：' + '；'.join(problems))
    return {'site': str(folder), 'release_id': releases.pop(), 'digest': digest(files), 'files': files, 'commit': commit}


def has_event_page(base):
    return 'events.html' in base['files']


def check_base(base):
    """The registered folder must still hold exactly the approved files."""
    try:
        files = inventory(base['site'])
    except OSError as error:
        raise PublicSiteError(f'無法讀取登記的底稿 {base["site"]}：{error}') from None
    changed = differences(base['files'], files)
    if changed or digest(files) != base['digest']:
        raise PublicSiteError(f'底稿 {base["site"]} 與登記的內容不符，不更新；請以 public-site-deploy 重新部署一份完整的輸出：\n'
                              + '\n'.join(changed[:50] or ['登記檔的 digest 與檔案清單不符']))


def remove_tree(folder):
    if Path(folder).exists():
        shutil.rmtree(folder)


def stage(base, content, staging, secrets=()):
    """A copy of the base plus the event file (None for a site without the event page), checked before upload."""
    check_base(base)
    remove_tree(staging)
    shutil.copytree(base['site'], staging)
    expected = dict(base['files'])
    if content is not None:
        feed = Path(staging) / FEED_PATH
        feed.parent.mkdir()
        feed.write_bytes(content)
        expected[FEED_PATH] = hashlib.sha256(content).hexdigest()
    changed = differences(expected, inventory(staging))
    if changed:
        raise PublicSiteError('暫存網站除了事件檔外與底稿不同：\n' + '\n'.join(changed[:50]))
    findings = leak_findings(staging, secrets)
    if findings:
        raise PublicSiteError('暫存網站含有不可公開的內容：\n' + '\n'.join(findings[:50]))
    return expected


def write_json(path, value):
    """Replaced in one step, so an interrupted write never leaves half a file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(f'.{path.name}.partial')
    partial.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    partial.replace(path)


# --- Calls that leave this machine ---

def read_credentials(path):
    """The two values wrangler needs. Quotes or spaces are refused: the stored text must be what redact() looks for."""
    path = Path(path)
    if not path.exists():
        raise PublicSiteError(f'找不到 {path.name}；建立方式見 docs/public-snapshot.md')
    pairs = dict(line.split('=', 1) for line in path.read_text(encoding='utf-8-sig').splitlines()
                 if '=' in line and not line.startswith('#'))
    wrong = [key for key, pattern in CREDENTIALS.items() if not re.fullmatch(pattern, pairs.get(key, ''))]
    if wrong:
        raise PublicSiteError(f'{path.name} 的 {"、".join(wrong)} 缺少或格式不符；值不加引號與空白')
    return {key: pairs[key] for key in CREDENTIALS}


def http_get(url):
    """Status and body; an error status is an answer, a failed connection raises OSError."""
    request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (compatible; public-site-check)',
                                                   'Cache-Control': 'no-cache'})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as error:
        with error:
            return error.code, b''


class Wrangler:
    """The pinned Cloudflare tool. `run` raises with secrets removed; the credentials exist only in its environment."""

    def __init__(self, folder, credentials, run):
        self.folder, self.credentials, self.run = Path(folder), credentials, run

    def call(self, *args, output=None):
        installed = self.folder / 'node_modules/wrangler/package.json'
        pinned = json.loads((self.folder / 'package.json').read_text(encoding='utf-8'))['devDependencies']['wrangler']
        if not installed.exists() or json.loads(installed.read_text(encoding='utf-8'))['version'] != pinned:
            raise PublicSiteError(f'部署工具不是鎖定的 wrangler {pinned}；在 {self.folder} 執行 npm ci')
        env = {key: value for key, value in os.environ.items()
               if not key.upper().startswith(('CLOUDFLARE_', 'CF_', 'WRANGLER_', 'RESEARCH_'))}
        env.update(self.credentials, WRANGLER_SEND_METRICS='false', WRANGLER_WRITE_LOGS='false', WRANGLER_HIDE_BANNER='true',
                   NO_COLOR='1')
        if output:
            env['WRANGLER_OUTPUT_FILE_PATH'] = str(output)
        return self.run(['node', str(self.folder / 'node_modules/wrangler/bin/wrangler.js'), *args], cwd=self.folder, env=env,
                        stdin=subprocess.DEVNULL, text=True, encoding='utf-8', errors='replace', timeout=900)

    def deploy(self, folder, commit, message):
        """The new deployment's ID, URL and environment, from wrangler's output file rather than its screen text."""
        output = Path(folder).with_name('wrangler-output.jsonl')
        output.unlink(missing_ok=True)
        self.call('pages', 'deploy', str(folder), '--project-name', PROJECT, '--branch', BRANCH,
                  '--commit-hash', commit, '--commit-message', message, output=output)
        entries = [json.loads(line) for line in output.read_text(encoding='utf-8').splitlines()] if output.exists() else []
        output.unlink(missing_ok=True)
        found = next((entry for entry in entries if entry.get('type') == 'pages-deploy-detailed'), {})
        if (found.get('pages_project') != PROJECT or not DEPLOYMENT_ID.fullmatch(found.get('deployment_id') or '')
                or not DEPLOYMENT_URL.fullmatch(found.get('url') or '')):
            raise PublicSiteError('wrangler 沒有回報這次部署的 ID 與網址；請用 wrangler pages deployment list 確認')
        return {'id': found['deployment_id'], 'url': found['url'], 'environment': found.get('environment')}

    def deployments(self):
        """ID -> URL of the most recent deployments (one API page). The other columns include the account ID."""
        text = self.call('pages', 'deployment', 'list', '--project-name', PROJECT, '--json')
        return {item['Id']: item['Deployment'] for item in json.loads(text[re.search(r'^\[', text, re.M).start():])}

    def delete(self, identifier):
        # Without --force wrangler asks, gets no answer and exits 0 with the deployment still there.
        text = self.call('pages', 'deployment', 'delete', identifier, '--project-name', PROJECT, '--force')
        if f'deleted deployment {identifier}' not in text:
            raise PublicSiteError('wrangler 沒有確認已刪除')


# --- Records in the deployment directory ---

def recorded_deployments(entries):
    """ID -> URL of every deployment this flow made, oldest first."""
    return {entry['deployment_id']: entry['url'] for entry in entries if entry.get('deployment_id')}


def superseded(entries, current):
    """Recorded deployments older than the verified one that have not been removed yet."""
    made, removed = list(recorded_deployments(entries)), {item for entry in entries for item in entry.get('removed', [])}
    return [identifier for identifier in made[:made.index(current)] if identifier not in removed] if current in made else []


def last_ok(entries):
    return next((entry for entry in reversed(entries) if entry.get('result') == 'ok'), None)


class Records:
    """What the deployment directory remembers: the approved base, the disabled sources and every run."""

    def __init__(self, root, clock=lambda: datetime.now(timezone.utc)):
        root = Path(root)
        self.clock = clock
        self.registration, self.disabled_list = root / 'deployments/public-site.json', root / 'deployments/public-events.json'
        self.log = root / 'deployments/public-events-log.jsonl'
        self.approvals = root / 'data/public-event-sources.yaml'
        self.work = root / 'public-snapshot/events'
        self.export, self.staging = self.work / EXPORT_NAME, self.work / 'site'

    def base(self):
        try:
            return json.loads(self.registration.read_text(encoding='utf-8'))
        except FileNotFoundError:
            raise PublicSiteError('還沒有登記公開網站的底稿；先由維護者執行 public-site-deploy') from None

    def register(self, base):
        write_json(self.registration, {**base, 'registered_at': self.clock().isoformat(timespec='seconds')})

    def disabled(self):
        return read_disabled(self.disabled_list)

    def change_disabled(self, disable=None, enable=None):
        # Turning everything off also repairs an unreadable list, so taking events down never depends on it.
        stored = {ALL: False, 'sources': []} if ALL in (disable, enable) else self.disabled()
        try:
            exported = set(json.loads(self.export.read_text(encoding='utf-8'))['sources'])
        except (OSError, ValueError, KeyError, TypeError):
            exported = set()
        known = approved_sources(self.approvals) | exported | set(stored['sources'])
        write_json(self.disabled_list, adjust_disabled(stored, known, disable, enable))

    def entries(self):
        """Every logged run. A line cut short by a crash is skipped: it would block all later updates."""
        found = []
        for line in self.log.read_text(encoding='utf-8').splitlines() if self.log.exists() else []:
            with contextlib.suppress(ValueError):
                found.append(json.loads(line))
        return found

    def append(self, entry):
        self.log.parent.mkdir(parents=True, exist_ok=True)
        with self.log.open('a', encoding='utf-8', newline='\n') as output:
            output.write(json.dumps(entry, ensure_ascii=False) + '\n')

    @contextlib.contextmanager
    def recorded(self, action, redact=str):
        """Log one run, whatever ends it. The body sets result to ok or skipped."""
        started = time.monotonic()
        entry = {'at': self.clock().isoformat(timespec='seconds'), 'action': action, 'result': 'failed'}
        try:
            yield entry
        except BaseException as error:
            entry.update(result='failed', error=redact(str(error) or type(error).__name__)[:2000])
            raise
        finally:
            entry['seconds'] = round(time.monotonic() - started, 1)
            self.append(entry)

    def updated_today(self):
        """Whether the public events come from an export made today in Taipei with the current disabled list.
        A --disable republishes an older export, and one that failed to deploy must be picked up by the next run."""
        latest = last_ok(self.entries()) or {}
        exported = parse_time(latest.get('exported_at'))
        return (bool(exported) and exported.astimezone(TAIPEI).date() == self.clock().astimezone(TAIPEI).date()
                and latest.get('disabled') == self.disabled())

    def overview(self):
        """For `status`: nothing here contacts Cloudflare."""
        entries = self.entries()
        ok = last_ok(entries)
        failed = next((entry for entry in reversed(entries) if entry.get('result') == 'failed'), None)
        kept = ('at', 'action', 'release_id', 'as_of', 'paused', 'reported', 'observations', 'url', 'error')
        try:
            disabled = self.disabled()
            disabled = ALL if disabled[ALL] else disabled['sources']
        except PublicSiteError as error:
            disabled = str(error)
        base = json.loads(self.registration.read_text(encoding='utf-8')) if self.registration.exists() else None
        return {'base': base and {key: base[key] for key in ('site', 'release_id', 'commit', 'registered_at')},
                'last_success': ok and {key: ok[key] for key in kept if key in ok},
                'last_failure': failed and {key: failed[key] for key in kept if key in failed},
                'disabled_sources': disabled,
                'pending_removals': len(superseded(entries, ok.get('deployment_id'))) if ok else 0}


# --- One run, under deployments/.lock ---

class Publisher:
    def __init__(self, records, wrangler, *, fetch=http_get, secrets=(), redact=str, sleep=time.sleep):
        self.records, self.wrangler, self.fetch = records, wrangler, fetch
        self.secrets, self.redact, self.sleep = list(secrets), redact, sleep

    def deploy_site(self, entry, base, export):
        """The whole site from an approved folder with today's events; it becomes the base of later updates."""
        entry.update(release_id=base['release_id'], site=base['site'])
        self.publish(entry, base, self.fresh_feed(entry, base, export) if has_event_page(base) else None, register=True)

    def update(self, entry, export):
        """Today's events on the registered base."""
        base = self.records.base()
        if self.skip(entry, daily=False):
            return
        self.publish(entry, base, self.fresh_feed(entry, base, export))

    def withdraw(self, entry):
        """After --disable: the last export without that source. Needs no container; if that export cannot be used,
        the events are paused, because leaving the disabled source public is worse than showing none."""
        base = self.records.base()
        if self.skip(entry, daily=False):
            return
        entry.update(release_id=base['release_id'], disabled=self.records.disabled())
        try:
            export = read_export(self.records.export, base['release_id'])
            if not export:
                raise PublicSiteError('沒有可用的 export.json')
            feed = compose_feed(export, entry['disabled'], self.records.clock())
            encode_feed(feed, self.records.clock())
            entry['exported_at'] = export['exported_at']
        except (PublicSiteError, KeyError, TypeError, ValueError, AttributeError) as error:
            feed = paused_feed(base['release_id'])
            entry['paused_reason'] = str(error)[:500]
        self.publish(entry, base, feed)

    def skip(self, entry, daily=True):
        """True when there is nothing to deploy; removals that failed earlier are still retried."""
        if not has_event_page(self.records.base()):
            reason = '登記的底稿沒有事件頁'
        elif daily and self.records.updated_today():
            reason = '今天已更新'
        else:
            return False
        entry.update(result='skipped', reason=reason)
        current = (last_ok(self.records.entries()) or {}).get('deployment_id')
        if superseded(self.records.entries(), current):
            self.retire(entry, current)
        return True

    def fresh_feed(self, entry, base, export):
        entry.update(release_id=base['release_id'], disabled=self.records.disabled())
        started = time.monotonic()
        exported = export(base['release_id'])
        entry.update(exported_at=exported['exported_at'], export_seconds=round(time.monotonic() - started, 1),
                     skipped_sources=exported['skipped'])
        return compose_feed(exported, entry['disabled'], self.records.clock())

    def publish(self, entry, base, feed, register=False):
        content = None if feed is None else encode_feed(feed, self.records.clock())
        if feed:
            entry.update(as_of=feed['as_of'], paused=feed['paused'], bytes=len(content), **{group: len(feed[group]) for group in GROUPS})
        try:
            files = stage(base, content, self.records.staging, self.secrets)
            made = self.wrangler.deploy(self.records.staging, base['commit'],
                                        f'public site {base["release_id"]}' if register else f'public events {entry["at"]}')
            # Logged before anything else can fail, so a later run can remove this deployment.
            entry.update(deployment_id=made['id'], url=made['url'])
            self.records.append({'at': entry['at'], 'action': entry['action'], 'result': 'deployed',
                                 'deployment_id': made['id'], 'url': made['url']})
            if made['environment'] != 'production':
                raise PublicSiteError(f'部署到 {made["environment"]} 而不是 production')
            self.verify(made['url'], files, build_marker(files) if register else None)
        finally:
            shutil.rmtree(self.records.staging, ignore_errors=True)
        if register:
            self.records.register(base)
        entry['result'] = 'ok'
        self.retire(entry, made['id'])

    def verify(self, deployment_url, files, marker=None):
        """Wait until the deployment and then the public address serve exactly the published event file."""
        wanted = {FEED_PATH: files.get(FEED_PATH), **({marker: files[marker]} if marker else {})}
        problems = []
        for attempt in range(VERIFY_ATTEMPTS):
            if attempt:
                self.sleep(VERIFY_WAIT)
            for origin in (deployment_url, PRODUCTION_URL):
                problems = [f'{origin}/{path}: {problem}' for path, sha in wanted.items()
                            if (problem := self.mismatch(f'{origin}/{path}', sha))]
                if problems:
                    break
            if not problems:
                return
        raise PublicSiteError('公開網址與這次的輸出不符；沒有撤下任何部署：\n' + '\n'.join(problems))

    def mismatch(self, url, sha):
        """None when the address answers as expected; a file that is not part of the site must be a 404."""
        try:
            status, body = self.fetch(url)
        except (OSError, http.client.HTTPException) as error:
            return f'無法連線（{type(error).__name__}）'
        if sha is None:
            return None if status == 404 else f'HTTP {status}，應為 404'
        if status != 200:
            return f'HTTP {status}'
        return None if hashlib.sha256(body).hexdigest() == sha else '內容不同'

    def retire(self, entry, current):
        """Remove the older deployments of this flow, so a disabled source is not left at their own addresses.
        Never fails the run: what could not be removed stays recorded and is tried again."""
        entries = self.records.entries()
        listed = None
        try:
            listed = self.wrangler.deployments()
            others = {identifier: url for identifier, url in listed.items() if identifier not in recorded_deployments(entries)}
            if others:
                entry['other_deployments'] = others
        except Exception as error:
            entry['list_error'] = self.redact(str(error))[:500]
        removed, failed = [], {}
        for identifier in superseded(entries, current):
            # Already removed by hand; only a list shorter than one page is known to be complete.
            if listed is None or len(listed) >= LIST_PAGE or identifier in listed:
                try:
                    self.wrangler.delete(identifier)
                except Exception as error:
                    failed[identifier] = self.redact(str(error))[:500]
                    continue
            removed.append(identifier)
        entry['removed'] = removed
        if failed:
            entry['removal_failed'] = failed
