"""The drill's public-events action: production's publishing steps on the drill database, ending in a local folder
(openspec change publish-public-events, D10). No Docker, wrangler, network or deployment directory."""
from contextlib import redirect_stderr
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import sys
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
import test_public_site as fixtures
from test_research_drill import DrillDir, NEW
import public_site
import research_drill as drill
import research_lab as lab

OPENED = None  # A list while a test records the files it opens; audit hooks cannot be removed.


def record_open(event, args):
    if OPENED is not None and event == 'open' and isinstance(args[0], (str, Path)):
        mode, flags = args[1], args[2] or 0
        OPENED.append((Path(args[0]), bool(set(mode or '') & set('wax+')) or bool(flags & 3)))


sys.addaudithook(record_open)


class PublicEventsTests(DrillDir):
    def setUp(self):
        super().setUp()
        self.root = self.root.resolve()
        self.patch(drill, 'REPORTS', new=self.root / 'reports')
        self.patch(fixtures, 'NOW', new=datetime.now(timezone.utc).replace(microsecond=0))
        self.patch(drill, 'worktree_dirty', return_value=False)
        self.revision = self.patch(drill, 'running_revision', return_value=NEW)
        self.compose = self.patch(drill, 'compose', side_effect=self.fake_compose)
        self.exported = fixtures.export()
        self.site = fixtures.make_site(self.root / 'saved-site')
        self.forbidden = [self.patch(public_site, name, side_effect=AssertionError(name))
                          for name in ('Wrangler', 'read_credentials', 'http_get')]
        self.forbidden += [self.patch(lab, name, side_effect=AssertionError(name)) for name in ('compose', 'production')]
        self.output = self.root / 'reports/public-events/site'

    def fake_compose(self, *args, tag, input=None):
        folder = Path(args[args.index('-v') + 1].removesuffix(':/export'))
        (folder / public_site.EXPORT_NAME).write_text(json.dumps(self.exported, ensure_ascii=False), encoding='utf-8')
        return json.dumps({'release_id': self.exported['release_id'], 'exported_at': self.exported['exported_at']}).encode()

    def feed(self):
        return json.loads((self.output / 'feed/events.json').read_text(encoding='utf-8'))

    def test_the_site_gets_the_drill_database_events(self):
        report = drill.public_events(site=self.site)
        self.assertEqual(self.compose.call_args.kwargs['tag'], NEW[:12])
        self.assertIn('app.public_events', self.compose.call_args.args)
        self.assertEqual([item['title'] for item in self.feed()['reported']], ['事件 2', '事件 1'])
        added = set(public_site.inventory(self.output)) - set(public_site.inventory(self.site))
        self.assertEqual(added, {'feed/events.json'})
        self.assertEqual((report['result'], report['reported'], report['observations'], report['site']),
                         ('ok', 2, 1, str(self.output)))
        self.assertEqual(report['bytes'], (self.output / 'feed/events.json').stat().st_size)
        self.assertEqual(len(list((self.root / 'reports').glob('public-events-*.json'))), 1)

    def test_no_credentials_no_wrangler_and_no_writes_elsewhere(self):
        global OPENED
        OPENED = []
        try:
            drill.public_events(site=self.site)
            drill.public_events(disable='beta')
            seen = OPENED
        finally:
            OPENED = None
        self.assertFalse([path for path, _ in seen if path.name == '.env.public-site'])
        written = [path for path, writing in seen if writing]
        self.assertTrue(written)
        self.assertFalse([path for path in written if not path.resolve().is_relative_to(self.root / 'reports')])
        for call in self.forbidden:
            call.assert_not_called()

    def test_disabling_needs_no_container(self):
        drill.public_events(site=self.site)
        self.compose.reset_mock()
        self.revision.side_effect = RuntimeError('No drill API is running')
        report = drill.public_events(disable='beta')
        self.compose.assert_not_called()
        self.assertEqual([item['title'] for item in self.feed()['reported']], ['事件 1'])
        self.assertEqual(self.feed()['observations'], [])
        self.assertEqual(len(report['removed']), 1)
        drill.public_events(disable='all')
        self.assertTrue(self.feed()['paused'])

    def test_a_changed_base_is_refused_and_the_last_output_stays(self):
        drill.public_events(site=self.site)
        before = public_site.inventory(self.output)
        (self.site / 'index.html').write_text('changed', encoding='utf-8')
        with self.assertRaisesRegex(public_site.PublicSiteError, 'index.html'):
            drill.public_events(disable='beta')
        self.assertEqual(public_site.inventory(self.output), before)

    def test_a_new_site_starts_over(self):
        drill.public_events(site=self.site)
        drill.public_events(disable='all')
        drill.public_events(site=self.site)
        self.assertFalse(self.feed()['paused'])

    def test_its_own_output_is_not_a_site(self):
        drill.public_events(site=self.site)
        with self.assertRaisesRegex(public_site.PublicSiteError, 'feed/'):
            drill.public_events(site=self.output)
        self.assertTrue(self.output.is_dir())

    def test_exactly_one_flag(self):
        for flags in ([], ['--site', 'x', '--disable', 'all']):
            with mock.patch.object(sys, 'argv', ['research_drill.py', 'public-events', *flags]), \
                    redirect_stderr(io.StringIO()) as shown, self.assertRaises(SystemExit):
                drill.main()
            self.assertIn('either --site or --disable', shown.getvalue())


if __name__ == '__main__':
    unittest.main()
