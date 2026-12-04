"""Human-text output guard. Keep normal source links; reject tool artifacts.

Never run this on opaque IDs, revision tokens or machine permission evidence.
Reviewers/publishers reject a polluted source and request a new writer round;
they must not silently edit the canonical Doc or manufacture a clean snapshot.
"""
import re
URL=re.compile(r'https?://[^\s<>]+')
MARKER=re.compile(r'(?:[\ue200-\ue203][^\n]*?[\ue201\ue203]|【[^】\n]*†[^】\n]*】|(?:cite)?turn\d+(?:view|search|fetch|file|image)\d+|\bcite\b)',re.I)


def require_plain(value):
    if not isinstance(value,str):raise ValueError('human text must be a string')
    if MARKER.search(URL.sub('',value)):
        raise ValueError('tool citation artifact: rewrite human text using plain source links')
    return value


def human_values(value):
    """Validate text payloads recursively; callers select only human fields."""
    if isinstance(value,str):require_plain(value)
    elif isinstance(value,dict):
        for v in value.values():human_values(v)
    elif isinstance(value,(tuple,list)):
        for v in value:human_values(v)
    return value
