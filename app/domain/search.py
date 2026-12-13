from __future__ import annotations

import re
from difflib import SequenceMatcher

_WORD_RE = re.compile(r'[a-z0-9]+')

_EXACT_SCORE = 100.0
_PREFIX_SCORE = 90.0
_SUBSTRING_SCORE = 75.0
_ACRONYM_SCORE = 85.0
_ACRONYM_PREFIX_SCORE = 70.0
_ALL_WORDS_PREFIX_SCORE = 60.0
_FUZZY_WEIGHT = 40.0
_FUZZY_THRESHOLD = 0.72


def _tokenize(text: str) -> list[str]:
    return _WORD_RE.findall(text.lower())


def _acronym(tokens: list[str]) -> str:
    return ''.join(token[0] for token in tokens if token)


def _every_query_word_prefixes_a_distinct_target_word(query_tokens: list[str], target_tokens: list[str]) -> bool:
    unmatched_targets = list(target_tokens)
    for query_token in query_tokens:
        for index, target_token in enumerate(unmatched_targets):
            if target_token.startswith(query_token):
                del unmatched_targets[index]
                break
        else:
            return False
    return bool(query_tokens)


def _fuzzy_ratio(query: str, text: str, tokens: list[str]) -> float:
    best_ratio = SequenceMatcher(None, query, text).ratio()
    for token in tokens:
        best_ratio = max(best_ratio, SequenceMatcher(None, query, token).ratio())
    return best_ratio


def _field_score(query_tokens: list[str], query: str, field_text: str) -> float:
    if not field_text:
        return 0.0
    lowered = field_text.lower()
    tokens = _tokenize(field_text)
    if not tokens:
        return 0.0

    if lowered == query:
        return _EXACT_SCORE
    if lowered.startswith(query):
        return _PREFIX_SCORE
    if query in lowered:
        return _SUBSTRING_SCORE

    acronym = _acronym(tokens)
    if len(query) >= 2:
        if acronym == query:
            return _ACRONYM_SCORE
        if acronym.startswith(query):
            return _ACRONYM_PREFIX_SCORE

    if _every_query_word_prefixes_a_distinct_target_word(query_tokens, tokens):
        return _ALL_WORDS_PREFIX_SCORE

    fuzzy_ratio = _fuzzy_ratio(query, lowered, tokens)
    if fuzzy_ratio >= _FUZZY_THRESHOLD:
        return _FUZZY_WEIGHT * fuzzy_ratio

    return 0.0


def match_score(query: str, *fields: str) -> float:
    query = query.strip().lower()
    if not query:
        return 1.0
    query_tokens = _tokenize(query)
    if not query_tokens:
        return 0.0
    return max((_field_score(query_tokens, query, field) for field in fields if field), default=0.0)
