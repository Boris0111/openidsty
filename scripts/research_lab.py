"""Research service operations (docs/research-deployment.md). Never prints resolved Compose secrets.

Actions that change the production service run only from the deployment directory, with a clean
working tree whose HEAD and running containers match the deployment record. Images are built only
from `git archive <commit>` and tagged with the commit; nothing here builds from a working tree.
"""
import argparse
import calendar
import contextlib
import functools
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit

import migration_rules
import public_site

if os.name == 'nt':
    import msvcrt
else:
    import fcntl

ROOT = Path(__file__).resolve().parents[1]
PROJECT = 'industryflow-research'
ENV_FILE = ROOT / '.env.research'
APP_SERVICES = ('initialize', 'api', 'prefect', 'deploy', 'worker', 'ingestion')
PORTS = {'api': (8010, 8000), 'web': (3010, 3010), 'prefect': (4201, 4200), 'reader': (3015, 8000)}
PROTECTED = ('industryflow-', 'industryflow-reading-')
LEGACY_PROJECT = 'industryflow'
SECRET_KEYS = ('RESEARCH_POSTGRES_PASSWORD', 'RESEARCH_SESSION_SECRET',
               'RESEARCH_READER_PASSWORD', 'RESEARCH_WRITER_PASSWORD')
IMAGES = {'api': 'industryflow-research-api', 'web': 'industryflow-research-web'}
DOCKERFILES = {'api': 'backend/Dockerfile', 'web': 'frontend/Dockerfile'}
TAG = re.compile('[0-9a-f]{12}')
# Images that were running before the deployment record existed (the adopt record); never a deploy target.
PRE_LEDGER = 'pre-ledger'
PLACEHOLDER_TAG = '0' * 12
REVISION = 'org.opencontainers.image.revision'
LABELS = 'io.industryflow.'
PG_VOLUME = PROJECT + '_pg-data'
DEPLOYMENTS = ROOT / 'deployments'
HOME_FILE = DEPLOYMENTS / 'home.json'
LEDGER = DEPLOYMENTS / 'ledger.jsonl'
LOCK = DEPLOYMENTS / '.lock'
HANDOVER = DEPLOYMENTS / '.handover'
LEDGER_SCHEMA = 1
BACKUP_LOCK_WAIT = 1800
# Exit code of a target script that refused before changing anything (no record is expected).
REFUSED_EXIT = 3
API, WEB, PREFECT_API = 'http://127.0.0.1:8010', 'http://127.0.0.1:3010', 'http://127.0.0.1:4201/api'


class Refused(RuntimeError):
    """A guard or compatibility rule refused the action before anything changed."""


def redact(message, *paths):
    for path in (ENV_FILE, *paths):
        if Path(path).exists():
            for line in Path(path).read_text(encoding='utf-8').splitlines():
                if '=' in line and not line.startswith('#'):
                    value = line.split('=', 1)[1]
                    if value:
                        message = message.replace(value, '[REDACTED]')
    return message


def run(args, redact_files=(), **kwargs):
    """Run a command; failures raise with the production secrets and any redact_files values removed."""
    result = subprocess.run(args, capture_output=True, check=False, **kwargs)
    if result.returncode:
        message = result.stdout + result.stderr
        if isinstance(message, bytes):
            message = message.decode('utf-8', errors='replace')
        raise RuntimeError(f'{args[0]} {args[1]} failed (exit {result.returncode}): {redact(message, *redact_files)[-12000:]}')
    return result.stdout


def valid_tag(tag):
    return bool(TAG.fullmatch(tag or '')) or tag == PRE_LEDGER


def compose(*args, tag, input=None):
    """Every call names the image tag. Host RESEARCH_* variables are dropped and the shell value wins over
    --env-file, so no file can change which image runs."""
    if not valid_tag(tag):
        raise ValueError(f'Image tag must be 12 lowercase hex characters, not {tag!r}')
    env = {k: v for k, v in os.environ.items() if not k.startswith('RESEARCH_')}
    env.pop('COMPOSE_PROFILES', None)
    env['RESEARCH_IMAGE_TAG'] = tag
    return run(['docker', 'compose', '--project-name', PROJECT, '--env-file', str(ENV_FILE),
                '-f', str(ROOT / 'compose.research.yaml'), *args], cwd=ROOT, env=env, input=input)


def env_pairs():
    pairs = {}
    for line in ENV_FILE.read_text(encoding='utf-8').splitlines():
        if line and not line.startswith('#'):
            key, separator, value = line.partition('=')
            if not separator:
                raise ValueError('Invalid research environment; existing file preserved')
            pairs[key] = value
    if any(not re.fullmatch('[0-9a-f]{64}', pairs[key]) for key in SECRET_KEYS if key in pairs):
        raise ValueError('Invalid research environment; existing file preserved')
    return pairs


def setup():
    """Create or complete .env.research, but never next to an existing production database volume."""
    pairs = env_pairs() if ENV_FILE.exists() else None
    missing = [key for key in SECRET_KEYS if pairs is None or key not in pairs]
    if not missing:
        return
    if PG_VOLUME in run(['docker', 'volume', 'ls', '--format', '{{.Name}}'], text=True).split():
        raise Refused(f'Volume {PG_VOLUME} already exists; new secrets would not match its database. '
                      'Production secrets live in the deployment directory (docs/research-deployment.md)')
    content = ''.join(f'{key}={secrets.token_hex(32)}\n' for key in missing)
    with ENV_FILE.open('x' if pairs is None else 'a', encoding='utf-8', newline='\n') as output:
        output.write(content if pairs is None else '\n' + content)


def validate_restart(services):
    """Long-running scheduler services return after a reboot; a manual stop still keeps them down."""
    for name in ('prefect', 'worker'):
        if services[name].get('restart') != 'unless-stopped':
            raise ValueError(f'Scheduler service {name} must restart unless-stopped')
    if services['deploy'].get('restart', 'no') != 'no':
        raise ValueError('Scheduler deploy must stay one-shot')


def validate_config(config, tag):
    if not valid_tag(tag):
        raise ValueError(f'Image tag must be 12 lowercase hex characters, not {tag!r}')
    if config.get('name') != PROJECT:
        raise ValueError('Unexpected Compose project')
    services = config['services']
    if set(services) != {*APP_SERVICES, 'db', 'web', 'reader'}:
        raise ValueError('Unexpected preview services')
    api_image, web_image = f'{IMAGES["api"]}:{tag}', f'{IMAGES["web"]}:{tag}'
    for name, service in services.items():
        if 'build' in service:
            raise ValueError(f'{name} must not build; images come from scripts/research_lab.py')
    for name in APP_SERVICES:
        if services[name]['image'] != api_image:
            raise ValueError(f'Unsafe image for {name}')
        environment = services[name]['environment']
        for key in ('DATABASE_URL', 'RESEARCH_READ_DATABASE_URL', 'RESEARCH_WRITE_DATABASE_URL'):
            url = urlsplit(environment[key])
            if url.hostname != 'db' or url.path != '/industry_research':
                raise ValueError('Application must use the isolated DB')
        expected_user = ('research_reader_login' if name == 'api' else
                         'research_writer_login' if name in {'worker', 'ingestion'} else 'industry')
        if urlsplit(environment['DATABASE_URL']).username != expected_user:
            raise ValueError('Unexpected database privilege for ' + name)
    if services['web']['image'] != web_image:
        raise ValueError('Unsafe web image')
    reader = services['reader']
    if (reader['image'] != api_image or reader.get('profiles') != ['reader']
        or reader.get('volumes') or not reader.get('read_only') or reader.get('cap_drop') != ['ALL']
        or set(reader.get('environment', {})) != {'READER_ALLOWED_HOSTS'}):
        raise ValueError('Reader gateway must be credential-free, isolated and opt-in')
    for name, service in services.items():
        if 'container_name' in service or service.get('network_mode'):
            raise ValueError('Fixed container name or host networking forbidden')
        ports = service.get('ports', [])
        expected = PORTS.get(name)
        if len(ports) != (1 if expected else 0):
            raise ValueError(f'Unexpected ports for {name}')
        for port in ports:
            if (port.get('host_ip'), int(port['published']), int(port['target'])) != ('127.0.0.1', *expected):
                raise ValueError(f'Unsafe port binding for {name}')
        for volume in service.get('volumes', []):
            if volume['type'] == 'bind' and not (
                name == 'db' and volume.get('read_only') and
                Path(volume['source']).resolve() == (ROOT / 'docker/research-init.sql').resolve()
            ):
                raise ValueError(f'Unexpected writable or external bind in {name}')
    for kind in ('volumes', 'networks'):
        for resource in config.get(kind, {}).values():
            if resource.get('external') or not resource.get('name', '').startswith(PROJECT + '_'):
                raise ValueError(f'Unsafe {kind} namespace')
    for name in ('prefect', 'deploy', 'worker'):
        if services[name].get('profiles') != ['scheduler']:
            raise ValueError('Scheduler must be opt-in')
    validate_restart(services)
    return {'project': PROJECT, 'tag': tag, 'services': sorted(services),
            'images': sorted({s['image'] for s in services.values()}),
            'ports': {k: v[0] for k, v in PORTS.items()},
            'volumes': sorted(v['name'] for v in config.get('volumes', {}).values())}


def validate(tag):
    """Secrets file format and Compose rules for one image tag; reads and writes nothing else."""
    if not ENV_FILE.exists():
        raise Refused('No .env.research in this checkout; production secrets live in the deployment directory '
                      '(docs/research-deployment.md)')
    env_pairs()
    return validate_config(json.loads(compose('--profile', 'scheduler', '--profile', 'tools', '--profile', 'reader',
                                              'config', '--format', 'json', tag=tag)), tag)


def utc_now():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def same_path(a, b):
    return bool(a) and os.path.normcase(str(Path(a).resolve())) == os.path.normcase(str(Path(b).resolve()))


def git_head():
    return run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()


def resolve_commit(commit):
    if not re.fullmatch(r'[0-9A-Za-z_./^~-]{1,100}', commit or ''):
        raise ValueError('Use a commit SHA or ref')
    return run(['git', 'rev-parse', '--verify', '--quiet', commit + '^{commit}'], cwd=ROOT, text=True).strip()


# --- Images: built only from git archive, tagged and labelled with the commit (design D3) ---

def commit_info(commit):
    """What a commit's image will contain, read from Git alone: migration chain, head, contracts, Prefect."""
    migrations = migration_rules.commit_migrations(commit, ROOT)
    constraints = run(['git', 'show', f'{commit}:backend/runtime-constraints.txt'], cwd=ROOT, text=True)
    prefect = re.search(r'^prefect==(\S+)', constraints, re.M)
    if not prefect:
        raise ValueError(f'{commit[:12]} pins no Prefect version in backend/runtime-constraints.txt')
    return {'commit': commit, 'alembic_head': migrations['head'], 'migrations': migrations['chain'],
            'contract_revisions': migrations['contracts'], 'prefect_version': prefect.group(1),
            'reader_profiles': ['legacy', 'concept-v1'] if '0018' in migrations['chain'] else ['legacy']}


# Labels fixed by the commit itself. contract-revisions is recorded but follows the lint rules as they evolve,
# so it never decides whether an existing image is the commit's image.
IDENTITY_LABELS = (REVISION, LABELS + 'alembic-head', LABELS + 'prefect-version', LABELS + 'build')


def image_labels(info):
    return {REVISION: info['commit'], LABELS + 'alembic-head': info['alembic_head'],
            LABELS + 'contract-revisions': ','.join(info['contract_revisions']),
            LABELS + 'prefect-version': info['prefect_version'], LABELS + 'build': 'git-archive',
            **({LABELS + 'reader-profiles': ','.join(info['reader_profiles'])}
               if 'concept-v1' in info.get('reader_profiles', []) else {})}


def existing_labels(name):
    """Labels of a local image, or None when no image has this name."""
    if not run(['docker', 'image', 'ls', '-q', name], text=True).strip():
        return None
    return json.loads(run(['docker', 'image', 'inspect', name, '--format', '{{json .Config.Labels}}'], text=True)) or {}


def build_images(commit):
    """Build the api and web images of a commit, or reuse them when their identity labels match.
    Returns (tag, kinds built). An existing tag with different identity labels is refused, never overwritten."""
    commit = resolve_commit(commit)
    labels, tag, built, archive = image_labels(commit_info(commit)), commit[:12], [], None
    for kind in ('api', 'web'):
        name = f'{IMAGES[kind]}:{tag}'
        existing = existing_labels(name)
        if existing is not None:
            identity = (*IDENTITY_LABELS, LABELS + 'reader-profiles')
            different = sorted(key for key in identity if existing.get(key) != labels.get(key))
            if different:
                raise Refused(f'{name} exists with different labels ({", ".join(different)}); refusing to overwrite it')
            continue
        if archive is None:
            # Exactly the committed bytes: no line-ending conversion and no untracked files. Python holds the
            # binary stream end to end; a PowerShell pipe would rewrite it.
            archive = run(['git', '-c', 'core.autocrlf=false', 'archive', '--format=tar', commit], cwd=ROOT)
        flags = [f'--label={key}={value}' for key, value in
                 {**labels, 'org.opencontainers.image.created': utc_now()}.items()]
        run(['docker', 'build', '-f', DOCKERFILES[kind], '-t', name, *flags, '-'], input=archive)
        built.append(kind)
    return tag, built


def image_ids(tag):
    return {kind: run(['docker', 'image', 'inspect', f'{IMAGES[kind]}:{tag}', '--format', '{{.Id}}'], text=True).strip()
            for kind in IMAGES}


def image_kind(service):
    return 'web' if service == 'web' else 'api'


# --- Running state ---

def running_services(project):
    """Running long-lived containers of a Compose project by service; one-off `run` containers excluded."""
    ids = run(['docker', 'ps', '-q', '--filter', 'label=com.docker.compose.project=' + project], text=True).split()
    services = {}
    for record in json.loads(run(['docker', 'inspect', *ids], text=True)) if ids else []:
        labels = record['Config'].get('Labels') or {}
        if labels.get('com.docker.compose.oneoff') == 'True':
            continue
        services[labels.get('com.docker.compose.service', record['Name'])] = {
            'container': record['Id'][:12], 'image_id': record['Image'], 'revision': labels.get(REVISION),
            'working_dir': labels.get('com.docker.compose.project.working_dir')}
    return services


def psql(container, statement, database='industry_research'):
    return run(['docker', 'exec', container, 'psql', '-U', 'industry', '-d', database,
                '-At', '-v', 'ON_ERROR_STOP=1', '-c', statement], text=True).strip()


def alembic_version(container):
    if not psql(container, "SELECT to_regclass('public.alembic_version') IS NOT NULL") == 't':
        return None
    return psql(container, 'SELECT version_num FROM public.alembic_version') or None


def required_reader_profile(container):
    if psql(container, """SELECT EXISTS (SELECT 1 FROM information_schema.columns
        WHERE table_schema='research' AND table_name='release_head'
        AND column_name='first_concept_release_id')""") == 't':
        if psql(container, 'SELECT first_concept_release_id FROM research.release_head WHERE singleton'):
            return 'concept-v1'
    return 'legacy'


def reader_profile_refusals(target, required):
    if required in target.get('reader_profiles', ['legacy']):
        return []
    return [f'The database requires reader profile {required}; this image cannot serve that release. '
            'Choose a compatible image or follow isolated recovery in docs/research-deployment.md']


def http_status(url, attempts=12):
    """Status of a GET, retried while a just-started server is not answering yet; None if it never does."""
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(url, timeout=30) as response:
                return response.status
        except urllib.error.HTTPError as error:
            if error.code < 500 or attempt == attempts - 1:
                return error.code
        except OSError:
            if attempt == attempts - 1:
                return None
        time.sleep(5)


def http_json(url):
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            return json.load(response)
    except (OSError, ValueError):
        return None


def prefect_runs(api=PREFECT_API):
    """Names of flow runs still executing (running or cancelling). Raises when Prefect cannot be asked.
    Pending runs have not started; a stale submission must not block every deploy."""
    body = json.dumps({'flow_runs': {'state': {'type': {'any_': ['RUNNING', 'CANCELLING']}}},
                       'limit': 20}).encode()
    request = urllib.request.Request(api + '/flow_runs/filter', data=body, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=15) as response:
        return [flow_run['name'] for flow_run in json.load(response)]


def scheduler_running(running):
    return bool({'prefect', 'worker'} & set(running))


def prefect_busy(running, force=False):
    """(running flow runs, refusal) before a deploy or rollback. Prefect that cannot be asked is a refusal,
    because nobody can tell whether a data update is executing; --force skips the question."""
    if force or not scheduler_running(running):
        return [], None
    try:
        return prefect_runs(), None
    except (OSError, ValueError) as error:
        return [], (f'Prefect at {PREFECT_API} cannot tell whether a data update is running ({error}); '
                    'pass --force to proceed without the check')


def wait_for_idle(timeout=600, interval=10):
    """Before replacing the scheduler: wait for running flow runs to end. Returns what still runs at the deadline;
    Prefect that cannot be asked counts as still running."""
    deadline = time.time() + timeout
    while True:
        try:
            busy = prefect_runs()
        except (OSError, ValueError) as error:
            busy = [f'Prefect unreachable: {error}']
        if not busy or time.time() >= deadline:
            return busy
        time.sleep(interval)


# --- Deployment directory, record and guard (design D1, D2, D5) ---

def read_ledger():
    if not LEDGER.exists():
        return []
    return [json.loads(line) for line in LEDGER.read_text(encoding='utf-8').splitlines() if line.strip()]


def current_record(ledger):
    """The record describing what serves now: the latest one that replaced services (or adopted them)."""
    return next((record for record in reversed(ledger) if record.get('replaced')), None)


def append_record(record):
    """Append-only; older scripts read the same lines and ignore fields they do not know."""
    ledger = read_ledger()
    record = {'schema_version': LEDGER_SCHEMA, 'seq': (ledger[-1]['seq'] if ledger else 0) + 1, **record}
    with LEDGER.open('a', encoding='utf-8', newline='\n') as output:
        output.write(json.dumps(record, ensure_ascii=False) + '\n')
    return record


def home_problem():
    if not HOME_FILE.exists():
        return ('No deployments/home.json here: actions that change the production service run only from the '
                'deployment directory (docs/research-deployment.md)')
    path = json.loads(HOME_FILE.read_text(encoding='utf-8')).get('path')
    if not same_path(path, ROOT):
        return f'deployments/home.json names {path}, not this checkout {ROOT}'
    return None


def service_drift(record, services):
    """Running app containers that are not the recorded deployment."""
    drift = []
    for name, info in sorted(services.items()):
        if name == 'db':
            continue
        expected_image = (record.get('images') or {}).get(image_kind(name))
        if record.get('kind') == 'adopt':
            expected_image = (record['services'].get(name) or {}).get('image_id', expected_image)
            if info['image_id'] != expected_image:
                drift.append(f'{name} runs image {info["image_id"][:19]}, the adopt record has {str(expected_image)[:19]}')
        elif info['revision'] != record['commit'] or info['image_id'] != expected_image:
            drift.append(f'{name} runs {str(info["revision"])[:12]} ({info["image_id"][:19]}), '
                         f'the record has {record["commit"][:12]} ({str(expected_image)[:19]})')
    return drift


def guard_problems(expect_head=None, containers=True):
    """The four checks of design D2: marker, clean tree, HEAD and container revisions against the record."""
    problems = [problem for problem in [home_problem()] if problem]
    dirty = run(['git', 'status', '--porcelain'], cwd=ROOT, text=True).splitlines()
    if dirty:
        problems.append('Uncommitted changes or untracked files: ' + ', '.join(line[3:] for line in dirty[:5])
                        + (' …' if len(dirty) > 5 else ''))
    current = current_record(read_ledger())
    if current is None:
        return problems + ['No deployment record yet; run adopt first (docs/research-deployment.md)']
    head, expected = git_head(), expect_head or current['commit']
    if head != expected:
        problems.append(f'HEAD {head[:12]} is not the deployed commit {expected[:12]}')
    if containers:
        problems += service_drift(current, running_services(PROJECT))
    return problems


def refuse_if(problems, action):
    if problems:
        raise Refused(f'Refusing to {action}:\n- ' + '\n- '.join(problems))


def require_home():
    """Checked before the lock, so a development checkout gets no deployments/ folder or lock file."""
    refuse_if([problem for problem in [home_problem()] if problem], 'change the production service')


def try_lock(handle):
    handle.seek(0)
    try:
        if os.name == 'nt':
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def unlock(handle):
    handle.seek(0)
    if os.name == 'nt':
        msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


@contextlib.contextmanager
def deployment_lock(wait_seconds=0):
    """One writer at a time for deploy, rollback, backup and the other production actions.
    The OS releases the lock when the process ends, so a crash never leaves it held."""
    with LOCK.open('a+b') as handle:
        deadline = time.time() + wait_seconds
        while not try_lock(handle):
            if time.time() >= deadline:
                raise Refused('Another deploy, rollback or backup holds deployments/.lock; retry after it finishes')
            time.sleep(10)
        try:
            yield
        finally:
            unlock(handle)


def lock_held():
    with LOCK.open('a+b') as handle:
        if try_lock(handle):
            unlock(handle)
            return False
        return True


@contextlib.contextmanager
def production(action):
    """Lock, then the guard; yields the deployed tag and the validated configuration summary."""
    require_home()
    # The daily backup task may run for 1 hour at most, so it waits for the lock 30 minutes at most.
    with deployment_lock(wait_seconds=BACKUP_LOCK_WAIT if action == 'backup' else 0):
        yield deployed_version(action)


def deployed_version(action):
    """The guard, under the lock: refuses unless the recorded version is what this directory holds and runs."""
    refuse_if(guard_problems(), action)
    tag = current_record(read_ledger())['tag']
    return tag, validate(tag)


def init_home(secondary=None):
    """Mark this clone as the deployment directory (design D1). Run once, in the new clone."""
    if HOME_FILE.exists():
        raise Refused(f'{HOME_FILE} already exists')
    # A development checkout sits on a branch, and a worktree's Git data lives in another repository.
    if not (ROOT / '.git').is_dir():
        raise Refused('The deployment directory must be its own git clone, not a worktree')
    if subprocess.run(['git', 'symbolic-ref', '-q', 'HEAD'], cwd=ROOT, capture_output=True).returncode == 0:
        raise Refused('The deployment directory stays detached at a merged commit: git checkout --detach <commit> first')
    DEPLOYMENTS.mkdir(exist_ok=True)
    marker = {'path': str(ROOT), 'created_at': utc_now(), **({'secondary': secondary} if secondary else {})}
    with HOME_FILE.open('x', encoding='utf-8', newline='\n') as output:
        output.write(json.dumps(marker, indent=2) + '\n')
    return marker


def backup_secondary(secondary):
    secondary = secondary or json.loads(HOME_FILE.read_text(encoding='utf-8')).get('secondary')
    if not secondary:
        raise Refused('Give --secondary or set "secondary" in deployments/home.json; '
                      'deploy and rollback always keep a second backup copy')
    return secondary


# --- Compatibility rules shared with the drill (design D6, D7) ---

def deploy_refusals(target, db_version, busy, force=False, allow_contract=False):
    """Reasons to refuse deploying target onto a database at db_version, and the contract migrations it adds."""
    refusals, added = [], []
    if db_version is not None and db_version not in target['migrations']:
        refusals.append(f'The database is at {db_version}, which is not on the migration chain of '
                        f'{target["commit"][:12]}: a deployed migration was withdrawn or rewritten; restore a backup instead')
    elif db_version is not None:
        added = migration_rules.contracts_between(target['migrations'], target['contract_revisions'],
                                                  db_version, target['alembic_head'])
    if added and not allow_contract:
        refusals.append(f'Contract migration(s) {", ".join(added)} would be applied and the pre-deploy backup would become '
                        'the rollback boundary; re-run with --allow-contract after reading docs/research-deployment.md')
    if busy and not force:
        refusals.append(f'Prefect has {len(busy)} running flow run(s) ({", ".join(busy[:5])}); '
                        'wait for them, or pass --force to interrupt them')
    return refusals, added


def chain_union(records):
    """All migration chains the records have seen, as one chain, plus every contract revision.
    An older commit cannot see newer migrations, so rollback decisions use this union."""
    chain, contracts = [], set()
    for record in records:
        migrations = record.get('migrations') or []
        longer, shorter = (migrations, chain) if len(migrations) > len(chain) else (chain, migrations)
        if longer[:len(shorter)] != shorter:
            raise ValueError('Recorded migration chains disagree: a merged migration was rewritten; restore a backup instead')
        chain = longer
        contracts.update(record.get('contract_revisions') or [])
    return chain, contracts


def rollback_refusals(target, current, db_version, records, boundary=None):
    """Reasons a rollback to target cannot reuse the database as it is (no initialize, no downgrade)."""
    try:
        chain, contracts = chain_union(records)
    except ValueError as error:
        return [str(error)]
    head, refusals = target['alembic_head'], []
    if head not in chain or db_version not in chain:
        refusals.append(f'Schema {head} or database version {db_version} is not on a recorded migration chain; '
                        'restore a backup instead')
    elif chain.index(head) > chain.index(db_version):
        refusals.append(f'The target expects schema {head}, newer than the database at {db_version}')
    else:
        crossed = migration_rules.contracts_between(chain, contracts, head, db_version)
        if crossed:
            where = (f'the rollback-boundary backup {boundary}' if boundary else
                     'the pre-deploy backup of the deploy that applied it')
            refusals.append(f'Rolling back from {db_version} to {head} crosses contract migration(s) '
                            f'{", ".join(crossed)}; restore {where} instead (docs/research-deployment.md)')
    if target['prefect_version'] != current.get('prefect_version'):
        where = (f'the rollback-boundary backup {boundary}' if boundary else
                 'the pre-deploy backup of the deploy that changed Prefect')
        refusals.append(f'Prefect would change from {current.get("prefect_version")} to {target["prefect_version"]}; '
                        f'the Prefect server migrates its own database, so restore {where} instead. It holds both '
                        'industry_research and prefect; follow the prefect incident procedure in docs/research-backup.md')
    return refusals


def first_boundary(records):
    """The pre-deploy backup of the first deploy in records that crossed a contract migration or changed Prefect.
    Going back to a version before records needs the state just before that deploy; the latest boundary is too
    new when several lie in between."""
    return next((r['backup'] for r in records
                 if (r.get('contract_boundary') or r.get('prefect_boundary')) and r.get('backup')), None)


def run_initialize(compose_fn, tag, *profile):
    """Migrations, roles and the map import on the new image while the old services keep serving."""
    compose_fn(*profile, 'run', '--rm', '--no-deps', '-T', 'initialize', tag=tag)


def start_scheduler(compose_fn, tag):
    compose_fn('--profile', 'scheduler', 'up', '-d', '--no-deps', '--wait', 'prefect', tag=tag)
    compose_fn('--profile', 'scheduler', 'run', '--rm', '--no-deps', 'deploy', tag=tag)
    compose_fn('--profile', 'scheduler', 'up', '-d', '--no-deps', '--wait', 'worker', tag=tag)


def replace_services(compose_fn, tag, running, recreate_db=False):
    """New containers for API, web and every running scheduler or reader service. The db container is
    recreated only when explicitly asked (the first deploy from a new directory)."""
    if recreate_db:
        compose_fn('up', '-d', '--no-deps', '--force-recreate', '--wait', 'db', tag=tag)
    compose_fn('up', '-d', '--no-deps', '--wait', 'api', 'web', tag=tag)
    if scheduler_running(running):
        start_scheduler(compose_fn, tag)
    if 'reader' in running:
        compose_fn('--profile', 'reader', 'up', '-d', '--no-deps', '--wait', 'reader', tag=tag)


def smoke_checks(compose_fn, project, tag, commit, expect_alembic, api=API, web=WEB, working_dir_skip=()):
    """After a replacement: health, served release, /next, every container's image and revision, the schema
    version and the directory Compose ran from. Returns (all passed, details). The drill skips db's
    working_dir: its db belongs to whichever checkout ran restore."""
    db = compose_fn('ps', '-q', 'db', tag=tag).decode().strip()
    images, services = image_ids(tag), running_services(project)
    release = psql(db, 'SELECT release_id FROM research.release_head') if db else None
    served = (http_json(api + '/api/v2/manifest') or {}).get('release_id')
    version = alembic_version(db) if db else None
    health, page = http_status(api + '/api/health'), http_status(web + '/next')
    wrong = sorted(name for name, info in services.items() if name != 'db' and
                   (info['revision'] != commit or info['image_id'] != images[image_kind(name)]))
    elsewhere = sorted(name for name, info in services.items()
                       if name not in working_dir_skip and not same_path(info['working_dir'], ROOT))
    checks = {'health': {'ok': health == 200, 'status': health},
              'release': {'ok': bool(release) and served == release, 'served': served, 'database': release},
              'next': {'ok': page == 200, 'status': page},
              'containers': {'ok': not wrong and {'api', 'web'} <= set(services), 'mismatched': wrong,
                             'services': sorted(services)},
              'alembic': {'ok': version == expect_alembic, 'database': version, 'expected': expect_alembic},
              'working_dir': {'ok': not elsewhere, 'elsewhere': elsewhere}}
    return all(check['ok'] for check in checks.values()), checks


def finish(record, outcome, error=None, fallback_from=None):
    """Complete a deploy or rollback record with the state it left behind and append it. It always appends:
    when Docker cannot be asked, the record keeps what is known and says why the rest is missing."""
    try:
        services = running_services(PROJECT)
        alembic_after = alembic_version(services['db']['container']) if 'db' in services else None
    except Exception as state_error:
        services, alembic_after = None, None
        record['state_error'] = str(state_error)[:1000]
    record.update(outcome=outcome, error=(str(error) or type(error).__name__)[:4000] if error is not None else None,
                  services=services, alembic_after=alembic_after, finished_at=utc_now())
    if outcome == 'failed' and record.get('replaced') and fallback_from is not None:
        try:
            record['fallback'] = fallback(fallback_from, record)
        except Exception as fallback_error:
            record['fallback'] = f'No rollback advice could be worked out ({fallback_error}); see docs/research-deployment.md'
    return append_record(record)


def fallback(ledger, failed):
    """What the maintainer can run after a failed smoke check. Never executed automatically."""
    previous = next((r for r in reversed(ledger) if r['outcome'] == 'succeeded' and r['kind'] != 'adopt'), None)
    if previous is None:
        return ('No earlier image deployment to roll back to; return to the pre-ledger images as described in '
                'docs/research-deployment.md')
    boundary = first_boundary([*(r for r in ledger if r['seq'] > previous['seq']), failed])
    refusals = rollback_refusals(previous, failed, failed.get('alembic_after'), [*ledger, failed], boundary)
    if refusals:
        return ('Rollback is refused (' + '; '.join(refusals) + f'). Restore the pre-deploy backup {failed.get("backup")} '
                'in the drill and follow docs/research-backup.md')
    return f'python scripts/research_lab.py rollback --to {previous["seq"]}'


def scheduler_idle(record, running, force, contract=False):
    """Right before the scheduler is replaced (design D6): (go on, flow runs still running). A deploy that only
    applied expand migrations stops here, because the current services still work on that schema; a contract
    deploy goes on and records the runs it interrupts, because the old services cannot."""
    if force or not scheduler_running(running):
        return True, []
    still = wait_for_idle()
    if still and contract:
        record['interrupted_runs'] = still
    return not still or contract, still


def replace_and_smoke(record, commit, tag, running, expect_alembic, recreate_db=False):
    """Replace the running services and run the smoke checks: (passed, error, interruption). An interruption
    such as Ctrl-C comes back so that the caller writes the record before raising it again."""
    record['replaced'] = True
    try:
        replace_services(compose, tag, running, recreate_db)
        ok, record['smoke'] = smoke_checks(compose, PROJECT, tag, commit, expect_alembic)
        failed = ', '.join(name for name, check in record['smoke'].items() if not check['ok'])
        return ok, (None if ok else 'Smoke check failed: ' + failed), None
    except Exception as error:
        return False, error, None
    except BaseException as interruption:
        return False, interruption, interruption


def check_handover(token, usage):
    if not (HANDOVER.exists() and HANDOVER.read_text(encoding='utf-8') == token and lock_held()):
        raise Refused(f'--handover is internal; run: python scripts/research_lab.py {usage}')


def record_from_containers(kind, commit, code):
    """The target script ended without a record (killed or crashed): write one from what actually runs, so the
    record, the checkout and the containers agree again."""
    record = {'kind': kind, 'commit': commit, 'tag': commit[:12], 'started_at': utc_now(), 'contract_boundary': False,
              'note': 'Written by the previous script from the running containers after the target script ended'}
    try:
        record.update(commit_info(commit))
        replaced = {name: info for name, info in running_services(PROJECT).items()
                    if name != 'db' and info['revision'] == commit}
        record.update(replaced=bool(replaced), images={image_kind(n): i['image_id'] for n, i in replaced.items()})
    except Exception as error:
        record.update(replaced=False, state_error=str(error)[:1000])
    return finish(record, 'failed', f'The {kind} script ended with exit {code} and wrote no record')


def hand_over(commit, args):
    """Check out commit and run that version's research_lab.py with args while this process holds the lock.
    Ctrl-C is left to the target script, which records it; a target that ends without a record is recorded
    here from the running containers. The checkout always ends on the commit that is serving."""
    before, token, code = len(read_ledger()), secrets.token_hex(16), None
    HANDOVER.write_text(token, encoding='utf-8')
    previous = signal.signal(signal.SIGINT, signal.SIG_IGN)
    try:
        run(['git', 'checkout', '--quiet', '--detach', commit], cwd=ROOT)
        code = subprocess.run([sys.executable, str(ROOT / 'scripts' / 'research_lab.py'), *args, '--handover', token],
                              cwd=ROOT).returncode
    finally:
        signal.signal(signal.SIGINT, previous)
        HANDOVER.unlink(missing_ok=True)
        if code not in (None, 0, REFUSED_EXIT) and len(read_ledger()) == before:
            record_from_containers(args[0], commit, code)
        current = current_record(read_ledger())
        if current and git_head() != current['commit']:
            run(['git', 'checkout', '--quiet', '--detach', current['commit']], cwd=ROOT)
    return code


# --- deploy, rollback, adopt, status ---

def deploy(commit, secondary=None, force=False, allow_contract=False, recreate_db=False):
    """Steps 1-3 of design D6 in the deployed version's script; the target version's script does the rest."""
    require_home()
    with deployment_lock():
        refuse_if(guard_problems(), 'deploy')
        refuse_if(shared_origin_conflicts(), 'deploy')
        backup_secondary(secondary)
        run(['git', 'fetch', '--quiet', 'origin'], cwd=ROOT)
        commit = resolve_commit(commit)
        # Reachability alone would admit commits inside a merged PR that main never pointed to.
        if commit not in run(['git', 'rev-list', '--first-parent', 'origin/main'], cwd=ROOT, text=True).split():
            raise Refused(f'Refusing to deploy: {commit[:12]} is not on the first-parent chain of origin/main; '
                          'only merged commits are deployed (rehearse others with research_drill.py)')
        db = running_services(PROJECT).get('db')
        if db:
            refuse_if(reader_profile_refusals(commit_info(commit), required_reader_profile(db['container'])), 'deploy')
        flags = [*(['--secondary', secondary] if secondary else []), *(['--force'] if force else []),
                 *(['--allow-contract'] if allow_contract else []), *(['--recreate-db'] if recreate_db else [])]
        code = hand_over(commit, ['deploy', '--commit', commit, *flags])
    if code:
        raise SystemExit(code)


def deploy_target(commit, token, secondary=None, force=False, allow_contract=False, recreate_db=False):
    """Steps 4-10 of design D6, run by the target version's script while the parent holds the lock."""
    check_handover(token, 'deploy --commit <sha>')
    refuse_if(guard_problems(expect_head=commit), 'deploy')
    ledger = read_ledger()
    current, target, running = current_record(ledger), commit_info(commit), running_services(PROJECT)
    if 'db' not in running:
        raise Refused('Refusing to deploy: the research DB is not running')
    db_version = alembic_version(running['db']['container'])
    busy, unreachable = prefect_busy(running, force)
    refusals, added = deploy_refusals(target, db_version, busy, force, allow_contract)
    refusals += reader_profile_refusals(target, required_reader_profile(running['db']['container']))
    refusals += [unreachable] if unreachable else []
    if not same_path(running['db']['working_dir'], ROOT) and not recreate_db:
        refusals.append(f'The db container was created from {running["db"]["working_dir"]}; the first deploy from this '
                        'directory recreates it: re-run with --recreate-db (a brief full outage)')
    refuse_if(refusals, 'deploy')
    secondary, tag = backup_secondary(secondary), commit[:12]
    validate(tag)
    # The Prefect server migrates its own database on start, so a version change is a rollback boundary too.
    prefect_boundary = target['prefect_version'] != current.get('prefect_version')
    record = {'kind': 'deploy', 'commit': commit, 'tag': tag, **target, 'alembic_before': db_version,
              'contract_boundary': bool(added), 'prefect_boundary': prefect_boundary, 'replaced': False,
              'rebuilt': False, 'started_at': utc_now()}
    try:
        record['backup'] = Path(backup(secondary, tag=current['tag'], boundary=added,
                                       prefect_boundary=prefect_boundary)['backup']).name
        tag, built = build_images(commit)
        record.update(images=image_ids(tag), built=built)
        run_initialize(compose, tag)
    except BaseException as error:
        finish(record, 'failed', error)
        raise
    go_on, still = scheduler_idle(record, running, force, contract=bool(added))
    if not go_on:
        reason = (f'Prefect flow run(s) {", ".join(still[:5])} still running after 10 minutes; the services were not '
                  'replaced. Only expand migrations were applied, so the current services keep working; deploy again later.')
        finish(record, 'failed', reason)
        raise Refused('Refusing to replace the services: ' + reason)
    ok, error, interruption = replace_and_smoke(record, commit, tag, running, target['alembic_head'], recreate_db)
    record = finish(record, 'succeeded' if ok else 'failed', error, fallback_from=ledger)
    if interruption:
        raise interruption
    if not ok:
        raise RuntimeError(f'{error}\nThe new services stay in place; nothing was rolled back automatically.\n'
                           f'Next step: {record["fallback"]}')
    return record


def rollback_record(target, seq, db_version, current, running):
    return {'kind': 'rollback', 'commit': target['commit'], 'tag': target['tag'], 'rolled_back_to': seq,
            **{key: target[key] for key in ('alembic_head', 'migrations', 'contract_revisions', 'prefect_version')},
            'reader_profiles': target.get('reader_profiles', ['legacy']),
            'alembic_before': db_version, 'contract_boundary': False, 'replaced': False,
            'drift_before': service_drift(current, running), 'started_at': utc_now()}


def rollback(seq, secondary=None, force=False):
    """Design D7 in the current script: the newest rules judge compatibility and the backup is taken; then the
    target version's script takes over to rebuild, replace and check with its own compose rules."""
    require_home()
    with deployment_lock():
        # Container drift is reported, not refused: rollback exists to put known images back.
        refuse_if(guard_problems(containers=False), 'roll back')
        ledger = read_ledger()
        current, running = current_record(ledger), running_services(PROJECT)
        target = next((r for r in ledger if r['seq'] == seq), None)
        if target is None or target['outcome'] != 'succeeded' or target['kind'] not in ('deploy', 'rollback'):
            raise Refused(f'Refusing to roll back: record {seq} is not a successful deploy or rollback')
        if 'db' not in running:
            raise Refused('Refusing to roll back: the research DB is not running')
        db_version = alembic_version(running['db']['container'])
        # Each record holds the contract list of its own time; the current rules may know more.
        records = [*ledger, *([commit_info(current['commit'])] if current.get('kind') != 'adopt' else [])]
        refusals = rollback_refusals(target, current, db_version, records,
                                     first_boundary(r for r in ledger if r['seq'] > seq))
        refusals += reader_profile_refusals(target, required_reader_profile(running['db']['container']))
        busy, unreachable = prefect_busy(running, force)
        if busy:
            refusals.append(f'Prefect has {len(busy)} running flow run(s) ({", ".join(busy[:5])}); wait, or pass --force')
        refusals += [unreachable] if unreachable else []
        # Before the backup and the checkout; the target script does not check again.
        refusals += shared_origin_conflicts()
        refuse_if(refusals, 'roll back')
        secondary = backup_secondary(secondary)
        try:
            backup_name = Path(backup(secondary, tag=current['tag'])['backup']).name
        except BaseException as error:
            finish(rollback_record(target, seq, db_version, current, running), 'failed', error)
            raise
        code = hand_over(target['commit'], ['rollback', '--to', str(seq), '--handover-backup', backup_name,
                                            *(['--force'] if force else [])])
    if code:
        raise SystemExit(code)


def rollback_target(seq, token, backup_name, force=False):
    """Design D7 after the handover: this (target) version's script builds or reuses its own image and replaces
    the services under its own compose rules, without initialize. Compatibility and the backup were settled
    by the previous script before the checkout."""
    check_handover(token, 'rollback --to <seq>')
    ledger = read_ledger()
    current, running = current_record(ledger), running_services(PROJECT)
    target = next((r for r in ledger if r['seq'] == seq), None)
    if target is None or 'db' not in running:
        raise Refused(f'Refusing to roll back: record {seq} or the research DB is missing')
    refuse_if(guard_problems(expect_head=target['commit'], containers=False), 'roll back')
    db_version = alembic_version(running['db']['container'])
    refuse_if(reader_profile_refusals(target, required_reader_profile(running['db']['container'])), 'roll back')
    record = {**rollback_record(target, seq, db_version, current, running), 'backup': backup_name}
    try:
        tag, built = build_images(target['commit'])
        # pip and npm builds are not byte-reproducible, so a rebuilt image is marked as such.
        record.update(images=image_ids(tag), built=built, rebuilt=bool(built))
        validate(tag)
    except BaseException as error:
        finish(record, 'failed', error)
        raise
    go_on, still = scheduler_idle(record, running, force)
    if not go_on:
        reason = f'Prefect flow run(s) {", ".join(still[:5])} still running after 10 minutes; the services were not replaced'
        finish(record, 'failed', reason)
        raise Refused('Refusing to replace the services: ' + reason)
    ok, error, interruption = replace_and_smoke(record, target['commit'], tag, running, db_version)
    record = finish(record, 'succeeded' if ok else 'failed', error)
    if interruption:
        raise interruption
    if not ok:
        raise RuntimeError(f'{error}\nRestore the pre-rollback backup {backup_name} in the drill and follow '
                           'docs/research-backup.md')
    return record


def adopt():
    """First record of a new deployment directory: the containers already running, their images tagged
    pre-ledger so they stay recoverable. Builds and replaces nothing."""
    require_home()
    with deployment_lock():
        if read_ledger():
            raise Refused('The deployment record already has entries; adopt only starts an empty record')
        refuse_if([p for p in guard_problems(containers=False) if not p.startswith('No deployment record')], 'adopt')
        services = running_services(PROJECT)
        images = {}
        for name, info in services.items():
            if name != 'db':
                images.setdefault(image_kind(name), set()).add(info['image_id'])
        if any(len(ids) > 1 for ids in images.values()):
            raise Refused('Running app services use different images; stop or fix them before adopting')
        images = {kind: ids.pop() for kind, ids in images.items()}
        for kind, image in images.items():
            run(['docker', 'tag', image, f'{IMAGES[kind]}:{PRE_LEDGER}'])
        version = alembic_version(services['db']['container']) if 'db' in services else None
        prefect = (run(['docker', 'exec', services['api']['container'], 'python', '-c',
                        'import prefect; print(prefect.__version__)'], text=True).strip() if 'api' in services else None)
        return append_record({
            'kind': 'adopt', 'outcome': 'succeeded', 'error': None, 'commit': git_head(), 'tag': PRE_LEDGER,
            'images': images, 'rebuilt': False, 'alembic_before': version, 'alembic_after': version,
            'alembic_head': version, 'migrations': None, 'contract_revisions': None, 'prefect_version': prefect,
            'backup': None, 'contract_boundary': False, 'replaced': True, 'services': services,
            'note': 'Services predate the deployment record; commit is this checkout, not the source of the images',
            'started_at': utc_now(), 'finished_at': utc_now()})


def brief(record):
    if record is None:
        return None
    return {key: record.get(key) for key in ('seq', 'kind', 'outcome', 'commit', 'tag', 'backup', 'finished_at')}


def status():
    """Read-only: what runs, what the record says and every difference between them."""
    ledger = read_ledger()
    services = running_services(PROJECT)
    report = {'directory': str(ROOT), 'marker': json.loads(HOME_FILE.read_text(encoding='utf-8')) if HOME_FILE.exists() else None,
              'head': git_head(), 'deployed': brief(current_record(ledger)), 'latest_record': brief(ledger[-1] if ledger else None),
              'records': len(ledger),
              'services': {name: {k: info[k] for k in ('container', 'image_id', 'revision')} for name, info in services.items()},
              'alembic_version': alembic_version(services['db']['container']) if 'db' in services else None}
    if not ledger:
        report['note'] = 'No deployment record yet'
    report['problems'] = guard_problems()
    report['public_site'] = public_site.Records(ROOT).overview()
    return report


def check():
    """Read-only: secrets format, Compose rules for the deployed tag, and every guard problem."""
    current = current_record(read_ledger())
    report = validate(current['tag'] if current else PLACEHOLDER_TAG)
    report['deployed'] = brief(current)
    report['problems'] = guard_problems()
    return report


# --- Existing operations ---

def protected_snapshot():
    names = run(['docker', 'ps', '-a', '--format', '{{.Names}}'], text=True).splitlines()
    names = sorted(n for n in names if n.startswith(PROTECTED) and not n.startswith(PROJECT + '-'))
    records = json.loads(run(['docker', 'inspect', *names], text=True)) if names else []
    return {r['Name']: {'id': r['Id'], 'image': r['Image'],
                       'started_at': r['State']['StartedAt'], 'restarts': r['RestartCount'],
                       'mounts': sorted([[m['Source'], m['Destination'], m['RW']] for m in r['Mounts']]),
                       'ports': r['HostConfig']['PortBindings']} for r in records}


def running_containers():
    """Running containers as name -> (Compose project, published host ports)."""
    lines = run(['docker', 'ps', '--format', '{{.Names}}\t{{.Label "com.docker.compose.project"}}\t{{.Ports}}'],
                text=True).splitlines()
    containers = {}
    for line in filter(None, lines):
        name, project, ports = (line.split('\t') + ['', ''])[:3]
        containers[name] = (project, {int(p) for p in re.findall(r':(\d+)->', ports)})
    return containers


def listening_ports():
    found = set()
    for port, _ in PORTS.values():
        with socket.socket() as probe:
            if probe.connect_ex(('127.0.0.1', port)) == 0:
                found.add(port)
    return found


def exclusion_conflicts(containers, listening, ports):
    """The research service and the original service share 3010/8010/4201 and must never run together.
    Only report conflicts; stopping the original service is the maintainer's decision."""
    conflicts = []
    legacy = sorted(name for name, (project, _) in containers.items() if project == LEGACY_PROJECT)
    if legacy:
        conflicts.append('Original service still running: ' + ', '.join(legacy))
    own = set().union(*[published for project, published in containers.values() if project == PROJECT])
    for port in ports:
        if port in listening and port not in own:
            holders = sorted(name for name, (_, published) in containers.items() if port in published)
            conflicts.append(f'Port {port} occupied by ' + (', '.join(holders) or 'a non-Docker process'))
    return conflicts


def shared_origin_conflicts():
    """Checked before every action that starts, replaces or rolls back production services, including the scheduler."""
    return exclusion_conflicts(running_containers(), listening_ports(), [port for port, _ in PORTS.values()])


def verify_protected(before):
    after = protected_snapshot()
    if after != before:
        folder = ROOT / '.work/research-lab'
        folder.mkdir(parents=True, exist_ok=True)
        (folder / 'isolation-difference.json').write_text(
            json.dumps({'before': before, 'after': after}, indent=2), encoding='utf-8')
        raise RuntimeError('Existing service fingerprint changed; inspect safe isolation-difference.json')


def database_snapshot(container, database):
    def sql(statement):
        return run(['docker', 'exec', container, 'psql', '-U', 'industry', '-d', database,
                    '-At', '-v', 'ON_ERROR_STOP=1', '-c', statement], text=True).strip()
    tables = sql("SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY tablename").splitlines()
    if any(not re.fullmatch('[a-z_][a-z_0-9]*', t) for t in tables):
        raise ValueError('Unexpected table identifier')
    return {t: sql(f"SELECT count(*) || ':' || md5(coalesce(string_agg(row_to_json(t)::text, '' "
                   f"ORDER BY row_to_json(t)::text), '')) FROM public.\"{t}\" t") for t in tables}


def restore(source, database, tag):
    if source not in {'industryflow-reading-db', 'industryflow-db-1'} or not re.fullmatch('[a-z_]+', database):
        raise ValueError('Only explicit existing IndustryFlow databases may be backup sources')
    before = protected_snapshot()
    source_data = database_snapshot(source, database)
    folder = ROOT / '.work/research-lab'
    folder.mkdir(parents=True, exist_ok=True)
    backup = folder / ('source-' + time.strftime('%Y%m%d-%H%M%S') + '.dump')
    # Direct binary stream: PowerShell must never decode the custom dump.
    with backup.open('xb') as output:
        process = subprocess.run(['docker', 'exec', source, 'pg_dump', '-U', 'industry',
                                  '-d', database, '-Fc'], stdout=output, stderr=subprocess.PIPE)
    if process.returncode:
        raise RuntimeError('Source pg_dump failed')
    compose('up', '-d', '--wait', 'db', tag=tag)
    target = compose('ps', '-q', 'db', tag=tag).decode().strip()
    if database_snapshot(target, 'industry_research'):
        raise ValueError('Target database is not empty; preserved without restore')
    compose('cp', str(backup), 'db:/tmp/research-restore.dump', tag=tag)
    compose('exec', '-T', 'db', 'pg_restore', '-U', 'industry', '-d', 'industry_research',
            '--no-owner', '--no-privileges', '--exit-on-error', '/tmp/research-restore.dump', tag=tag)
    target_data = database_snapshot(target, 'industry_research')
    if target_data != source_data:
        raise RuntimeError('Restored data does not match backup source')
    verify_protected(before)
    report = {'source': source, 'source_database': database, 'target_database': 'industry_research',
              'backup_sha256': hashlib.sha256(backup.read_bytes()).hexdigest(),
              'tables': target_data, 'protected_services_unchanged': True,
              'protected_services': before}
    (folder / 'restore.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    return report


BACKUP_ROOT = ROOT / 'backups/research'
STAMP = re.compile(r'\d{8}T\d{6}Z')
GIT_REPO = '/home/app/research-git/repository.git'
ASSET_DIR = '/home/app/research-assets'
PREFECT_DB = 'prefect'
# Prefect's observability data: no table points at them and they hold most of the database. Only their rows
# are left out; the schema stays, so Prefect runs on the restored database (design D1).
PREFECT_EXCLUDED = ('log', 'events', 'event_resources')
PREFECT_COUNTED = ('deployment', 'work_pool', 'flow_run')
PREFECT_STATE = ("SELECT json_build_object('alembic_version', (SELECT version_num FROM public.alembic_version)"
                 + ''.join(f", '{table}', (SELECT count(*) FROM public.{table})" for table in PREFECT_COUNTED) + ')')
PREFECT_DUMP_PATH = '/tmp/prefect-backup.dump'


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def db_inventory(container, database='industry_research'):
    """Per-table row count and content md5 for the research and public schemas, plus the active head."""
    def sql(statement):
        return run(['docker', 'exec', container, 'psql', '-U', 'industry', '-d', database,
                    '-At', '-v', 'ON_ERROR_STOP=1', '-c', statement], text=True).strip()
    tables = sql("SELECT schemaname || '.' || tablename FROM pg_tables "
                 "WHERE schemaname IN ('public', 'research') ORDER BY 1").splitlines()
    if any(not re.fullmatch(r'(public|research)\.[a-z_][a-z_0-9]*', t) for t in tables):
        raise ValueError('Unexpected table identifier')
    inventory = {}
    for table in tables:
        schema, name = table.split('.')
        inventory[table] = sql(f"SELECT count(*) || ':' || md5(coalesce(string_agg(row_to_json(t)::text, '' "
                               f"ORDER BY row_to_json(t)::text), '')) FROM \"{schema}\".\"{name}\" t")
    head = sql("SELECT h.release_id || '|' || h.generation || '|' || r.content_hash || '|' || r.git_commit "
               "FROM research.release_head h JOIN research.research_releases r USING (release_id)")
    return inventory, dict(zip(('release_id', 'generation', 'content_hash', 'git_commit'), head.split('|')))


def prefect_state(container):
    """Prefect's own migration version and its deployment, work pool and flow run counts."""
    return json.loads(psql(container, PREFECT_STATE, PREFECT_DB))


def dump_prefect(container):
    """The prefect database without its observability rows, and the state the dump holds. Prefect writes every
    minute, so one psql session exports its snapshot, reads the state in it and has pg_dump import it: the
    manifest then describes exactly what the dump contains."""
    command = ['pg_dump', '-U', 'industry', '-d', PREFECT_DB, '-Fc', '--snapshot="$PREFECT_SNAPSHOT"',
               *[f'--exclude-table-data={table}' for table in PREFECT_EXCLUDED], '-f', PREFECT_DUMP_PATH]
    script = '\n'.join([
        'BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;',
        'SELECT pg_export_snapshot() AS snapshot \\gset',
        '\\setenv PREFECT_SNAPSHOT :snapshot',
        PREFECT_STATE + ';',
        '\\! ' + ' '.join(command),
        # \! never fails psql by itself; PostgreSQL 16 reports the command's result in SHELL_ERROR.
        '\\if :SHELL_ERROR',
        "DO $$BEGIN RAISE EXCEPTION 'pg_dump of the prefect database failed'; END$$;",
        '\\endif',
        'COMMIT;', ''])
    state = run(['docker', 'exec', '-i', container, 'psql', '-X', '-q', '-At', '-v', 'ON_ERROR_STOP=1',
                 '-U', 'industry', '-d', PREFECT_DB], input=script.encode())
    try:
        dump = run(['docker', 'exec', container, 'cat', PREFECT_DUMP_PATH])
    finally:
        run(['docker', 'exec', container, 'rm', '-f', PREFECT_DUMP_PATH])
    return dump, json.loads(state.decode().strip())


def remove_folder(folder):
    for item in folder.iterdir():
        item.unlink()
    folder.rmdir()


def remove_partial(root):
    """Folders left by a backup that was killed mid-way. Called with the lock held, so none is being written."""
    leftovers = sorted(f for f in root.glob('*.partial') if f.is_dir()) if root.exists() else []
    for folder in leftovers:
        remove_folder(folder)
    return [folder.name for folder in leftovers]


def copy_verified(folder, target, files):
    """Copy into <target>.partial, verify every file, then rename: an interrupted copy is never a backup."""
    partial = target.with_name(target.name + '.partial')
    partial.mkdir(parents=True)
    for name, digest in files.items():
        (partial / name).write_bytes((folder / name).read_bytes())
        if sha256_file(partial / name) != digest:
            raise RuntimeError(f'Secondary copy of {name} does not match')
    partial.rename(target)


def is_boundary(folder):
    try:
        return bool(json.loads((folder / 'manifest.json').read_text(encoding='utf-8')).get('rollback_boundary'))
    except (OSError, ValueError):
        return True  # an unreadable manifest is left alone


def prune(root, keep_days, now):
    removed = []
    for folder in sorted(root.iterdir()) if root.exists() else []:
        # Only complete, script-named backups are eligible; rollback boundaries and anything else are left alone.
        if (folder.is_dir() and STAMP.fullmatch(folder.name) and (folder / 'manifest.json').exists()
                and not is_boundary(folder)):
            created = calendar.timegm(time.strptime(folder.name, '%Y%m%dT%H%M%SZ'))
            if now - created > keep_days * 86400:
                for item in folder.iterdir():
                    item.unlink()
                folder.rmdir()
                removed.append(folder.name)
    return removed


def log_backup(stamp, status, seconds):
    BACKUP_ROOT.mkdir(parents=True, exist_ok=True)
    with (BACKUP_ROOT / 'backup-log.jsonl').open('a', encoding='utf-8') as log:
        log.write(json.dumps({'stamp': stamp, 'status': status, 'seconds': seconds}) + '\n')


def backup(secondary=None, keep_days=30, *, tag, boundary=(), prefect_boundary=False):
    """Daily and pre-deploy backup: DB dump, Prefect's own database, roles without passwords, managed Git refs,
    assets and the active release. The caller holds deployments/.lock. A pre-deploy backup that precedes contract
    migrations (boundary) or a Prefect version change is the rollback boundary and is never pruned."""
    before = protected_snapshot()
    started = time.time()
    stamp = time.strftime('%Y%m%dT%H%M%SZ', time.gmtime(started))
    removed_partial = {str(root): remove_partial(root) for root in [BACKUP_ROOT, *([Path(secondary)] if secondary else [])]}
    # Written as <stamp>.partial and renamed when complete, so a killed run never looks like a backup.
    folder = BACKUP_ROOT / (stamp + '.partial')
    folder.mkdir(parents=True)
    status = 'failed'
    try:
        db = compose('ps', '-q', 'db', tag=tag).decode().strip()
        if not db:
            raise RuntimeError('Research DB is not running; nothing backed up')
        for attempt in range(3):
            inventory, head = db_inventory(db)
            # Direct binary capture: the custom dump never passes through a text decoder.
            (folder / 'database.dump').write_bytes(compose('exec', '-T', 'db', 'pg_dump', '-U', 'industry',
                                                           '-d', 'industry_research', '-Fc', tag=tag))
            if db_inventory(db)[0] == inventory:
                break
        else:
            raise RuntimeError('Database kept changing during backup; retry when writes are idle')
        # No before/after comparison: the state is read in the dump's own snapshot.
        prefect_dump, prefect = dump_prefect(db)
        (folder / 'prefect.dump').write_bytes(prefect_dump)
        (folder / 'roles.sql').write_bytes(compose('exec', '-T', 'db', 'pg_dumpall', '-U', 'industry',
                                                   '--roles-only', '--no-role-passwords', tag=tag))
        tool = ('run', '--rm', '--no-deps', '-T', 'initialize')
        (folder / 'git.bundle').write_bytes(compose(*tool, 'git', '-C', GIT_REPO, 'bundle', 'create', '-', '--all', tag=tag))
        refs = compose(*tool, 'git', '-C', GIT_REPO, 'show-ref', tag=tag).decode().splitlines()
        (folder / 'assets.tar').write_bytes(compose(*tool, 'tar', '-C', ASSET_DIR, '-cf', '-', '.', tag=tag))
        files = {name: sha256_file(folder / name)
                 for name in ('database.dump', 'prefect.dump', 'roles.sql', 'git.bundle', 'assets.tar')}
        api = running_services(PROJECT).get('api') or {}
        manifest = {'created_at': stamp, 'duration_seconds': round(time.time() - started, 1), 'files': files,
                    'sizes': {name: (folder / name).stat().st_size for name in files}, 'active_release': head,
                    'tables': inventory, 'git_refs': refs, 'api_image': api.get('image_id'),
                    'api_revision': api.get('revision'), 'alembic_version': alembic_version(db),
                    'prefect': {**prefect, 'excluded_table_data': list(PREFECT_EXCLUDED)},
                    'rollback_boundary': bool(boundary) or prefect_boundary, 'contract_revisions': list(boundary),
                    'prefect_boundary': prefect_boundary,
                    'excluded': 'Environment secrets (.env.research) are backed up separately; the DB includes the owner password hash.'}
        (folder / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
        files['manifest.json'] = sha256_file(folder / 'manifest.json')
        folder = folder.rename(BACKUP_ROOT / stamp)
        result = {'backup': str(folder), 'release_id': head['release_id'], 'files': files,
                  'removed_partial': {root: names for root, names in removed_partial.items() if names}}
        if secondary:
            copy_verified(folder, Path(secondary) / stamp, files)
            result['secondary'] = str(Path(secondary) / stamp)
        result['pruned'] = {str(root): prune(root, keep_days, started)
                            for root in [BACKUP_ROOT, *([Path(secondary)] if secondary else [])]}
        verify_protected(before)
        result['protected_services_unchanged'] = True
        status = 'ok'
        return result
    except Exception as error:
        status = 'failed: ' + str(error)[:500]
        # Remove only this run's folder so it is never mistaken for a backup.
        remove_folder(folder)
        raise
    finally:
        log_backup(stamp, status, round(time.time() - started, 1))


def snapshot_command(folder, release_id=None):
    """Export from the running API image; the container sees only the output folder, never the host checkout."""
    if release_id and not re.fullmatch('[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', release_id):
        raise ValueError('Use a full research release ID')
    command = ['run', '--rm', '--no-deps', '-T', '-v', Path(folder).resolve().as_posix() + ':/export',
               'api', 'python', '-m', 'app.public_snapshot', '--out', '/export']
    return command + (['--release-id', release_id] if release_id else [])


def public_snapshot(release_id=None, *, tag):
    folder = ROOT / 'public-snapshot'
    folder.mkdir(exist_ok=True)
    output = compose(*snapshot_command(folder, release_id), tag=tag).decode('utf-8', errors='replace')
    result = json.loads(output.strip().splitlines()[-1])
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
    from app.public_snapshot import leak_findings
    # The container already scanned its own environment; this pass uses the host's secret file as well.
    pairs = dict(line.split('=', 1) for line in ENV_FILE.read_text(encoding='utf-8').splitlines() if '=' in line and not line.startswith('#'))
    findings = leak_findings(folder / result['folder'], [pairs[key] for key in SECRET_KEYS if pairs.get(key)])
    if findings:
        raise RuntimeError('Snapshot contains private content:\n' + '\n'.join(findings[:50]))
    return {'folder': str(folder / result['folder']), 'published_at': result['published_at'], 'counts': result['counts']}


def refuse_during_rollback(what):
    if current_record(read_ledger()).get('kind') == 'rollback':
        # After a rollback the legacy map tables still hold the newer version's import.
        raise Refused(f'Refusing to export {what} during a rollback: the map tables and the '
                      'running code differ in version; deploy again first (docs/research-deployment.md)')


# --- Public site (docs/public-snapshot.md) ---

def events_command(folder, release_id):
    """Export recent events from the running API image; like snapshot_command it sees only the output folder."""
    return ['run', '--rm', '--no-deps', '-T', '-v', Path(folder).resolve().as_posix() + ':/export',
            'api', 'python', '-m', 'app.public_events', '--release-id', release_id, '--out', '/export']


def export_events(records, compose_fn, tag, release_id):
    path = records.export
    path.parent.mkdir(parents=True, exist_ok=True)
    output = compose_fn(*events_command(path.parent, release_id), tag=tag).decode('utf-8', errors='replace')
    exported = public_site.read_export(path, release_id)
    if not exported or exported['exported_at'] != json.loads(output.strip().splitlines()[-1])['exported_at']:
        raise RuntimeError('The events file on disk is not the one the container reported')
    return exported


def site_folder(site):
    """Only a saved site output of this deployment directory: public-snapshot/<release_id>-site."""
    folder = Path(site).resolve()
    if folder.parent != (ROOT / 'public-snapshot').resolve():
        raise Refused(f'--site must be a folder directly inside {ROOT / "public-snapshot"} (docs/public-snapshot.md)')
    return folder


def publisher(records):
    credentials_file = ROOT / '.env.public-site'
    credentials = public_site.read_credentials(credentials_file)
    pairs = env_pairs() if ENV_FILE.exists() else {}
    return public_site.Publisher(
        records, public_site.Wrangler(ROOT / 'tools/wrangler', credentials, functools.partial(run, redact_files=(credentials_file,))),
        secrets=[*credentials.values(), *(pairs[key] for key in SECRET_KEYS if pairs.get(key))],
        redact=lambda message: redact(message, credentials_file))


def publish_site(action, site=None, disable=None, enable=None):
    """public-site-deploy and public-events-update; every run ends as one line of deployments/public-events-log.jsonl."""
    require_home()
    records, daily = public_site.Records(ROOT), action == 'public-events-update'
    with records.recorded(action, lambda message: redact(message, ROOT / '.env.public-site')) as entry:
        # The scheduled task is stopped after 1 hour, so like the backup it waits for the lock 30 minutes at most.
        with deployment_lock(wait_seconds=BACKUP_LOCK_WAIT if daily else 0):
            if disable:
                # Taking a source down needs no container and no guard: it must work during a rollback or an outage.
                entry['disable'] = disable
                records.change_disabled(disable=disable)
                try:
                    publisher(records).withdraw(entry)
                except Exception as error:
                    raise RuntimeError(f'停用清單已儲存，但公開網站還沒更新；排除下列問題後重新執行同一個指令：\n{error}') from error
                return entry
            publishing = publisher(records)
            if daily and not enable and publishing.skip(entry):
                return entry
            tag, _ = deployed_version(action)
            refuse_during_rollback('public events')
            export = functools.partial(export_events, records, compose, tag)
            if daily:
                if enable:
                    entry['enable'] = enable
                    records.change_disabled(enable=enable)
                publishing.update(entry, export)
            else:
                base = public_site.describe_site(site_folder(site), current_record(read_ledger())['commit'])
                publishing.deploy_site(entry, base, export)
    return entry


ACTIONS = ['setup', 'check', 'status', 'init-home', 'adopt', 'deploy', 'rollback', 'up', 'start', 'stop',
           'scheduler-start', 'reader-start', 'reader-stop', 'restore', 'seed-git', 'bootstrap', 'backup',
           'public-snapshot', 'public-site-deploy', 'public-events-update']


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('action', choices=ACTIONS)
    parser.add_argument('--commit', help='deploy: a commit on the first-parent chain of origin/main; '
                                         'seed-git, bootstrap: a commit reachable from HEAD (default HEAD)')
    parser.add_argument('--to', type=int, help='rollback: the deployment record seq to return to (see status)')
    parser.add_argument('--force', action='store_true', help='deploy, rollback: interrupt running Prefect flow runs')
    parser.add_argument('--allow-contract', action='store_true',
                        help='deploy: apply contract migrations; the pre-deploy backup becomes the rollback boundary')
    parser.add_argument('--recreate-db', action='store_true',
                        help='deploy: recreate the db container from this directory (first deploy only; brief full outage)')
    parser.add_argument('--handover', help=argparse.SUPPRESS)
    parser.add_argument('--handover-backup', help=argparse.SUPPRESS)
    parser.add_argument('--release-id', help='public-snapshot: the published release to export (default: the current one)')
    parser.add_argument('--site', help='public-site-deploy: the saved site output, public-snapshot/<release_id>-site')
    parser.add_argument('--disable', metavar='SOURCE', help='public-events-update: stop publishing one event source, or all')
    parser.add_argument('--enable', metavar='SOURCE', help='public-events-update: publish a disabled event source again, or all')
    parser.add_argument('--secondary', help='second storage device for the verified backup copy '
                                            '(deploy, rollback: default from deployments/home.json)')
    parser.add_argument('--keep-days', type=int, default=30)
    parser.add_argument('--source-container', default='industryflow-reading-db')
    parser.add_argument('--source-database', default='industry_reading')
    return parser


def main():
    args = build_parser().parse_args()
    if args.action == 'up':
        raise SystemExit('up no longer builds or replaces services. Deploy a merged commit with\n'
                         '  python scripts/research_lab.py deploy --commit <sha>\n'
                         'and start stopped services with start (docs/research-deployment.md).')
    if args.action in ('deploy', 'rollback') and not (args.commit if args.action == 'deploy' else args.to):
        build_parser().error('deploy needs --commit; rollback needs --to')
    if bool(args.site) != (args.action == 'public-site-deploy'):
        build_parser().error('public-site-deploy needs --site; no other action takes it')
    if (args.disable or args.enable) and args.action != 'public-events-update' or args.disable and args.enable:
        build_parser().error('--disable or --enable, one at a time, belong to public-events-update')
    if args.action in ('public-site-deploy', 'public-events-update') and (args.commit or args.release_id):
        build_parser().error(f'{args.action} takes no --commit or --release-id: both come from the registered site')
    if args.action == 'setup':
        setup()
        report = {'setup': 'ok', 'env_file': str(ENV_FILE)}
    elif args.action == 'check':
        report = check()
    elif args.action == 'status':
        report = status()
    elif args.action == 'init-home':
        report = init_home(args.secondary)
    elif args.action == 'adopt':
        report = adopt()
    elif args.action in ('deploy', 'rollback') and args.handover:
        # A target script that refuses before changing anything exits REFUSED_EXIT, so the parent writes no record.
        try:
            report = (deploy_target(args.commit, args.handover, args.secondary, args.force, args.allow_contract,
                                    args.recreate_db) if args.action == 'deploy' else
                      rollback_target(args.to, args.handover, args.handover_backup, args.force))
        except Refused as refusal:
            print(refusal, file=sys.stderr)
            raise SystemExit(REFUSED_EXIT)
    elif args.action == 'deploy':
        return deploy(args.commit, args.secondary, args.force, args.allow_contract, args.recreate_db)
    elif args.action == 'rollback':
        return rollback(args.to, args.secondary, args.force)
    elif args.action in ('public-site-deploy', 'public-events-update'):
        report = publish_site(args.action, args.site, args.disable, args.enable)
    elif args.action == 'backup':
        try:
            with production('backup') as (tag, report):
                report['result'] = backup(args.secondary, args.keep_days, tag=tag)
        except Refused as refusal:
            if HOME_FILE.exists():
                log_backup(time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()), 'refused: ' + str(refusal)[:500], 0)
            raise
    else:
        with production(args.action) as (tag, report):
            before = protected_snapshot()
            # restore is left out on purpose: its source is the running original service's database.
            if args.action in ('start', 'scheduler-start', 'reader-start'):
                refuse_if(shared_origin_conflicts(), args.action)
            if args.action == 'start':
                compose('start', 'api', 'web', tag=tag)
            elif args.action == 'stop':
                # Release every shared port (and stop fetching) so the original service can take the origin back.
                compose('--profile', 'scheduler', '--profile', 'reader', 'stop', 'reader', 'worker', 'prefect', 'web', 'api', tag=tag)
            elif args.action == 'scheduler-start':
                start_scheduler(compose, tag)
            elif args.action == 'reader-start':
                compose('--profile', 'reader', 'up', '-d', '--no-deps', '--wait', 'reader', tag=tag)
            elif args.action == 'reader-stop':
                compose('--profile', 'reader', 'stop', 'reader', tag=tag)
            elif args.action == 'seed-git':
                commit = resolve_commit(args.commit or 'HEAD')
                folder = ROOT / '.work/research-lab'
                folder.mkdir(parents=True, exist_ok=True)
                bundle = folder / ('seed-' + commit + '.bundle')
                # HEAD is a named ref and retains the selected ancestor; a bare object ID
                # by itself is not a valid bundle inclusion ref on every Git version.
                if run(['git', 'merge-base', '--is-ancestor', commit, 'HEAD'], cwd=ROOT) != b'':
                    raise ValueError('Seed commit must be reachable from HEAD')
                run(['git', 'bundle', 'create', str(bundle), 'HEAD'], cwd=ROOT)
                output = compose('run', '--rm', '--no-deps', '-T', 'initialize', 'python', '-m', 'app.research_git',
                                 'seed', '--commit', commit, input=bundle.read_bytes(), tag=tag)
                report['managed_git'] = output.decode().strip()
            elif args.action == 'bootstrap':
                commit = resolve_commit(args.commit or 'HEAD')
                # The committed bytes, as for images: the deployment directory's clone converts to CRLF otherwise.
                archive = run(['git', '-c', 'core.autocrlf=false', 'archive', '--format=tar', commit, 'industry-map',
                               'data/company-research.yaml', 'data/theme-indicators.yaml'], cwd=ROOT)
                output = compose('run', '--rm', '--no-deps', '-T', 'initialize', 'python', '-m', 'app.research_compile',
                                 '--commit', commit, '--bootstrap', input=archive, tag=tag)
                result = json.loads(output)
                run(['git', 'update-ref', 'refs/research/releases/' + result['release_id'], commit], cwd=ROOT)
                folder = ROOT / '.work/research-lab'
                folder.mkdir(parents=True, exist_ok=True)
                (folder / 'bootstrap.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
                report['result'] = {key: value for key, value in result.items() if key != 'search_plans'}
            elif args.action == 'public-snapshot':
                refuse_during_rollback('a public snapshot')
                report['result'] = public_snapshot(args.release_id, tag=tag)
            elif args.action == 'restore':
                result = restore(args.source_container, args.source_database, tag)
                report['restored_tables'] = {k: int(v.split(':')[0]) for k, v in result['tables'].items()}
            verify_protected(before)
            report['protected_services_unchanged'] = True
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
