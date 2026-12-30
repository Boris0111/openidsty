"""public-site-deploy and public-events-update: who may run them, when, and what they log.
Temporary deployment directory; Docker, Git, Cloudflare and the public addresses are replaced."""
import contextlib
import functools
import io
import json
from pathlib import Path
import re
import sys
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
from deploy_fixtures import lab, deployment_dir, deploy_record, NEW, OLD  # noqa: E402
from test_public_site import ACCOUNT, NOW, RELEASE, TOKEN, FakeCloudflare, export, make_site  # noqa: E402

UPDATE, DEPLOY = 'public-events-update', 'public-site-deploy'


def main(*argv):
    with mock.patch.object(sys, 'argv', ['research_lab.py', *argv]), mock.patch('builtins.print') as printed:
        lab.main()
    return json.loads(printed.call_args.args[0])


class PublicSiteActions(unittest.TestCase):
    def setUp(self):
        self.root = deployment_dir(self)
        lab.append_record(deploy_record())
        (self.root / 'data').mkdir()
        (self.root / 'data/public-event-sources.yaml').write_text('approved:\n  - id: alpha\n  - id: beta\npending: []\n', encoding='utf-8')
        self.site = make_site(self.root / f'public-snapshot/{RELEASE}-site')
        self.cloud, self.commands, self.problems, self.exported = FakeCloudflare(), [], [], export()
        records = functools.partial(lab.public_site.Records, clock=lambda: NOW)
        self.records = records(self.root)
        for target, name, value in ((lab.public_site, 'Records', records), (lab, 'guard_problems', lambda *a, **k: self.problems),
                                    (lab, 'validate', lambda tag: {'tag': tag}), (lab, 'compose', self.compose),
                                    (lab, 'publisher', self.publisher)):
            patcher = mock.patch.object(target, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def publisher(self, records):
        return lab.public_site.Publisher(records, self.cloud, fetch=self.cloud.fetch, sleep=lambda seconds: None)

    def compose(self, *args, tag, input=None):
        self.commands.append((args, tag))
        lab.public_site.write_json(self.records.export, self.exported)
        return b'container log\n' + json.dumps({'exported_at': NOW.isoformat()}).encode() + b'\n'

    def titles(self):
        feed = json.loads(self.cloud.live[self.cloud.current]['files']['feed/events.json'])
        return [item['title'] for item in feed['reported']]

    def last_log(self):
        return self.records.entries()[-1]

    def test_a_site_is_deployed_from_the_running_version_and_registered(self):
        report = main(DEPLOY, '--site', str(self.site))
        self.assertEqual((report['result'], report['action'], report['release_id']), ('ok', DEPLOY, RELEASE))
        self.assertEqual((self.records.base()['commit'], self.cloud.commits), (OLD, [OLD]))
        (args, tag), = self.commands
        self.assertEqual(tag, OLD[:12])
        self.assertEqual(args, ('run', '--rm', '--no-deps', '-T', '-v', (self.root / 'public-snapshot/events').resolve().as_posix() + ':/export',
                                'api', 'python', '-m', 'app.public_events', '--release-id', RELEASE, '--out', '/export'))
        self.assertEqual(self.titles(), ['事件 2', '事件 1'])

    def test_the_daily_update_runs_once_and_needs_no_docker_afterwards(self):
        main(DEPLOY, '--site', str(self.site))
        self.problems = ['api is not running']
        report = main(UPDATE)
        self.assertEqual((report['result'], report['reason']), ('skipped', '今天已更新'))
        self.assertEqual((len(self.commands), self.cloud.calls.count('deploy')), (1, 1))
        self.assertEqual(self.last_log(), report)

    def test_the_daily_update_cannot_choose_what_it_publishes(self):
        for extra in (['--site', str(self.site)], ['--commit', NEW], ['--release-id', RELEASE]):
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                main(UPDATE, *extra)
        self.assertFalse(self.records.log.exists())
        with self.assertRaisesRegex(lab.public_site.PublicSiteError, 'public-site-deploy'):
            main(UPDATE)
        self.assertEqual((self.commands, self.cloud.calls), ([], []))

    def test_options_belong_to_one_action(self):
        for argv in ([DEPLOY], [DEPLOY, '--site', 'x', '--disable', 'alpha'], [DEPLOY, '--site', 'x', '--commit', NEW],
                     [UPDATE, '--disable', 'alpha', '--enable', 'beta'], ['backup', '--disable', 'all'], ['public-snapshot', '--site', 'x']):
            with self.subTest(argv=argv), self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                main(*argv)
        self.assertFalse(self.records.log.exists())

    def test_during_a_rollback_only_disabling_works(self):
        main(DEPLOY, '--site', str(self.site))
        lab.append_record(deploy_record(kind='rollback'))
        self.commands.clear()
        self.problems = ['HEAD is not the deployed commit']
        for argv in ([UPDATE, '--enable', 'alpha'], [DEPLOY, '--site', str(self.site)]):
            with self.assertRaisesRegex(lab.Refused, 'HEAD'):
                main(*argv)
        self.problems = []
        for argv in ([UPDATE, '--enable', 'alpha'], [DEPLOY, '--site', str(self.site)]):
            with self.assertRaisesRegex(lab.Refused, 'during a rollback'):
                main(*argv)
            self.assertEqual(self.last_log()['result'], 'failed')
        self.problems = ['HEAD is not the deployed commit']
        self.assertEqual(main(UPDATE, '--disable', 'alpha')['result'], 'ok')
        self.assertEqual((self.titles(), self.commands), (['事件 2'], []))

    def test_the_scheduled_update_is_refused_during_a_rollback(self):
        main(DEPLOY, '--site', str(self.site))
        lab.append_record(deploy_record(kind='rollback'))
        with mock.patch.object(type(self.records), 'updated_today', return_value=False), self.assertRaisesRegex(lab.Refused, 'during a rollback'):
            main(UPDATE)
        self.assertEqual(self.cloud.calls.count('deploy'), 1)

    def test_a_source_is_enabled_only_when_the_update_may_run(self):
        main(DEPLOY, '--site', str(self.site))
        main(UPDATE, '--disable', 'alpha')
        self.problems = ['api is not running']
        with self.assertRaisesRegex(lab.Refused, 'api is not running'):
            main(UPDATE, '--enable', 'alpha')
        self.assertEqual(self.records.disabled()['sources'], ['alpha'])
        self.problems = []
        self.assertEqual(main(UPDATE, '--enable', 'alpha')['enable'], 'alpha')
        self.assertEqual((self.records.disabled()['sources'], self.titles()), ([], ['事件 2', '事件 1']))

    def test_a_disabled_source_stays_disabled_when_publishing_fails(self):
        main(DEPLOY, '--site', str(self.site))
        with mock.patch.object(lab, 'publisher', side_effect=lab.public_site.PublicSiteError('找不到 .env.public-site')):
            with self.assertRaisesRegex(RuntimeError, '停用清單已儲存(.|\n)*找不到 .env.public-site'):
                main(UPDATE, '--disable', 'alpha')
        self.assertEqual((self.records.disabled()['sources'], self.last_log()['result']), (['alpha'], 'failed'))
        self.assertEqual(main(UPDATE)['result'], 'ok')
        self.assertEqual(self.titles(), ['事件 2'])

    def test_a_development_checkout_is_refused_without_leaving_files(self):
        lab.HOME_FILE.unlink()
        lab.LEDGER.unlink()
        lab.DEPLOYMENTS.rmdir()
        for argv in ([UPDATE], [UPDATE, '--disable', 'all'], [DEPLOY, '--site', str(self.site)]):
            with self.assertRaisesRegex(lab.Refused, 'deployment directory'):
                main(*argv)
        self.assertFalse(lab.DEPLOYMENTS.exists())
        self.assertEqual((self.commands, self.cloud.calls), ([], []))

    def test_only_the_scheduled_action_waits_for_the_lock(self):
        waits = []

        @contextlib.contextmanager
        def held(wait_seconds=0):
            waits.append(wait_seconds)
            raise lab.Refused('Another deploy holds deployments/.lock')
            yield
        with mock.patch.object(lab, 'deployment_lock', held):
            for argv in ([UPDATE], [DEPLOY, '--site', str(self.site)]):
                with self.assertRaises(lab.Refused):
                    main(*argv)
        self.assertEqual(waits, [lab.BACKUP_LOCK_WAIT, 0])
        self.assertEqual([entry['result'] for entry in self.records.entries()], ['failed', 'failed'])
        self.assertIn('deployments/.lock', self.last_log()['error'])

    def test_only_a_saved_site_of_this_directory_is_published(self):
        elsewhere = make_site(self.root / 'elsewhere')
        for site in (elsewhere, self.root / 'public-snapshot/events/site', f'{self.site}/../../elsewhere'):
            with self.assertRaisesRegex(lab.Refused, '--site must be'):
                main(DEPLOY, '--site', str(site))
        self.assertEqual((self.commands, self.cloud.calls), ([], []))

    def test_an_events_file_the_container_did_not_report_is_refused(self):
        self.exported = export(exported_at='2026-12-24T00:00:00+00:00')
        with self.assertRaisesRegex(RuntimeError, 'not the one the container reported'):
            main(DEPLOY, '--site', str(self.site))
        self.assertEqual(self.cloud.calls, [])
        self.assertFalse(self.records.registration.exists())

    def test_status_includes_the_public_site(self):
        main(DEPLOY, '--site', str(self.site))
        main(UPDATE, '--disable', 'beta')
        with mock.patch.object(lab, 'running_services', return_value={}), mock.patch.object(lab, 'git_head', return_value=OLD):
            report = main('status')['public_site']
        self.assertEqual((report['base']['release_id'], report['disabled_sources'], report['last_success']['reported'],
                          report['last_failure'], report['pending_removals']), (RELEASE, ['beta'], 1, None, 0))


class PublisherSetupTests(unittest.TestCase):
    def test_secrets_reach_the_scan_and_the_redaction_only(self):
        root = deployment_dir(self)
        (root / '.env.public-site').write_text(f'CLOUDFLARE_API_TOKEN={TOKEN}\nCLOUDFLARE_ACCOUNT_ID={ACCOUNT}\n', encoding='utf-8')
        lab.ENV_FILE.write_text(''.join(f'{key}={"abcd"[n] * 64}\n' for n, key in enumerate(lab.SECRET_KEYS)), encoding='utf-8')
        made = lab.publisher(lab.public_site.Records(root))
        self.assertEqual(made.secrets, [TOKEN, ACCOUNT, *(letter * 64 for letter in 'abcd')])
        self.assertEqual(made.redact(f'{TOKEN} {ACCOUNT} {"a" * 64} kept'), '[REDACTED] [REDACTED] [REDACTED] kept')
        self.assertEqual(made.wrangler.folder, root / 'tools/wrangler')
        lab.ENV_FILE.unlink()
        self.assertEqual(lab.publisher(lab.public_site.Records(root)).secrets, [TOKEN, ACCOUNT])


class DocumentedCommandTests(unittest.TestCase):
    """Every research_lab.py command in the docs that explain the public site uses an action and flags that exist."""

    def test_documented_commands_match_the_parser(self):
        with mock.patch.object(sys, 'argv', ['research_lab.py', '--help']), \
                contextlib.redirect_stdout(io.StringIO()) as output, self.assertRaises(SystemExit):
            lab.main()
        options = set(re.findall(r'--[a-z-]+', output.getvalue()))
        seen = set()
        for name in ('README.md', 'docs/public-snapshot.md', 'docs/research-deployment.md'):
            for match in re.finditer(r'research_lab\.py ([a-z-]+)([^;#`\'\n|）]*)', (ROOT / name).read_text(encoding='utf-8')):
                with self.subTest(doc=name, command=match.group(0)):
                    self.assertIn(match.group(1), lab.ACTIONS)
                    self.assertLessEqual(set(re.findall(r'--[a-z-]+', match.group(2))), options)
                    seen.add(match.group(1))
        self.assertLessEqual({'public-snapshot', 'public-site-deploy', 'public-events-update', 'status'}, seen)

    def test_documented_sources_can_be_disabled(self):
        approved = lab.public_site.approved_sources(ROOT / 'data/public-event-sources.yaml')
        named = set()
        for name in ('docs/public-snapshot.md', 'docs/research-deployment.md'):
            text = (ROOT / name).read_text(encoding='utf-8')
            named |= set(re.findall(r'--(?:disable|enable) ([a-z][a-z0-9-]*)', text)) - {'all'}
        self.assertTrue(named)
        self.assertLessEqual(named, approved)
        # One publisher can hold several IDs; the page must name them all, or a removal request is only half done.
        guide = (ROOT / 'docs/public-snapshot.md').read_text(encoding='utf-8')
        self.assertEqual({item for item in approved if item.startswith('technews-')},
                         set(re.findall(r'`(technews-[a-z-]+)`', guide)))


if __name__ == '__main__':
    unittest.main()
