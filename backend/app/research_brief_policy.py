"""The public fields and source identities shared by the brief reader and publisher."""
from datetime import date
import hashlib
import re
from urllib.parse import urlsplit


DISCLOSURES = {'twse-announcements': 'TWSE', 'tpex-announcements': 'TPEx', 'sec-submissions': 'SEC EDGAR'}
RESEARCH_SOURCES = {
    'fed-fomc-brief': ('Federal Reserve', 'macro', 'www.federalreserve.gov', r'/newsevents/pressreleases/monetary\d{8}a\.htm'),
    'nvidia-research-brief': ('NVIDIA Technical Blog', 'industry', 'developer.nvidia.com', r'/blog/[a-z0-9-]+/'),
    'bis-research-brief': ('BIS', 'institutional', 'www.bis.org', r'/publications/(?:bulletin|working-paper)-[a-z0-9-]+/?'),
    'iea-research-brief': ('IEA', 'institutional', 'www.iea.org', r'/reports/[a-z0-9-]+/executive-summary/?'),
}
MONITORED_RESEARCH = tuple(source for source in RESEARCH_SOURCES if source != 'iea-research-brief')
NOTE_FIELDS = {'title', 'summary', 'watch', 'author'}


def verified_url(source, url):
    _, _, host, path_pattern = RESEARCH_SOURCES[source]
    link = urlsplit(url)
    return link.scheme == 'https' and link.netloc == host and not link.query and not link.fragment and bool(re.fullmatch(path_pattern, link.path))


def make_highlight(source, day, url, note):
    name, category, *_ = RESEARCH_SOURCES[source]
    if not verified_url(source, url):
        raise ValueError('研究連結不在已登錄的原始文件範圍。')
    if set(note) != NOTE_FIELDS or any(
        not isinstance(value, str) or not value.strip() or len(value) > 360 or '<' in value or '>' in value
        for value in note.values()
    ):
        raise ValueError('研究簡報缺少合規的摘要、作者或觀察。')
    if date.fromisoformat(day).isoformat() != day:
        raise ValueError('研究簡報的來源日期格式無效。')
    identity = hashlib.sha256((source + ':' + url).encode()).hexdigest()[:24]
    return {'id': identity, 'date': day, 'source': source, 'publisher': name, 'category': category, 'url': url, **note}


def highlight_matches(item):
    source = item.get('source')
    if source not in RESEARCH_SOURCES:
        return False
    try:
        expected = make_highlight(source, item['date'], item['url'], {key: item[key] for key in NOTE_FIELDS})
    except (ValueError, KeyError, TypeError):
        return False
    return item == expected


def recent_highlights(items):
    groups = {category: [] for category in ('macro', 'industry', 'institutional')}
    for item in sorted(items, key=lambda row: (row['date'],row['id']), reverse=True):
        if item.get('category') in groups:
            group = groups[item['category']]
            if len(group) < 2:
                group.append(item)
    return [item for group in groups.values() for item in group]
