"""Prepare or publish one verified research library deployment from the deployment directory."""
import argparse
from datetime import date, datetime, time as clock_time, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
import time
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

import research_lab as lab

ROOT = lab.ROOT
WORK = ROOT / '.work/research-library'
SITE = 'https://industryflow.pages.dev'
PROJECT = 'industryflow'
PREVIEW_BRANCH = 'research-preview'
BRIEF_PAGE = '/research-briefs'
sys.path.insert(0, str(ROOT/'backend'))
from app.research_brief_policy import DISCLOSURES, MONITORED_RESEARCH, highlight_matches, recent_highlights

SOURCES = set(DISCLOSURES)
COVERAGE_SOURCES = SOURCES | set(MONITORED_RESEARCH)
ITEM_KEYS = {'id', 'date', 'company_id', 'company', 'kind', 'title', 'summary', 'source', 'url', 'locator', 'segments'}


def read_json(url, *, token=None, method='GET'):
    headers = {'Accept':'application/json','Cache-Control':'no-cache'}
    if token:
        headers['Authorization'] = 'Bearer ' + token
    with urlopen(Request(url, headers=headers, method=method), timeout=20) as response:
        return json.loads(response.read(20 * 1024 * 1024 + 1))


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
        output.write(encoded(value))
        temporary = Path(output.name)
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def validate_feed(result, release):
    if result.get('release_id') != release or result.get('schema_version') != 'research-v1':
        raise ValueError('簡報研究版本已變更，請重新取得。')
    data = result['data']
    if set(data) != {'start','through','coverage','items','truncated','revision'} or data['truncated']:
        raise ValueError('簡報欄位不合規或已達上限，保留上一版。')
    start, end = date.fromisoformat(data['start']), date.fromisoformat(data['through'])
    seen = set()
    for row in data['items']:
        if not re.fullmatch(r'[a-f0-9]{24}', row['id']) or row['id'] in seen:
            raise ValueError('研究簡報含無效或重複的事件識別。')
        seen.add(row['id'])
        if 'category' in row:
            if not highlight_matches(row) or not start<=date.fromisoformat(row['date'])<=end:
                raise ValueError('研究摘要未通過來源與欄位驗證。')
            continue
        if set(row)!=ITEM_KEYS:
            raise ValueError('公司公告欄位不合規。')
        source, url = row['source'], urlsplit(row['url'])
        official_url = (source=='sec-submissions' and url.netloc=='www.sec.gov' and url.path.startswith('/Archives/edgar/data/')) or (
            source in SOURCES-{'sec-submissions'} and url.netloc=='mops.twse.com.tw' and url.path=='/mops/web/t05st01')
        strings = (row['company'],row['title'],row['summary'],row['locator'])
        if not (official_url and url.scheme=='https' and not url.fragment and
                start<=date.fromisoformat(row['date'])<=end and re.fullmatch(r'company-[a-z0-9-]+',row['company_id']) and
                all(isinstance(value,str) and 0<len(value)<600 for value in strings) and
                all(re.fullmatch(r'segment-[a-z0-9-]+',segment) for segment in row['segments'])):
            raise ValueError('一筆簡報事件無法驗證來源或公司範圍。')
    coverage = data['coverage']
    if len(coverage) != len(COVERAGE_SOURCES) or {row['source'] for row in coverage} != COVERAGE_SOURCES or any(
        set(row) != {'source','name','status','last_success','withheld'} or row['status'] not in ('gap','observed')
        for row in coverage
    ):
        raise ValueError('來源涵蓋狀態不合規。')
    if data['revision'] != hashlib.sha256(encoded({k:v for k,v in data.items() if k!='revision'})).hexdigest():
        raise ValueError('簡報內容識別與內容不一致。')
    return data


def feed(release):
    query = urlencode({'release_id':release,'days':90})
    return validate_feed(read_json(lab.API+'/api/v2/research-briefs?'+query), release)


def write_feed(site, release, data, commit):
    months = {}
    for item in data['items']:
        months.setdefault(item['date'][:7], []).append(item)
    # The archive is a bounded re-projection. Corrections and late arrivals are included on their original dates.
    location = site / 'data/research'
    for month, items in months.items():
        write_json(location / f'{month}.json', {'release_id':release,'items':items})
    coverage = [{'source':row['source'],'name':row['name'],
                 'status':'gap' if row['withheld'] else row['status']} for row in data['coverage']]
    manifest = {'release_id':release,'revision':data['revision'],'through':data['through'],
                'start':data['start'],'coverage':coverage,'months':sorted(months,reverse=True),
                'research_months':sorted({row['date'][:7] for row in data['items'] if 'category' in row},reverse=True),
                'disclosure_months':sorted({row['date'][:7] for row in data['items'] if 'category' not in row},reverse=True),
                'highlights':recent_highlights(data['items']),
                'published_at':datetime.now(timezone.utc).isoformat(timespec='seconds'),'commit':commit}
    write_json(location / 'latest.json', manifest)
    return manifest


def site_base(release, tag, commit):
    frontend = ROOT / 'frontend'
    base = WORK / 'base' / f'{commit[:12]}-{release}'
    if base.joinpath(BRIEF_PAGE.lstrip('/')+'.html').is_file() and base.joinpath('snapshot',release,'v2','manifest.json').is_file():
        return base
    out = lab.public_snapshot(release, tag=tag)['folder']
    npm = shutil.which('npm.cmd' if os.name=='nt' else 'npm')
    if not npm:
        raise RuntimeError('部署目錄需要已安裝的 Node.js 與 npm。')
    lab.run([npm,'ci'],cwd=frontend,timeout=300)
    lab.run([npm,'run','build:static','--','--snapshot',out],cwd=frontend,timeout=1200)
    lab.run(['node','scripts/snapshot-parity.mjs','--snapshot',out],cwd=frontend,timeout=300)
    base.parent.mkdir(parents=True,exist_ok=True)
    frontend.joinpath('out').replace(base)
    return base


class Pages:
    def __init__(self):
        config = lab.env_pairs()
        self.account = os.environ.get('CLOUDFLARE_ACCOUNT_ID') or config.get('CLOUDFLARE_ACCOUNT_ID','')
        self.token = os.environ.get('CLOUDFLARE_API_TOKEN') or config.get('CLOUDFLARE_API_TOKEN','')
        if not re.fullmatch('[0-9a-fA-F]{32}',self.account) or not self.token:
            raise RuntimeError('發布需要 Cloudflare Pages 的 account ID 與受限 API token。')
        self.api = f'https://api.cloudflare.com/client/v4/accounts/{self.account}/pages/projects/{PROJECT}'
        self.bin = shutil.which('npx.cmd' if os.name=='nt' else 'npx')
        if not self.bin:
            raise RuntimeError('找不到 npx。')

    def api_result(self, suffix='', method='GET'):
        reply=read_json(self.api+suffix,token=self.token,method=method)
        if not reply.get('success'):
            raise RuntimeError('Cloudflare Pages API 拒絕請求。')
        return reply['result']

    def live_deployment(self):
        deploy = self.api_result().get('canonical_deployment') or {}
        identifier = deploy.get('id','')
        if not re.fullmatch(r'[a-fA-F0-9-]{36}', identifier):
            raise RuntimeError('無法識別可回退的正式部署。')
        return deploy

    def upload(self, site, branch, marker):
        env = {**os.environ,'CLOUDFLARE_ACCOUNT_ID':self.account,'CLOUDFLARE_API_TOKEN':self.token}
        try:
            lab.run([self.bin,'--yes','wrangler@4.152.0','pages','deploy',str(site),
                     '--project-name',PROJECT,'--branch',branch,'--commit-hash',marker['commit'],
                     '--commit-message','research-'+marker['revision'][:20]],cwd=ROOT,env=env,timeout=300)
        except RuntimeError as error:
            raise RuntimeError(str(error).replace(self.token,'[REDACTED]')) from None

    def rollback(self, deployment):
        self.api_result(f'/deployments/{deployment}/rollback', 'POST')


def smoke(origin, marker, attempts=6):
    for retry in range(attempts):
        try:
            separator = '?revision=' + marker['revision'][:24]
            public = read_json(origin + '/data/research/latest.json' + separator)
            snapshot = read_json(origin + f'/snapshot/{marker["release_id"]}/v2/manifest.json' + separator)
            if (public['revision'],public['release_id'],public['commit'],snapshot['release_id']) == (
                marker['revision'], marker['release_id'], marker['commit'], marker['release_id']
            ):
                with urlopen(origin+BRIEF_PAGE+separator,timeout=15) as response:
                    if response.status == 200 and 'text/html' in response.headers.get('Content-Type',''):
                        if '每日研究簡報'.encode('utf-8') in response.read(1024 * 1024):
                            return True
        except (HTTPError, URLError, TimeoutError, ValueError, KeyError):
            pass
        if retry+1 < attempts:
            time.sleep(5)
    return False


def recover(pages, state_file):
    pending = state_file.with_name('pending.json')
    if not pending.is_file():
        return
    progress = json.loads(pending.read_bytes())
    marker, prior = progress['marker'], progress['previous_deployment']
    if smoke(SITE,marker,attempts=1):
        write_json(state_file, {**marker,'result':'recovered'})
    else:
        live = pages.live_deployment()
        metadata = (live.get('deployment_trigger') or {}).get('metadata') or {}
        if live['id'] != prior and metadata.get('commit_message') == 'research-'+marker['revision'][:20]:
            pages.rollback(prior)
            if pages.live_deployment()['id'] != prior:
                raise RuntimeError('上一個正式部署尚未恢復，待下次排程核對。')
    pending.unlink()


def publish(pages, site, marker, state_file):
    recover(pages,state_file)
    if smoke(SITE,marker,attempts=1):
        return 'already-live'
    if not smoke(f'https://{PREVIEW_BRANCH}.{PROJECT}.pages.dev',marker,attempts=1):
        pages.upload(site,PREVIEW_BRANCH,marker)
        if not smoke(f'https://{PREVIEW_BRANCH}.{PROJECT}.pages.dev',marker):
            raise RuntimeError('公開預覽未通過，正式站保留原部署。')
    prior = pages.live_deployment()['id']
    pending = state_file.with_name('pending.json')
    write_json(pending, {'previous_deployment':prior,'marker':marker})
    try:
        pages.upload(site,'main',marker)
    except (RuntimeError, TimeoutError):
        if smoke(SITE,marker):
            pending.unlink()
            return 'published'
        recover(pages,state_file)
        raise
    if smoke(SITE,marker):
        pending.unlink()
        return 'published'
    recover(pages,state_file)
    raise RuntimeError('正式網址未通過驗證。最新部署已重新核對。')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode',choices=('prepare','preview','publish'),default='prepare')
    args = parser.parse_args()
    local_time = datetime.now(timezone(timedelta(hours=8)))
    if args.mode=='publish' and local_time.time()<clock_time(7,30):
        return
    with lab.production('research-library-publisher') as (tag, _):
        record = lab.current_record(lab.read_ledger())
        if record['kind']=='rollback':
            raise RuntimeError('研究服務正在回退版本，已暫停公開簡報。')
        release = read_json(lab.API+'/api/v2/manifest')['release_id']
        if not re.fullmatch(r'[a-f0-9-]{36}',release):
            raise RuntimeError('無法取得正式研究版本。')
        state_file = WORK / (args.mode+'.json')
        pages = Pages() if args.mode!='prepare' else None
        if args.mode=='publish':
            recover(pages,state_file)
        state = json.loads(state_file.read_bytes()) if state_file.is_file() else {}
        payload = feed(release)
        if args.mode=='publish' and all(state.get(key)==value for key,value in [
                ('through',payload['through']),('release_id',release),('commit',record['commit'])]):
            return
        base = site_base(release,tag,record['commit'])
        with tempfile.TemporaryDirectory(dir=WORK,prefix='candidate-') as folder:
            site = Path(folder)/'site'
            shutil.copytree(base,site)
            marker = write_feed(site,release,payload,record['commit'])
            from app.public_snapshot import leak_findings
            secrets = [value for key,value in lab.env_pairs().items() if key in lab.SECRET_KEYS or key=='CLOUDFLARE_API_TOKEN']
            if leak_findings(site,secrets):
                raise RuntimeError('公開輸出未通過隱私驗證。')
            if read_json(lab.API+'/api/v2/manifest')['release_id']!=release:
                raise RuntimeError('研究版本在驗證途中已更新，請重試。')
            report = {'mode':args.mode,'items':len(payload['items']),**marker}
            if args.mode=='preview':
                pages.upload(site,PREVIEW_BRANCH,marker)
                if not smoke(f'https://{PREVIEW_BRANCH}.{PROJECT}.pages.dev',marker):
                    raise RuntimeError('公開預覽未通過。')
            elif args.mode=='publish':
                report['result'] = publish(pages,site,marker,state_file)
            write_json(state_file, report)
            print(json.dumps(report,ensure_ascii=False))


if __name__=='__main__':
    main()
