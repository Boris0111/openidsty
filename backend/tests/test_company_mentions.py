"""Offline: which companies a text names, against the real registry and the reviewed exception list."""
import pytest
import yaml
from app.company_mentions import CompanyMatcher, MentionRulesError, load_rules
from app.config import MAP_DIR
from app.import_map import read_doc


@pytest.fixture(scope='module')
def registry():
    documents = [read_doc(path)[0] for path in sorted((MAP_DIR / 'companies').glob('*.md'))]
    return [(data['entity-id'], [data['name-zh'], *data.get('aliases', [])], [listing['ticker'] for listing in data['listings']])
            for data in documents]


@pytest.fixture(scope='module')
def matcher(registry):
    return CompanyMatcher(registry, load_rules(known={key for key, _, _ in registry}))


@pytest.mark.parametrize('text,expected', [
    # A ticker is evidence only in capitals; its length does not matter.
    ('Improving LLM Serving Performance On Chiplet-Based GPUs, based on new data', set()),
    ('臺美韓能源三強聯手！GE Vernova、SK On 簽署合作', set()),
    ('SK ON 擴產；MOSFET ON/OFF 切換與 RDS(ON) 下降；MU-MIMO 天線', set()),
    ('財報後 ON 大漲', {'company-on'}),
    ('MU 盤後走高', {'company-mu'}),
    ('安森美調整產能', {'company-on'}),
    ('Onsemi expands SiC', {'company-on'}),
    ('onsemi expands SiC', {'company-on'}),
    ('CRWV / BE 飆漲', {'company-crwv'}),
    ('ONTO 創高；From Device Onto Wafer', {'company-onto'}),
    # English token boundaries and words that are also names.
    ('AMDOCS 提供軟體', set()),
    ('AMD與NVIDIA合作', {'company-amd', 'company-nvda'}),
    ('a 5 micron pitch on coherent optics; the screen; arm and meta', set()),
    ('Sub-Micron Overlay For Coherent Optics', set()),
    ('Micron And Coherent Report', {'company-mu', 'company-cohr'}),
    # Overlapping names: only the longest.
    ('新思科技財報優', {'company-snps'}),
    ('美超微出貨', {'company-smci'}),
    ('超微與思科', {'company-amd', 'company-csco'}),
    ('群聯電子推出 SSD', {'company-8299-two'}),
    ('台積電與臺積電', {'company-tsmc'}),
    # Names inside ordinary phrases.
    ('走私與租用東南亞資料中心算力成兩大途徑，降低算力成本', set()),
    ('力成擴充產能', {'company-6239-tw'}),
    ('人工智慧與機器人；環球晶片需求；全台半導體；侯永清論台灣半導體布局', set()),
    ('越南電力吃緊；電路串聯電阻', set()),
    ('外資重申南電買進；環球晶遭下修；聯電擴產', {'company-8046-tw', 'company-6488-two', 'company-2303-tw'}),
    # Found by reading the matches of the 2026-12-31 drill.
    ('報告期間 2026-12-01;FORM 8-K。正文請閱讀來源文件。', set()),
    ('美探針卡巨頭 FormFactor 獲唱多', {'company-form'}),
    ('高盛維持創意買進，創意 9 月營收創高', {'company-3443-tw'}),
    ('為支持創意發展而捐助文化創意', set()),
    ('黃仁勳說，創意是推動創新重要引擎；AI 創意×無人機；與時裝品牌展開創意合作', set()),
    ('營收' + '。' * 40 + '創意', set()),
    ('MPS 則在資料中心電源供應占有一席之地', {'company-mpwr'}),
    ('Sharing one GPU with MPS', set()),
    ('華新麗華攜世紀能源、高力成立新公司；市場過度聯想', set()),
    ('外資提高力成持股', {'company-6239-tw'}),
    ('MLCC 滲透 AI 伺服器仍處早期！大摩點名村田、三星、國巨成最大贏家', set()),
    ('Samsung and Murata raise MLCC prices', set()),
    ('三星電子談 MLCC 用量', {'company-005930-ks'}),
    ('MLCC 漲價' + '。' * 40 + '三星擴產 HBM', {'company-005930-ks'}),
    ('聯想發表伺服器', {'company-0992-hk'}),
    ('令人聯想到泡沫', set()),
    ('三星顯示器重啟投資；三星集團人事；Samsung Display', set()),
    ('意昂(E.ON)；向迪思科購買設備；藍思科技；市值型配息勝高股息？', set()),
    ('Building Coherent Multi-Die Systems；出售 Cree LED', set()),
    ('西門子能源財報佳；西門子歌美颯風機；Siemens Energy', set()),
    # Registered companies outside every segment list, and group names.
    ('聯發科投資小晶片公司', {'company-2454-tw'}),
    ('三星有望重返 HBM 營收第一', {'company-005930-ks'}),
    ('三星 SDI 與三星電機擴產', set()),
    ('2330.TW 創高，2330 元', {'company-tsmc'}),
])
def test_only_named_companies_match(matcher, text, expected):
    assert set(matcher.find(text)) == expected


def test_every_company_stays_findable_and_no_name_is_shared(registry, matcher):
    findable = set(matcher.names.values())
    assert [key for key, _, _ in registry if key not in findable] == []
    for key, names, _ in registry:
        assert any(set(matcher.find(name)) == {key} for name in names), key
        # An exception must never turn one company's name into another company.
        assert all(set(matcher.find(name)) <= {key} for name in names), key


def test_a_name_two_companies_share_is_no_evidence():
    matcher = CompanyMatcher([('a', ['Shared', 'Alpha'], []), ('b', ['Shared'], ['BB'])], {})
    assert matcher.find('Shared Alpha BB') == {'a': {'Alpha'}, 'b': {'BB'}}
    assert CompanyMatcher([], {}).find('Alpha') == {}


@pytest.mark.parametrize('change,message', [
    ({'ignore': [{'company': 'company-missing', 'names': ['X'], 'reason': 'r'}]}, '未知的公司 company-missing'),
    ({'extra': [{'company': 'company-on', 'names': ['X'], 'reason': ' '}]}, '缺少 reason'),
    ({'not-phrases': [{'phrases': [], 'reason': 'r'}]}, '非空文字'),
    ({'not-phrases': [{'phrases': ['X'], 'reason': 'r', 'note': 'n'}]}, '欄位必須是'),
    ({'needs-nearby': [{'company': 'company-on', 'names': ['X'], 'nearby': [], 'reason': 'r'}]}, '非空文字'),
    ({'unless-nearby': [{'company': 'company-on', 'names': ['X'], 'reason': 'r'}]}, '欄位必須是'),
    ({'ignored': []}, '未知的區段 ignored'),
])
def test_invalid_rules_are_refused(tmp_path, change, message):
    path = tmp_path / 'rules.yaml'
    path.write_text(yaml.safe_dump({'version': 'test', **change}, allow_unicode=True), encoding='utf-8')
    with pytest.raises(MentionRulesError, match=message):
        load_rules(path, known={'company-on'})
