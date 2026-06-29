"""
utils/sanitize.py — Input sanitization utilities for XSS and SQLi defense.

SQLite parameterized queries (? placeholders) already prevent SQL injection at the
driver level. This module adds defense-in-depth by stripping HTML tags and dangerous
patterns from user-supplied free-text before they are stored or forwarded.

Primary goal: prevent stored XSS — malicious HTML/JS saved to the DB and later
rendered in the React frontend.
"""

from __future__ import annotations

import re

# ── Compiled patterns (module-level for performance) ──────────────────────────

# Matches any HTML / XML tag: <script>, <img onerror=...>, </div>, etc.
_HTML_TAG_RE = re.compile(r"<[^>]+>", re.IGNORECASE)

# Matches javascript: URI scheme (can appear in href/src attributes)
_JS_URI_RE = re.compile(r"javascript\s*:", re.IGNORECASE)

# Null bytes — break string comparisons and can bypass filters
_NULL_BYTE_RE = re.compile(r"\x00")

# SQL comment sequences that are not valid in any user-supplied text
# Note: parameterized queries already prevent injection; this is defense-in-depth
_SQL_COMMENT_RE = re.compile(r"(/\*.*?\*/|--[^\n]*)", re.DOTALL)

# Collapse multiple whitespace characters into a single space
_WHITESPACE_RE = re.compile(r"\s+")


# ── Public API ────────────────────────────────────────────────────────────────

def sanitize_text(value: str | None, max_length: int = 500) -> str:
    """
    Sanitize a single user-supplied string.

    Steps applied (in order):
    1. Return empty string for None / non-string input.
    2. Strip null bytes.
    3. Remove SQL comment sequences (defense-in-depth only).
    4. Remove all HTML / XML tags.
    5. Remove javascript: URI patterns.
    6. Normalize whitespace to single spaces and strip leading/trailing space.
    7. Truncate to max_length.

    Args:
        value:      The raw user-supplied string.
        max_length: Maximum allowed character length after sanitization (default 500).

    Returns:
        A cleaned, safe string.
    """
    if not isinstance(value, str):
        return ""

    # 1. Null bytes
    value = _NULL_BYTE_RE.sub("", value)

    # 2. SQL comment sequences
    value = _SQL_COMMENT_RE.sub("", value)

    # 3. HTML tags
    value = _HTML_TAG_RE.sub("", value)

    # 4. javascript: URIs
    value = _JS_URI_RE.sub("", value)

    # 5. Normalize whitespace
    value = _WHITESPACE_RE.sub(" ", value).strip()

    # 6. Truncate
    return value[:max_length]


def sanitize_list(items: list[str] | None, max_length: int = 100) -> list[str]:
    """
    Sanitize every string in a list, dropping empty results.

    Args:
        items:      The raw list of user-supplied strings.
        max_length: Per-item maximum character length (default 100).

    Returns:
        A new list of cleaned, non-empty strings.
    """
    if not items:
        return []
    return [cleaned for raw in items if (cleaned := sanitize_text(raw, max_length))]
