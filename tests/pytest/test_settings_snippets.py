"""Smoke tests for the user-facing configuration snippets in ``docs/settings``.

These files are meant to be copied verbatim into AI clients (Claude Desktop,
VS Code, Openapi's own MCP config).  A small drift -- invalid JSON, a leaked
token literal or a broken ``${input:...}`` placeholder -- would silently break
everybody who copies them, so we guard them here.

See issue #19 and ``docs/testing.md``.
"""

import json
import re
from pathlib import Path

import pytest


SETTINGS_DIR = Path(__file__).resolve().parents[2] / "docs" / "settings"
SETTINGS_FILES = sorted(SETTINGS_DIR.glob("*.json"))

# A token-looking literal: a long run (>=24) of hex/base62 characters.  Real
# secrets must never be committed; the docs should use ``${input:...}``
# placeholders or obviously-fake values instead.
TOKEN_LITERAL = re.compile(r"[A-Za-z0-9]{24,}")
# Placeholders we *do* allow to contain long runs, e.g. ``${input:OpenapiToken}``.
PLACEHOLDER = re.compile(r"\$\{input:[^}]+\}")


def _strip_placeholders(text: str) -> str:
    return PLACEHOLDER.sub("", text)


def test_settings_dir_has_snippets():
    """Guard against the whole directory being renamed/emptied unnoticed."""
    assert SETTINGS_FILES, f"no JSON snippets found in {SETTINGS_DIR}"


@pytest.mark.parametrize("path", SETTINGS_FILES, ids=lambda p: p.name)
def test_settings_snippet_is_valid_json(path):
    """Every snippet must parse as JSON so clients can load it."""
    json.loads(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("path", SETTINGS_FILES, ids=lambda p: p.name)
def test_settings_snippet_has_no_token_literal(path):
    """Fail if a token-looking literal is committed instead of a placeholder."""
    text = path.read_text(encoding="utf-8")
    # ``password: true`` style promptString inputs legitimately carry no value;
    # only inspect the actual string content with placeholders removed.
    scrubbed = _strip_placeholders(text)
    match = TOKEN_LITERAL.search(scrubbed)
    assert match is None, (
        f"{path.name} contains a token-looking literal {match.group(0)!r}; "
        "use a ${input:...} placeholder or an obviously-fake value instead"
    )