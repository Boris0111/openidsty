"""The public site's event file, disabled sources and staged copy (openspec change publish-public-events, D2-D5).
Temporary folders only: no Docker, wrangler, network or deployment directory."""
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import public_site as site
import research_lab as lab

RELEASE = '11111111-2222-4333-8444-555555555555'
NOW = datetime(2026, 12, 25, 4, 0, tzinfo=timezone.utc)
COMMIT = 'c' * 40
NONE_DISABLED = {'all': False, 'sources': []}


def event(number, days=1, nature='report', **changes):
    return {'title': f'事件 {number}', 'url': f'https://example.com/{number}', 'source_name': '科技新報',
            'source_nature': nature, 'published_at': (NOW - timedelta(days=days)).isoformat(), 'published_precision': 'minute',
            'date_semantics': 'publication',
            'links': [{'id': 'segment-power', 'kind': 'segment', 'name': '電源', 'relevance': 'direct'}], **changes}


def export(**changes):
    """Two sources: `alpha` fetched later than `beta`, each with one report, and `beta` with one rumor."""
    return {'schema_version': 1, 'release_id': RELEASE, 'exported_at': NOW.isoformat(), 'window_days': 60, 'skipped': {},
            'sources': {'alpha': {'name': 'Alpha', 'last_success': (NOW - timedelta(hours=1)).isoformat(),
                                  'reported': [event(1, days=3)], 'observations': []},
                        'beta': {'name': 'Beta', 'last_success': (NOW - timedelta(hours=5)).isoformat(),
                                 'reported': [event(2, days=2)], 'observations': [event(3, nature='rumor')]}}, **changes}


def make_site(folder, release=RELEASE, build='build-a', events=True):
    """The files a build:static output always has."""
    files = {'index.html': '<html>map</html>', '404.html': '<html>404</html>', '_headers': '/*\n  X-Frame-Options: DENY\n',
             f'_next/static/{build}/_buildManifest.js': f'self.__BUILD="{build}"',
             f'snapshot/{release}/manifest.json': json.dumps({'release_id': release}),
             **({'events.html': '<html>events</html>'} if events else {})}
    for name, text in files.items():
        path = Path(folder) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
    return Path(folder)


class TemporaryFolder(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()


class ComposeTests(unittest.TestCase):
    def test_enabled_sources_are_merged_newest_first(self):
        feed = site.compose_feed(export(), NONE_DISABLED, NOW)
        self.assertEqual([item['title'] for item in feed['reported']], ['事件 2', '事件 1'])
        self.assertEqual([item['title'] for item in feed['observations']], ['事件 3'])
        self.assertEqual((feed['release_id'], feed['paused']), (RELEASE, False))
        self.assertEqual(feed['as_of'], export()['sources']['alpha']['last_success'])
        self.assertEqual(json.loads(site.encode_feed(feed, NOW)), feed)

    def test_one_disabled_source_leaves_with_its_events_and_its_time(self):
        feed = site.compose_feed(export(), {'all': False, 'sources': ['alpha']}, NOW)
        self.assertEqual([item['title'] for item in feed['reported']], ['事件 2'])
        self.assertEqual(feed['as_of'], export()['sources']['beta']['last_success'])
        self.assertNotIn('事件 1', site.encode_feed(feed, NOW).decode('utf-8'))

    def test_every_source_disabled_gives_a_paused_file(self):
        for disabled in ({'all': True, 'sources': []}, {'all': False, 'sources': ['alpha', 'beta']}):
            feed = site.compose_feed(export(), disabled, NOW)
            self.assertEqual(feed, site.paused_feed(RELEASE))
            self.assertTrue(json.loads(site.encode_feed(feed, NOW))['paused'])

    def test_enabled_sources_without_reports_fail(self):
        quiet = export()
        for source in quiet['sources'].values():
            source['reported'] = []
        for value in (quiet, export(sources={})):
            with self.assertRaisesRegex(site.PublicSiteError, '沒有任何事件'):
                site.compose_feed(value, NONE_DISABLED, NOW)

    def test_no_rumors_is_fine(self):
        value = export()
        value['sources']['beta']['observations'] = []
        self.assertEqual(site.compose_feed(value, NONE_DISABLED, NOW)['observations'], [])

    def test_events_that_left_the_window_since_the_export_are_dropped(self):
        later = NOW + timedelta(days=58)
        feed = site.compose_feed(export(), NONE_DISABLED, later)
        self.assertEqual([item['title'] for item in feed['reported']], ['事件 2'])
        site.encode_feed(feed, later)

    def test_a_field_outside_the_public_format_is_refused_by_name(self):
        value = export()
        value['sources']['alpha']['reported'][0]['excerpt'] = '內文片段'
        with self.assertRaisesRegex(site.PublicSiteError, 'excerpt'):
            site.encode_feed(site.compose_feed(value, NONE_DISABLED, NOW), NOW)


class ReadExportTests(TemporaryFolder):
    def test_only_an_export_of_the_same_release_and_format_is_used(self):
        path = self.root / 'export.json'
        self.assertIsNone(site.read_export(path, RELEASE))
        path.write_text(json.dumps(export()), encoding='utf-8')
        self.assertEqual(site.read_export(path, RELEASE), export())
        self.assertIsNone(site.read_export(path, RELEASE.replace('1', '2')))
        for broken in ('{"schema_version": 1', '[]', json.dumps(export(schema_version=2)), json.dumps(export(sources=['alpha'])),
                       json.dumps(export(sources={'alpha': {'reported': []}}))):
            path.write_text(broken, encoding='utf-8')
            self.assertIsNone(site.read_export(path, RELEASE), broken)


class DisabledTests(TemporaryFolder):
    KNOWN = {'alpha', 'beta', 'gamma'}

    def test_sources_are_disabled_and_enabled_one_at_a_time(self):
        one = site.adjust_disabled(NONE_DISABLED, self.KNOWN, disable='alpha')
        self.assertEqual(one, {'all': False, 'sources': ['alpha']})
        two = site.adjust_disabled(one, self.KNOWN, disable='beta')
        self.assertEqual(two['sources'], ['alpha', 'beta'])
        self.assertEqual(site.adjust_disabled(two, self.KNOWN, enable='alpha')['sources'], ['beta'])

    def test_all_covers_sources_approved_later(self):
        everything = site.adjust_disabled({'all': False, 'sources': ['alpha']}, self.KNOWN, disable='all')
        self.assertEqual(everything, {'all': True, 'sources': []})
        self.assertEqual(site.adjust_disabled(everything, self.KNOWN, disable='beta'), everything)
        self.assertEqual(site.adjust_disabled(everything, self.KNOWN, enable='all'), NONE_DISABLED)

    def test_enabling_one_source_keeps_the_rest_off(self):
        self.assertEqual(site.adjust_disabled({'all': True, 'sources': []}, self.KNOWN, enable='beta'),
                         {'all': False, 'sources': ['alpha', 'gamma']})

    def test_a_mistyped_source_is_refused(self):
        for change in ({'disable': 'alhpa'}, {'enable': 'alhpa'}):
            with self.assertRaisesRegex(site.PublicSiteError, 'alhpa.*alpha、beta、gamma'):
                site.adjust_disabled(NONE_DISABLED, self.KNOWN, **change)

    def test_an_unreadable_list_never_counts_as_empty(self):
        path = self.root / 'public-events.json'
        self.assertEqual(site.read_disabled(path), NONE_DISABLED)
        site.write_json(path, {'all': False, 'sources': ['alpha']})
        self.assertEqual(site.read_disabled(path), {'all': False, 'sources': ['alpha']})
        for broken in ('', '{}', '{"all": "no", "sources": []}', '{"all": false, "sources": [1]}', '{"all": false, "sources": null}'):
            path.write_text(broken, encoding='utf-8')
            with self.assertRaises(site.PublicSiteError):
                site.read_disabled(path)

    def test_source_ids_match_the_reviewed_file(self):
        path = ROOT / 'data/public-event-sources.yaml'
        listed = yaml.safe_load(path.read_text(encoding='utf-8'))
        self.assertEqual(site.approved_sources(path), {entry['id'] for entry in listed['approved']})
        self.assertTrue(listed['pending'])


class StageTests(TemporaryFolder):
    def setUp(self):
        super().setUp()
        self.folder = make_site(self.root / 'base')
        self.base = site.describe_site(self.folder, COMMIT)
        self.staging = self.root / 'staging'
        self.content = site.encode_feed(site.compose_feed(export(), NONE_DISABLED, NOW), NOW)

    def test_the_event_file_is_the_only_difference(self):
        expected = site.stage(self.base, self.content, self.staging)
        staged = site.inventory(self.staging)
        self.assertEqual(expected, staged)
        self.assertEqual(site.differences(self.base['files'], staged), ['多出 feed/events.json'])
        self.assertEqual(staged['feed/events.json'], hashlib.sha256(self.content).hexdigest())
        self.assertEqual(site.inventory(self.folder), self.base['files'])

    def test_a_leftover_staging_folder_is_replaced(self):
        make_site(self.staging, build='old')
        site.stage(self.base, self.content, self.staging)
        self.assertEqual(site.build_marker(site.inventory(self.staging)), '_next/static/build-a/_buildManifest.js')

    def test_a_site_without_events_is_staged_unchanged(self):
        site.stage(self.base, None, self.staging)
        self.assertEqual(site.inventory(self.staging), self.base['files'])

    def test_a_changed_base_is_refused_with_the_files_named(self):
        def missing(): (self.folder / '404.html').unlink()
        def changed(): (self.folder / 'index.html').write_text('<html>other</html>', encoding='utf-8')
        def added(): (self.folder / 'extra.html').write_text('x', encoding='utf-8')
        for damage, reported in ((missing, '缺少 404.html'), (changed, '內容不同 index.html'), (added, '多出 extra.html')):
            damage()
            with self.assertRaisesRegex(site.PublicSiteError, reported):
                site.stage(self.base, self.content, self.staging)
            self.assertFalse(self.staging.exists())

    def test_a_base_with_an_event_file_is_refused(self):
        (self.folder / 'feed').mkdir()
        (self.folder / 'feed/events.json').write_bytes(self.content)
        with self.assertRaisesRegex(site.PublicSiteError, '多出 feed/events.json'):
            site.stage(self.base, self.content, self.staging)
        with self.assertRaisesRegex(site.PublicSiteError, '含有 feed/'):
            site.describe_site(self.folder, COMMIT)

    def test_a_missing_base_or_edited_registration_is_refused(self):
        with self.assertRaisesRegex(site.PublicSiteError, '無法讀取登記的底稿'):
            site.check_base({**self.base, 'site': str(self.root / 'gone')})
        with self.assertRaisesRegex(site.PublicSiteError, 'digest'):
            site.check_base({**self.base, 'digest': '0' * 64})

    def test_secret_values_and_private_fields_are_refused(self):
        with self.assertRaisesRegex(site.PublicSiteError, 'secret value'):
            site.stage(self.base, self.content, self.staging, ['<html>map</html>'])
        with self.assertRaisesRegex(site.PublicSiteError, 'forbidden field last_success'):
            site.stage(self.base, b'{"last_success": null}', self.staging)

    def test_only_a_static_build_can_be_registered(self):
        self.assertEqual((self.base['release_id'], self.base['commit'], self.base['site']), (RELEASE, COMMIT, str(self.folder)))
        self.assertEqual(self.base['digest'], site.digest(dict(reversed(self.base['files'].items()))))
        self.assertTrue(site.has_event_page(self.base))
        self.assertFalse(site.has_event_page(site.describe_site(make_site(self.root / 'older', events=False), COMMIT)))
        with self.assertRaisesRegex(site.PublicSiteError, '找不到網站輸出'):
            site.describe_site(self.root / 'nowhere', COMMIT)
        (self.root / 'empty').mkdir()
        with self.assertRaisesRegex(site.PublicSiteError, '缺少 index.html.*研究版本.*build manifest'):
            site.describe_site(self.root / 'empty', COMMIT)
        make_site(self.folder, release=RELEASE.replace('1', '2'))
        with self.assertRaisesRegex(site.PublicSiteError, '剛好有一個研究版本'):
            site.describe_site(self.folder, COMMIT)



TOKEN, ACCOUNT = 'T' * 40, 'a1' * 16


def deployment_id(number):
    return f'{number:08x}-0000-4000-8000-000000000000'


class FakeCloudflare:
    """Stands in for wrangler and the public addresses: a deployment serves the files it was given."""

    def __init__(self):
        self.live, self.commits, self.messages, self.current, self.calls = {}, [], [], None, []
        self.deploy_error = self.list_error = None
        self.environment, self.serves_production, self.undeletable, self.others = 'production', True, set(), {}

    def deploy(self, folder, commit, message):
        self.calls.append('deploy')
        if self.deploy_error:
            raise self.deploy_error
        identifier = deployment_id(len(self.commits) + 1)
        self.commits.append(commit)
        self.messages.append(message)
        url = f'https://{identifier[:8]}.industryflow.pages.dev'
        self.live[identifier] = {'url': url, 'files': {path.relative_to(folder).as_posix(): path.read_bytes()
                                                       for path in Path(folder).rglob('*') if path.is_file()}}
        if self.serves_production:
            self.current = identifier
        return {'id': identifier, 'url': url, 'environment': self.environment}

    def deployments(self):
        self.calls.append('list')
        if self.list_error:
            raise self.list_error
        return {**{identifier: item['url'] for identifier, item in self.live.items()}, **self.others}

    def delete(self, identifier):
        self.calls.append(f'delete {int(identifier[:8], 16)}')
        if identifier in self.undeletable:
            raise RuntimeError('node wrangler.js failed (exit 1): locked')
        del self.live[identifier]

    def fetch(self, url):
        origin, path = url.rsplit('.pages.dev/', 1)
        found = self.live.get(self.current) if origin == 'https://industryflow' else next(
            (item for item in self.live.values() if item['url'] == origin + '.pages.dev'), None)
        body = found and found['files'].get(path)
        return (200, body) if body is not None else (404, b'')


class PublisherTests(TemporaryFolder):
    def setUp(self):
        super().setUp()
        self.now = NOW
        self.cloud, self.waits, self.exports, self.exported = FakeCloudflare(), [], [], export()
        (self.root / 'data').mkdir()
        (self.root / 'data/public-event-sources.yaml').write_text(
            'approved:\n  - id: alpha\n    reason: x\n  - id: beta\n    reason: x\npending:\n  - id: gamma\n    reason: x\n',
            encoding='utf-8')
        self.records = site.Records(self.root, clock=lambda: self.now)
        self.publisher = site.Publisher(self.records, self.cloud, fetch=self.cloud.fetch, sleep=self.waits.append)
        self.base = site.describe_site(make_site(self.root / 'public-snapshot/base'), COMMIT)

    def export_events(self, release):
        self.exports.append(release)
        if isinstance(self.exported, Exception):
            raise self.exported
        site.write_json(self.records.export, self.exported)
        return self.exported

    def run_action(self, action, *args):
        with self.records.recorded(action) as entry:
            getattr(self.publisher, action)(entry, *args)
        return entry

    def deploy_site(self, base=None): return self.run_action('deploy_site', base or self.base, self.export_events)
    def update(self): return self.run_action('update', self.export_events)
    def withdraw(self): return self.run_action('withdraw')

    def public_feed(self):
        return json.loads(self.cloud.live[self.cloud.current]['files']['feed/events.json'])

    def assert_failed(self, run, message):
        """The run fails, is logged, removes nothing and leaves the registered base and staging folder alone."""
        registered = self.records.registration.read_bytes() if self.records.registration.exists() else None
        with self.assertRaisesRegex(Exception, message):
            run()
        self.assertEqual(self.records.registration.read_bytes() if self.records.registration.exists() else None, registered)
        self.assertFalse(self.records.staging.exists())
        self.assertFalse([call for call in self.cloud.calls if call.startswith('delete')])
        logged = self.records.entries()[-1]
        self.assertEqual(logged['result'], 'failed')
        self.assertRegex(logged['error'], message)

    def test_a_site_deployment_publishes_registers_and_logs(self):
        entry = self.deploy_site()
        self.assertEqual(entry['result'], 'ok')
        self.assertEqual((entry['reported'], entry['observations'], entry['exported_at']), (2, 1, NOW.isoformat()))
        self.assertEqual(self.cloud.commits, [COMMIT])
        self.assertEqual(self.records.base(), {**self.base, 'registered_at': NOW.isoformat()})
        self.assertEqual([item['title'] for item in self.public_feed()['reported']], ['事件 2', '事件 1'])
        self.assertEqual([line['result'] for line in self.records.entries()], ['deployed', 'ok'])
        self.assertFalse(self.records.staging.exists())
        self.assertEqual(self.waits, [])

    def test_the_daily_update_changes_only_the_events_and_removes_the_previous_deployment(self):
        self.deploy_site()
        first = self.cloud.live[self.cloud.current]['files']
        self.now += timedelta(days=1)
        self.exported = export(exported_at=self.now.isoformat())
        self.exported['sources']['alpha']['reported'].append(event(9))
        entry = self.update()
        second = self.cloud.live[self.cloud.current]['files']
        self.assertEqual({path for path in {*first, *second} if first.get(path) != second.get(path)}, {'feed/events.json'})
        self.assertEqual((entry['reported'], entry['removed']), (3, [deployment_id(1)]))
        self.assertEqual(list(self.cloud.live), [deployment_id(2)])
        self.assertEqual(self.cloud.commits, [COMMIT, COMMIT])

    def test_updates_run_once_per_taipei_day(self):
        self.now = datetime(2026, 12, 24, 23, 40, tzinfo=timezone.utc)  # 07:40 on the 25th in Taipei
        self.exported = export(exported_at=self.now.isoformat())
        self.assertFalse(self.records.updated_today())
        self.deploy_site()
        self.now = datetime(2026, 12, 25, 15, 59, tzinfo=timezone.utc)
        self.assertTrue(self.records.updated_today())
        with self.records.recorded('public-events-update') as entry:
            self.assertTrue(self.publisher.skip(entry))
        self.assertEqual((entry['result'], entry['reason']), ('skipped', '今天已更新'))
        self.assertEqual(self.cloud.calls.count('deploy'), 1)
        self.now += timedelta(minutes=1)
        self.assertFalse(self.records.updated_today())

    def test_a_source_disabled_without_a_deployment_is_taken_down_by_the_next_run(self):
        self.deploy_site()
        self.records.change_disabled(disable='alpha')
        self.cloud.deploy_error = RuntimeError('deploy broke')
        with self.assertRaisesRegex(RuntimeError, 'deploy broke'):
            self.withdraw()
        self.assertFalse(self.records.updated_today())
        self.cloud.deploy_error = None
        self.update()
        self.assertEqual([item['title'] for item in self.public_feed()['reported']], ['事件 2'])
        self.assertTrue(self.records.updated_today())

    def test_a_failed_export_check_or_deployment_stops_there(self):
        self.deploy_site()
        self.cloud.calls.clear()
        self.exported = RuntimeError('export broke')
        self.assert_failed(self.update, 'export broke')
        self.exported = export()
        self.exported['sources']['alpha']['reported'][0]['excerpt'] = '內文'
        self.assert_failed(self.update, 'excerpt')
        self.exported = export(sources={})
        self.assert_failed(self.update, '沒有任何事件')
        self.assertEqual(self.cloud.calls, [])
        self.exported = export()
        self.cloud.deploy_error = RuntimeError('deploy broke')
        self.assert_failed(self.update, 'deploy broke')
        self.assertEqual(self.cloud.calls, ['deploy'])
        self.assertEqual(len([line for line in self.records.entries() if line['result'] == 'deployed']), 1)

    def test_a_changed_base_is_never_published(self):
        self.deploy_site()
        (self.root / 'public-snapshot/base/index.html').write_text('edited', encoding='utf-8')
        self.cloud.calls.clear()
        self.assert_failed(self.update, '內容不同 index.html')
        self.assert_failed(self.withdraw, '內容不同 index.html')
        self.assertEqual(self.cloud.calls, [])

    def test_a_public_address_with_other_content_fails_and_keeps_everything(self):
        self.deploy_site()
        self.cloud.calls.clear()
        self.cloud.serves_production = False
        self.exported = export()
        self.exported['sources']['alpha']['reported'].pop()
        self.assert_failed(self.update, 'https://industryflow.pages.dev/feed/events.json: 內容不同')
        self.assertEqual(self.waits, [site.VERIFY_WAIT] * (site.VERIFY_ATTEMPTS - 1))
        newer = site.describe_site(make_site(self.root / 'public-snapshot/newer', build='build-b'), COMMIT)
        self.assert_failed(lambda: self.deploy_site(newer), 'build-b/_buildManifest.js: HTTP 404')
        self.assertEqual(self.cloud.calls, ['deploy', 'deploy'])
        self.assertEqual(len(self.cloud.live), 3)
        # The next verified run removes the two that failed as well as the first.
        self.cloud.serves_production = True
        self.assertEqual(self.update()['removed'], [deployment_id(1), deployment_id(2), deployment_id(3)])

    def test_an_unchanged_event_file_does_not_verify_a_new_site(self):
        self.deploy_site()
        self.cloud.serves_production = False
        newer = site.describe_site(make_site(self.root / 'public-snapshot/newer', build='build-b'), COMMIT)
        self.cloud.calls.clear()
        self.assert_failed(lambda: self.deploy_site(newer), '沒有撤下任何部署')

    def test_a_slow_public_address_is_waited_for(self):
        # A new site checks two files per round.
        answers = iter([OSError('reset'), (503, b''), (503, b'')])
        self.publisher.fetch = lambda url: self.respond(next(answers, None), url)
        self.assertEqual(self.deploy_site()['result'], 'ok')
        self.assertEqual(self.waits, [site.VERIFY_WAIT] * 2)

    def respond(self, answer, url):
        if isinstance(answer, Exception):
            raise answer
        return answer or self.cloud.fetch(url)

    def test_a_preview_deployment_is_a_failure_but_stays_on_record(self):
        self.cloud.environment = 'preview'
        self.assert_failed(self.deploy_site, 'preview')
        self.assertEqual(site.recorded_deployments(self.records.entries()), {deployment_id(1): self.cloud.live[deployment_id(1)]['url']})

    def test_only_recorded_deployments_are_removed(self):
        other = {'99999999-0000-4000-8000-000000000000': 'https://99999999.industryflow.pages.dev'}
        self.cloud.others = other
        self.deploy_site()
        entry = self.update()
        self.assertEqual([call for call in self.cloud.calls if call.startswith('delete')], ['delete 1'])
        self.assertEqual(entry['other_deployments'], other)

    def test_a_failed_removal_is_retried_even_on_a_skipped_run(self):
        self.deploy_site()
        self.cloud.undeletable = {deployment_id(1)}
        entry = self.update()
        self.assertEqual((entry['result'], entry['removed'], list(entry['removal_failed'])), ('ok', [], [deployment_id(1)]))
        self.assertEqual(self.records.overview()['pending_removals'], 1)
        self.cloud.undeletable = set()
        with self.records.recorded('public-events-update') as entry:
            self.assertTrue(self.publisher.skip(entry))
        self.assertEqual((entry['result'], entry['removed']), ('skipped', [deployment_id(1)]))
        self.assertEqual(self.records.overview()['pending_removals'], 0)
        self.assertEqual(self.cloud.calls.count('deploy'), 2)

    def test_a_deployment_removed_by_hand_is_not_retried_forever(self):
        self.deploy_site()
        del self.cloud.live[deployment_id(1)]
        self.assertEqual(self.update()['removed'], [deployment_id(1)])
        self.assertNotIn('delete 1', self.cloud.calls)

    def test_a_full_page_of_deployments_does_not_prove_one_is_gone(self):
        self.deploy_site()
        self.cloud.others = {deployment_id(100 + n): f'https://{100 + n:08x}.industryflow.pages.dev' for n in range(site.LIST_PAGE)}
        with mock.patch.object(self.cloud, 'deployments', return_value=self.cloud.others):
            self.update()
        self.assertIn('delete 1', self.cloud.calls)

    def test_a_failed_list_does_not_fail_the_update(self):
        self.deploy_site()
        self.cloud.list_error = RuntimeError('list broke')
        entry = self.update()
        self.assertEqual((entry['result'], entry['list_error'], entry['removed']), ('ok', 'list broke', [deployment_id(1)]))

    def test_a_site_without_an_event_page_gets_no_event_file(self):
        older = site.describe_site(make_site(self.root / 'public-snapshot/older', events=False), COMMIT)
        self.deploy_site(older)
        self.assertNotIn('feed/events.json', self.cloud.live[self.cloud.current]['files'])
        for run in (self.update, self.withdraw):
            self.assertEqual((run()['result'], self.records.entries()[-1]['reason']), ('skipped', '登記的底稿沒有事件頁'))
        self.assertEqual((self.exports, self.cloud.calls.count('deploy')), ([], 1))

    def test_nothing_is_updated_before_a_site_is_registered(self):
        self.assert_failed(self.update, 'public-site-deploy')
        self.assertEqual((self.exports, self.cloud.calls), ([], []))

    def test_disabling_a_source_uses_the_last_export(self):
        self.deploy_site()
        self.exports.clear()
        self.records.change_disabled(disable='alpha')
        entry = self.withdraw()
        self.assertEqual([item['title'] for item in self.public_feed()['reported']], ['事件 2'])
        self.assertEqual((entry['removed'], entry['disabled']['sources'], self.exports), ([deployment_id(1)], ['alpha'], []))
        self.records.change_disabled(disable='all')
        self.withdraw()
        self.assertEqual(self.public_feed(), site.paused_feed(RELEASE))

    def test_disabling_pauses_the_events_when_the_last_export_cannot_be_used(self):
        self.deploy_site()
        self.records.change_disabled(disable='alpha')
        broken = export()
        broken['sources']['beta']['reported'][0]['excerpt'] = '內文'
        quiet = export()
        quiet['sources']['beta']['reported'] = []
        for content in (None, '{', json.dumps(broken), json.dumps(quiet), json.dumps(export(release_id=RELEASE.replace('1', '2')))):
            self.records.export.unlink(missing_ok=True)
            if content:
                self.records.export.write_text(content, encoding='utf-8')
            entry = self.withdraw()
            self.assertEqual((entry['result'], self.public_feed()), ('ok', site.paused_feed(RELEASE)), content)
            self.assertTrue(entry['paused_reason'])
        # A paused file is not today's update: the next scheduled run fetches again.
        self.assertFalse(self.records.updated_today())

    def test_the_disabled_list_can_always_be_cleared_or_filled(self):
        self.records.change_disabled(disable='alpha')
        self.records.disabled_list.write_text('{', encoding='utf-8')
        with self.assertRaisesRegex(site.PublicSiteError, 'public-events.json'):
            self.records.change_disabled(disable='beta')
        self.records.change_disabled(disable='all')
        self.assertEqual(self.records.disabled(), {'all': True, 'sources': []})
        with self.assertRaisesRegex(site.PublicSiteError, 'gamma'):
            self.records.change_disabled(disable='gamma')

    def test_the_log_survives_a_line_cut_short(self):
        self.deploy_site()
        with self.records.log.open('a', encoding='utf-8') as output:
            output.write('{"at": "2026-\n')
        self.assertEqual(self.update()['removed'], [deployment_id(1)])

    def test_status_reports_the_last_success_and_failure(self):
        self.assertEqual(self.records.overview(), {'base': None, 'last_success': None, 'last_failure': None,
                                                   'disabled_sources': [], 'pending_removals': 0})
        self.deploy_site()
        self.exported = RuntimeError('export broke')
        self.assert_failed(self.update, 'export broke')
        self.records.change_disabled(disable='beta')
        report = self.records.overview()
        self.assertEqual(report['base'], {'site': self.base['site'], 'release_id': RELEASE, 'commit': COMMIT, 'registered_at': NOW.isoformat()})
        self.assertEqual((report['last_success']['reported'], report['last_failure']['error']), (2, 'export broke'))
        self.assertEqual(report['disabled_sources'], ['beta'])


class WranglerTests(TemporaryFolder):
    """The command line, environment and output file, with research_lab.run in place and the process replaced."""

    def setUp(self):
        super().setUp()
        self.env_file = self.root / '.env.public-site'
        self.env_file.write_text(f'# Pages: Edit\nCLOUDFLARE_API_TOKEN={TOKEN}\nCLOUDFLARE_ACCOUNT_ID={ACCOUNT}\n', encoding='utf-8')
        self.tools = self.root / 'tools/wrangler'
        site.write_json(self.tools / 'package.json', {'devDependencies': {'wrangler': '4.177.0'}})
        site.write_json(self.tools / 'node_modules/wrangler/package.json', {'version': '4.177.0'})
        self.calls, self.result, self.output = [], subprocess.CompletedProcess([], 0, '', ''), []
        patcher = mock.patch.object(lab.subprocess, 'run', side_effect=self.process)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.wrangler = site.Wrangler(self.tools, site.read_credentials(self.env_file),
                                      lambda args, **options: lab.run(args, (self.env_file,), **options))

    def process(self, args, **options):
        self.calls.append((args, options))
        if self.output:
            Path(options['env']['WRANGLER_OUTPUT_FILE_PATH']).write_text(
                ''.join(json.dumps(line) + '\n' for line in self.output), encoding='utf-8')
        return self.result

    def deployed(self, **changes):
        return {'type': 'pages-deploy-detailed', 'version': 1, 'pages_project': 'industryflow', 'deployment_id': deployment_id(1),
                'url': 'https://0a1b2c3d.industryflow.pages.dev', 'environment': 'production', **changes}

    def test_deploy_names_the_project_and_keeps_the_token_out_of_the_command(self):
        self.output = [{'type': 'pages-deploy', 'deployment_id': deployment_id(1)}, self.deployed()]
        (self.root / 'events').mkdir()
        with mock.patch.dict('os.environ', {'CLOUDFLARE_API_TOKEN': 'other', 'cf_api_key': 'k', 'WRANGLER_LOG': 'debug',
                                            'RESEARCH_WRITER_PASSWORD': 'p', 'KEEP_ME': 'yes'}):
            made = self.wrangler.deploy(self.root / 'events/site', COMMIT, 'public events')
        self.assertEqual(made, {'id': deployment_id(1), 'url': 'https://0a1b2c3d.industryflow.pages.dev', 'environment': 'production'})
        args, options = self.calls[0]
        self.assertEqual(args[0], 'node')
        self.assertEqual(args[2:], ['pages', 'deploy', str(self.root / 'events/site'), '--project-name', 'industryflow', '--branch', 'main',
                                    '--commit-hash', COMMIT, '--commit-message', 'public events'])
        self.assertNotIn(TOKEN, ' '.join(args))
        env = {key.upper(): value for key, value in options['env'].items()}
        self.assertEqual((env['CLOUDFLARE_API_TOKEN'], env['CLOUDFLARE_ACCOUNT_ID'], env['KEEP_ME']), (TOKEN, ACCOUNT, 'yes'))
        self.assertFalse({'CF_API_KEY', 'WRANGLER_LOG', 'RESEARCH_WRITER_PASSWORD'} & set(env))
        self.assertEqual(list((self.root / 'events').iterdir()), [])

    def test_a_deployment_without_a_usable_report_is_refused(self):
        for output in ([], [self.deployed(pages_project='other')], [self.deployed(url='https://industryflow.example')],
                       [self.deployed(deployment_id='../x')]):
            self.output = output
            with self.assertRaisesRegex(site.PublicSiteError, '沒有回報'):
                self.wrangler.deploy(self.root / 'site', COMMIT, 'm')

    def test_errors_never_show_the_credentials(self):
        self.result = subprocess.CompletedProcess([], 1, f'account {ACCOUNT}', f'Authorization: Bearer {TOKEN}')
        records = site.Records(self.root, clock=lambda: NOW)
        with self.assertRaises(RuntimeError) as caught:
            with records.recorded('public-site-deploy', lambda text: lab.redact(text, self.env_file)):
                self.wrangler.deploy(self.root / 'site', COMMIT, 'm')
        for text in (str(caught.exception), records.log.read_text(encoding='utf-8')):
            self.assertIn('[REDACTED]', text)
            self.assertNotIn(TOKEN, text)
            self.assertNotIn(ACCOUNT, text)

    def test_the_list_is_read_without_the_column_that_names_the_account(self):
        self.result = subprocess.CompletedProcess([], 0, 'notice [1]\n' + json.dumps([
            {'Id': deployment_id(1), 'Deployment': 'https://0a1b2c3d.industryflow.pages.dev', 'Build': f'https://dash/{ACCOUNT}'}], indent=2), '')
        self.assertEqual(self.wrangler.deployments(), {deployment_id(1): 'https://0a1b2c3d.industryflow.pages.dev'})

    def test_a_deletion_must_be_confirmed(self):
        self.result = subprocess.CompletedProcess([], 0, f'Successfully deleted deployment {deployment_id(1)}', '')
        self.wrangler.delete(deployment_id(1))
        self.assertEqual(self.calls[0][0][2:], ['pages', 'deployment', 'delete', deployment_id(1), '--project-name', 'industryflow', '--force'])
        self.result = subprocess.CompletedProcess([], 0, 'Deployment delete cancelled', '')
        with self.assertRaisesRegex(site.PublicSiteError, '沒有確認'):
            self.wrangler.delete(deployment_id(1))

    def test_only_the_pinned_version_runs(self):
        site.write_json(self.tools / 'node_modules/wrangler/package.json', {'version': '4.200.0'})
        with self.assertRaisesRegex(site.PublicSiteError, 'npm ci'):
            self.wrangler.deployments()
        self.assertEqual(self.calls, [])

    def test_credentials_are_checked_without_being_shown(self):
        self.env_file.write_text(f'CLOUDFLARE_API_TOKEN="{TOKEN}"\nCLOUDFLARE_ACCOUNT_ID={ACCOUNT}\n', encoding='utf-8')
        with self.assertRaisesRegex(site.PublicSiteError, 'CLOUDFLARE_API_TOKEN') as caught:
            site.read_credentials(self.env_file)
        self.assertNotIn(TOKEN, str(caught.exception))
        self.assertNotIn('CLOUDFLARE_ACCOUNT_ID', str(caught.exception))
        self.env_file.write_text(f'CLOUDFLARE_API_TOKEN={TOKEN}\nCLOUDFLARE_ACCOUNT_ID={ACCOUNT}\n', encoding='utf-8-sig')
        self.assertEqual(site.read_credentials(self.env_file), {'CLOUDFLARE_API_TOKEN': TOKEN, 'CLOUDFLARE_ACCOUNT_ID': ACCOUNT})
        with self.assertRaisesRegex(site.PublicSiteError, 'docs/public-snapshot.md'):
            site.read_credentials(self.root / 'missing')


if __name__ == '__main__':
    unittest.main()
