import xml.etree.ElementTree as ET

import pytest

from app.research_brief_collect import bis_note, fomc_note, nvidia_note, source_entry
from app.research_brief_policy import highlight_matches, make_highlight, recent_highlights


def test_fomc_only_reads_the_explicit_target_range_in_the_statement():
    note = fomc_note('<div id="article"><p>The Committee decided to lower the target range for the federal funds rate to 3-3/4 to 4 percent.</p></div>')
    assert '調降' in note['title']
    assert '3.75% 至 4%' in note['summary']
    hike = fomc_note('<div id="article"><p>The Committee decided to raise the target range for the federal funds rate by 1/4 percentage point to 3-3/4 to 4 percent.</p></div>')
    assert '調升' in hike['title']
    with pytest.raises(ValueError):
        fomc_note('<div id="article"><p>The discount rate was maintained at 4 percent.</p></div>')


def test_policy_feed_skips_minutes_with_no_follow_up_request():
    post = ET.fromstring('<item><title>Minutes of the Federal Open Market Committee</title>'
                         '<link>https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm</link>'
                         '<pubDate>Wed, 28 Oct 2026 18:00:00 GMT</pubDate></item>')
    assert source_entry(post,'fed-fomc-brief',None) is None


def test_industry_and_institutional_notes_need_both_topic_and_evidence():
    assert nvidia_note('Testing ahead of hardware delivery', 'Kubernetes Mokka', 'Engineer') is None
    article=nvidia_note('Testing ahead of hardware delivery', 'Mokka can simulate in Kubernetes on CPU nodes with DSX Air', 'Engineer')
    assert '實機效能' in article['summary']
    assert bis_note('AI firms FX borrowing', 'AI firms are raising capital', '') is None
    report=bis_note('AI firms FX borrowing', 'Foreign currency financing expanded; larger firms increasingly issue bonds and smaller firms borrow mainly through US dollar loans', 'Researchers')
    assert '美元貸款' in report['summary']


def test_public_scope_and_recent_order():
    note={'author':'IEA','title':'報告標題','summary':'已核對的報告摘要','watch':'後續觀察'}
    one=make_highlight('iea-research-brief','2026-10-14','https://www.iea.org/reports/powering-ai/executive-summary',note)
    two=make_highlight('iea-research-brief','2026-11-22','https://www.iea.org/reports/electricity/executive-summary',note)
    assert highlight_matches(one)
    assert not highlight_matches({**one,'url':'https://www.iea.org@foreign.invalid/reports/powering-ai/executive-summary'})
    assert not highlight_matches({**one,'category':'macro'})
    assert not highlight_matches({**one,'internal':'hidden'})
    assert recent_highlights([one,two])==[two,one]
