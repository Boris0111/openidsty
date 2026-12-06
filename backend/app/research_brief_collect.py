"""Extract only the facts supported by the first-party source rules for the daily brief."""
from datetime import datetime, timedelta, timezone
from fractions import Fraction
import re
from xml.etree import ElementTree
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup

from .industry_connectors import parse_date, record
from .research_brief_policy import make_highlight, verified_url


RATE = r'(?:\d+(?:\.\d+)?(?:-\d+/\d+)?|\d+/\d+)'
DECISION = re.compile(
    rf'\b(maintain|lower|reduce|raise|increase) the target range for the federal funds rate '
    rf'(?:by {RATE} percentage points? )?(?:at|to) ({RATE}) to ({RATE}) percent\b', re.I
)
EASTERN = ZoneInfo('America/New_York')


def rate_value(value):
    whole, dash, fraction = value.partition('-')
    return Fraction(whole) + Fraction(fraction) if dash else Fraction(whole)


def fomc_note(page):
    soup = BeautifulSoup(page, 'html.parser')
    article = soup.select_one('#article')
    paragraph_text = ' '.join(p.get_text(' ', strip=True) for p in article.select('p')) if article else ''
    changes = set(DECISION.findall(paragraph_text.translate(str.maketrans({'–': '-', '‑': '-'}))))
    if len(changes) != 1:
        raise ValueError('FOMC 聲明未取得唯一的政策利率區間。')
    action, low, high = changes.pop()
    low, high = rate_value(low), rate_value(high)
    if not 0 <= low < high <= 30:
        raise ValueError('FOMC 政策利率區間不符合已支援的格式。')
    verbs = {'maintain': '維持', 'lower': '調降', 'reduce': '調降', 'raise': '調升', 'increase': '調升'}
    position = verbs[action.lower()]
    return {
        'title': f'Fed {position}聯邦基金利率目標區間',
        'summary': f'FOMC 聲明確認，將聯邦基金利率目標區間{position}在 {float(low):g}% 至 {float(high):g}%。',
        'watch': '追蹤下一次利率決議及實質利率，再對照資料中心開發商的融資條件與資本支出。單次決策不足以推定投資方向。',
        'author': 'Federal Open Market Committee',
    }


def nvidia_note(title, body, author):
    if not author:
        return None
    body = body.lower()
    if 'ahead of hardware delivery' in title.lower() and all(term in body for term in ('mokka', 'dsx air', 'kubernetes', 'cpu nodes', 'simulate')):
        return {
            'title': 'NVIDIA 工程團隊說明如何在硬體到貨前驗證 AI 叢集軟體',
            'summary': '作者以 Mokka 在 CPU 節點模擬 GPU 等基礎設施，讓團隊先在 Kubernetes 測試 GPU 軟體堆疊，再用 DSX Air 模擬多節點配置。這類模擬可演練部署與故障處置，實機效能仍需另外測試。',
            'watch': '追蹤軟體預驗收是否納入整櫃交付，以及實機網路與熱負載的驗收條件。',
            'author': author,
        }
    if 'liquid-cooled' in title.lower() and all(term in body for term in ('mission control', 'mqtt', 'building management system', 'leak')):
        return {
            'title': 'NVIDIA 工程團隊說明 AI 機櫃液冷的漏液協同處置',
            'summary': '作者描述 Mission Control 如何透過 MQTT 和樓宇管理系統交換訊息。發生漏液時，運算端可暫停工作並隔離節點，設施端可依既有策略控制電力與冷卻閥門。',
            'watch': '追蹤漏液隔離範圍與機櫃、自動控制和 CDU 之間的介面能否納入交付驗收。',
            'author': author,
        }
    return None


def bis_note(title, description, author):
    title, description = title.lower(), description.lower()
    if not (('ai firm' in title or 'artificial intelligence firm' in title)
            and all(term in description for term in ('foreign currency', 'larger firms increasingly issue bonds',
                                                     'smaller firms borrow mainly through us dollar loans'))):
        return None
    return {
        'title': 'BIS 研究指出 AI 企業的外幣融資方式因規模而異',
        'summary': 'BIS 研究觀察到，AI 企業擴大外幣融資。規模較大的公司更常以多種幣別發債，規模較小的公司主要透過美元貸款籌資。',
        'watch': '比較 AI 企業的債券幣別、美元貸款比重與避險安排，避免用單一利率指標解讀整個產業的融資條件。',
        'author': author or 'BIS Bulletin',
    }


def source_entry(entry, source, http, cutoff=None):
    title = (entry.findtext('{*}title') or '').strip()
    link = entry.find('{*}link[@rel="alternate"]')
    url = link.get('href') if link is not None else (entry.findtext('{*}link') or '').strip()
    if not url or not verified_url(source, url):
        return None
    published, precision = parse_date(entry.findtext('{*}pubDate') or entry.findtext('{*}published') or entry.findtext('{*}date'))
    if published is None or published > datetime.now(timezone.utc) or cutoff and published < cutoff:
        return None

    author = (entry.findtext('{*}author/{*}name') or entry.findtext('{*}creator') or '').strip()
    day = published.date()
    if source == 'fed-fomc-brief':
        if title != 'Federal Reserve issues FOMC statement':
            return None
        response = http.get(url)
        if str(response.url) != url:
            raise ValueError('FOMC 原文網址已轉向。')
        note = fomc_note(response.text)
        day = published.astimezone(EASTERN).date()
        if day.strftime('%Y%m%d') not in url:
            raise ValueError('FOMC 聲明網址與發布日期不一致。')
    elif source == 'nvidia-research-brief':
        topic = title.lower()
        if 'ahead of hardware delivery' not in topic and not ('liquid-cooled' in topic and 'mission control' in topic):
            return None
        response = http.get(url)
        if str(response.url) != url:
            raise ValueError('NVIDIA 技術文章原文網址已轉向。')
        article = BeautifulSoup(response.text, 'html.parser').select_one('.entry-content')
        if not article:
            raise ValueError('NVIDIA 技術文章未能取得正文。')
        body = ' '.join(paragraph.get_text(' ',strip=True) for paragraph in article.select('p'))
        note = nvidia_note(title, body, '第一作者 '+author if author else '')
        if not note:
            raise ValueError('NVIDIA 技術文章尚未核對必要的事實與作者。')
    else:
        note = bis_note(title, entry.findtext('{*}description') or '', '第一作者 '+author if author else '')

    if not note:
        return None
    highlight = make_highlight(source, day.isoformat(), url, note)
    return record(note['title'], note['summary'], url, published, precision, raw={'research_brief': highlight})


def fetch_briefs(definition, http):
    response = http.get(definition['url'])
    if len(response.content) > 4_000_000 or re.search(r'<!DOCTYPE|<!ENTITY',response.text,re.I):
        raise ValueError('研究來源 feed 超出安全解析範圍。')
    root = ElementTree.fromstring(response.content)
    entries = root.findall('.//{*}item') or root.findall('.//{*}entry')
    if not entries:
        raise ValueError('研究來源沒有取得可解析的項目。')
    cutoff = datetime.now(timezone.utc) - timedelta(days=definition.get('_backfill_days',90))
    rows, errors = {}, []
    for entry in entries[:35]:
        try:
            row = source_entry(entry, definition['id'], http, cutoff)
        except ValueError as error:
            errors.append(str(error))
            continue
        if row:
            rows[row['url']] = row
    if errors and not rows:
        raise ValueError('；'.join(dict.fromkeys(errors)))
    for row in rows.values():
        if errors:
            row['raw']['adapter_warnings'] = list(dict.fromkeys(errors))
    return list(rows.values()), []
