import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import research_library_publish as publisher

MARKER = {'release_id':'f5313f22-3726-4139-a193-c078a32a8791','revision':'a'*64,'commit':'b'*40}


class FakePages:
    prior = '6f86a9e5-15ee-4bf7-a515-48bec6448c93'
    next = '289241bf-984b-4c8f-a3a3-eddd5a037654'

    def __init__(self, *, reject_preview=False, fail_live=False):
        self.uploads = []
        self.reject_preview = reject_preview
        self.fail_live = fail_live
        self.preview = False
        self.live = self.prior
        self.rollbacks = []

    def smoke(self, origin, marker, attempts=6):
        return self.live == self.next and not self.fail_live if origin == publisher.SITE else self.preview

    def upload(self, site, branch, marker):
        self.uploads.append(branch)
        if branch == 'main':
            self.live = self.next
        elif not self.reject_preview:
            self.preview = True

    def live_deployment(self):
        return {'id':self.live,'deployment_trigger':{'metadata':
            {'commit_message':'research-'+MARKER['revision'][:20] if self.live == self.next else 'previous'}}}

    def rollback(self, deployment):
        self.rollbacks.append(deployment)
        self.live = deployment


class PublishTests(unittest.TestCase):
    def test_public_manifest_does_not_include_source_runtime_fields(self):
        data = {'through':'2026-12-04','start':'2026-11-28','revision':MARKER['revision'],'items':[],
                'coverage':[{'source':'twse-announcements','name':'TWSE','status':'observed',
                             'last_success':'2026-12-05T00:00:00Z','withheld':1}]}
        with tempfile.TemporaryDirectory() as path:
            manifest = publisher.write_feed(Path(path),MARKER['release_id'],data,MARKER['commit'])
        self.assertEqual(manifest['coverage'],[{'source':'twse-announcements','name':'TWSE','status':'gap'}])

    def test_publish_verified_artifact_then_skip_duplicate(self):
        with tempfile.TemporaryDirectory() as path:
            site = Path(path)
            pages = FakePages()
            with patch.object(publisher,'smoke',pages.smoke):
                self.assertEqual(publisher.publish(pages,site,MARKER,site/'state.json'),'published')
                self.assertEqual(publisher.publish(pages,site,MARKER,site/'state.json'),'already-live')
            self.assertEqual(pages.uploads,[publisher.PREVIEW_BRANCH,'main'])

    def test_bad_preview_never_touches_production(self):
        with tempfile.TemporaryDirectory() as path:
            site = Path(path)
            pages = FakePages(reject_preview=True)
            with patch.object(publisher,'smoke',pages.smoke), self.assertRaises(RuntimeError):
                publisher.publish(pages,site,MARKER,site/'state.json')
            self.assertEqual(pages.uploads,[publisher.PREVIEW_BRANCH])
            self.assertEqual(pages.live,pages.prior)

    def test_failed_live_verification_rolls_back_to_confirmed_version(self):
        with tempfile.TemporaryDirectory() as path:
            site = Path(path)
            pages = FakePages(fail_live=True)
            with patch.object(publisher,'smoke',pages.smoke), self.assertRaises(RuntimeError):
                publisher.publish(pages,site,MARKER,site/'state.json')
            self.assertEqual(pages.rollbacks,[pages.prior])
            self.assertFalse((site/'pending.json').exists())

    def test_recovery_confirms_an_already_live_deployment(self):
        with tempfile.TemporaryDirectory() as path:
            site = Path(path)
            pages = FakePages()
            pages.live = pages.next
            publisher.write_json(site/'pending.json', {'marker':MARKER,'previous_deployment':pages.prior})
            with patch.object(publisher,'smoke',pages.smoke):
                publisher.recover(pages,site/'state.json')
            self.assertIn('recovered',(site/'state.json').read_text(encoding='utf-8'))
            self.assertFalse((site/'pending.json').exists())


if __name__=='__main__':
    unittest.main()
