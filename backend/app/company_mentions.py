"""Which registered companies a text names. Deterministic: names, tickers and a reviewed exception list."""
from collections import defaultdict
from functools import lru_cache
import re
import unicodedata
import yaml
from .config import DATA_DIR

RULES_PATH = DATA_DIR / 'company-mention-rules.yaml'
RULE_FIELDS = {'ignore': {'company', 'names', 'reason'}, 'not-phrases': {'phrases', 'reason'}, 'extra': {'company', 'names', 'reason'},
               'needs-nearby': {'company', 'names', 'nearby', 'reason'}, 'unless-nearby': {'company', 'names', 'nearby', 'reason'}}
NEARBY_CHARACTERS = 40


class MentionRulesError(ValueError):
    pass


def load_rules(path=RULES_PATH, known=None):
    """The exception list; with `known`, every company it names must be one of those entity IDs."""
    rules = yaml.safe_load(path.read_text(encoding='utf-8')) or {}
    errors = [f'未知的區段 {key}' for key in rules if key not in {'version', *RULE_FIELDS}]
    for group, fields in RULE_FIELDS.items():
        for index, entry in enumerate(rules.get(group) or []):
            where = f'{group}[{index}]'
            if not isinstance(entry, dict) or set(entry) != fields:
                errors.append(f'{where}: 欄位必須是 {", ".join(sorted(fields))}')
                continue
            for values in (entry[field] for field in sorted(fields & {'names', 'phrases', 'nearby'})):
                if not isinstance(values, list) or not values or not all(isinstance(value, str) and value.strip() for value in values):
                    errors.append(f'{where}: 名稱必須是非空文字的清單')
            if not str(entry['reason'] or '').strip():
                errors.append(f'{where}: 缺少 reason')
            if known is not None and 'company' in fields and entry['company'] not in known:
                errors.append(f'{where}: 未知的公司 {entry["company"]}')
    if errors:
        raise MentionRulesError('公司比對例外清單有誤：\n' + '\n'.join(errors))
    return rules


@lru_cache(maxsize=1)
def default_rules():
    return load_rules()


def normalized(value):
    return unicodedata.normalize('NFKC', value).replace('臺', '台')


def written_forms(name):
    """English case carries meaning: `on` is a word and `ON` a ticker, so only headline and all-caps forms are added."""
    return {name, name[0].upper() + name[1:], name.upper()}


def is_word(character):
    return character.isascii() and character.isalnum()


class CompanyMatcher:
    """companies: (key, names, tickers) per company. The longest name at a position wins and its text is used up."""

    def __init__(self, companies, rules=None):
        rules = default_rules() if rules is None else rules
        # The legacy table is keyed by ticker, so an ignored name is ignored whatever the key.
        ignored = {normalized(name) for entry in rules.get('ignore') or [] for name in entry['names']}
        extra = defaultdict(list)
        for entry in rules.get('extra') or []:
            extra[entry['company']].extend(entry['names'])
        owners, tickers = defaultdict(set), set()
        for key, names, codes in companies:
            for name in map(normalized, [*names, *extra[key]]):
                if name.strip() and name not in ignored:
                    for form in written_forms(name):
                        owners[form].add(key)
            for code in map(normalized, codes):
                if code.strip() and code not in ignored:
                    owners[code].add(key)
                    tickers.add(code)
        self.names = {name: next(iter(keys)) for name, keys in owners.items() if len(keys) == 1}  # an ambiguous name is no evidence
        self.tickers = tickers
        blocked = {form for entry in rules.get('not-phrases') or [] for phrase in entry['phrases'] for form in written_forms(normalized(phrase))}
        # Like ignored names, these apply to the spelling whatever the key.
        self.needed, self.excluding = ({form: [normalized(clue) for clue in entry['nearby']] for entry in rules.get(group) or []
                                        for name in entry['names'] for form in written_forms(normalized(name))}
                                       for group in ('needs-nearby', 'unless-nearby'))
        self.starts = defaultdict(list)
        for term in {*self.names, *blocked}:
            # A name that is itself blocked stays blocked.
            self.starts[term[0]].append((term, None if term in blocked else self.names[term]))
        for terms in self.starts.values():
            terms.sort(key=lambda item: (-len(item[0]), item[0]))
        self.first = re.compile('[' + re.escape(''.join(sorted(self.starts))) + ']') if self.starts else None

    def supported(self, term, text, start, end):
        """Some names count only beside a reviewed clue, and some do not count beside one that points to another company."""
        around = text[max(0, start - NEARBY_CHARACTERS):start], text[end:end + NEARBY_CHARACTERS]
        near = lambda clues: any(clue in part for clue in clues for part in around)
        return (term not in self.needed or near(self.needed[term])) and not near(self.excluding.get(term, ()))

    def find(self, text):
        """{company key: the names and tickers found}, in order of first appearance."""
        text, found, position = normalized(text), {}, 0
        while self.first and (hit := self.first.search(text, position)):
            start = position = hit.start()
            position += 1
            for term, key in self.starts[text[start]]:
                end = start + len(term)
                if (not text.startswith(term, start)
                        or is_word(term[0]) and start and is_word(text[start - 1])
                        or is_word(term[-1]) and end < len(text) and is_word(text[end])):
                    continue
                if key is not None and self.supported(term, text, start, end):
                    found.setdefault(key, set()).add(term)
                position = end
                break
        return found


@lru_cache(maxsize=2)
def cached_matcher(companies):
    return CompanyMatcher(companies)


def release_companies(session, release):
    """Every company of a research release, with the names and listings its readers see."""
    from sqlalchemy import text
    rows = session.execute(text('''SELECT entity_id,name,data->'aliases' AS aliases,data->'listings' AS listings
        FROM research.entity_snapshots WHERE release_id=:release AND kind='company' ORDER BY entity_id'''), {'release': release}).mappings()
    return [(row['entity_id'], [row['name'], *(row['aliases'] or [])], [listing['ticker'] for listing in row['listings'] or []]) for row in rows]
