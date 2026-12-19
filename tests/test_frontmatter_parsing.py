"""End-to-end tests for clipping frontmatter YAML parsing through ClippingProcessor."""

from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, patch

import yaml

from clipping_watcher import ClippingProcessor

ARTICLE_HTML = (
    "<html><head><title>Article Page</title></head>"
    "<body><article><p>" + ("Extracted article body text. " * 20) + "</p></article></body></html>"
)


def _mock_http_get(html: str = ARTICLE_HTML):
    response = MagicMock()
    response.content = html.encode("utf-8")
    response.raise_for_status.return_value = None
    return MagicMock(return_value=response)


def _make_processor(tmp_path: Path) -> tuple[ClippingProcessor, Path, Path]:
    clippings_dir = tmp_path / "clippings"
    processed_dir = tmp_path / "processed"
    clippings_dir.mkdir()
    config = {
        "paths": {
            "clippings_dir": str(clippings_dir),
            "processed_dir": str(processed_dir),
        },
        "llm": {
            "provider": "ollama",
            "model": "test",
            "base_url": "http://localhost:11434",
            "api_key": None,
        },
        "extraction": {"min_content_length": 100},
    }
    processor = ClippingProcessor(config)
    mock_provider = MagicMock()
    mock_provider.summarize.return_value = "Mock AI summary."
    processor.llm_provider = mock_provider
    return processor, clippings_dir, processed_dir


def _parse_processed_note(note_path: Path) -> tuple[dict, str]:
    text = note_path.read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"Expected YAML frontmatter in {note_path.name}"
    _, fm_raw, body = text.split("---\n", 2)
    return yaml.safe_load(fm_raw), body


def test_empty_author_and_published_stay_empty(tmp_path: Path) -> None:
    """Betterfox-shaped clipping with empty author and published leaves both empty."""
    clipping_text = """---
title: "yokoffing/Betterfox: Firefox user.js for optimal privacy"
source: "https://github.com/yokoffing/Betterfox"
author:
published:
created: 2026-06-25
description: "Firefox user.js for speed, privacy, and security."
tags:
  - "clippings"
---
# Betterfox

Firefox user.js for speed, privacy, and security.
"""
    processor, clippings_dir, processed_dir = _make_processor(tmp_path)
    clipping = clippings_dir / "betterfox.md"
    clipping.write_text(clipping_text, encoding="utf-8")

    with patch("requests.get", _mock_http_get()):
        processor.process_clipping(str(clipping))

    files = list(processed_dir.iterdir())
    assert len(files) == 1
    today = datetime.now().strftime("%Y%m%d")
    assert files[0].name == f"yokoffingBetterfox Firefox user.js for optimal pri_{today}.md"

    fm, body = _parse_processed_note(files[0])
    assert fm["title"] == "yokoffing/Betterfox: Firefox user.js for optimal privacy"
    assert fm["source"] == "https://github.com/yokoffing/Betterfox"
    assert fm["author"] == ""
    assert fm["published"] == ""
    assert "## AI Summary" in body
    assert "## My Notes" in body
    assert "## Linked Projects/Domains" in body


def test_wikilink_author_list_gives_plain_name(tmp_path: Path) -> None:
    """Clippings listing authors as wikilinks produce the plain name."""
    clipping_text = """---
title: "Wikilink Author Article"
source: "https://example.com/wikilink-author"
author:
  - "[[Jane Doe]]"
published: 2026-03-10
created: 2026-03-11
tags:
  - "clippings"
---
Article body text.
"""
    processor, clippings_dir, processed_dir = _make_processor(tmp_path)
    clipping = clippings_dir / "wikilink.md"
    clipping.write_text(clipping_text, encoding="utf-8")

    with patch("requests.get", _mock_http_get()):
        processor.process_clipping(str(clipping))

    files = list(processed_dir.iterdir())
    assert len(files) == 1
    today = datetime.now().strftime("%Y%m%d")
    assert files[0].name == f"Wikilink Author Article_{today}.md"

    fm, body = _parse_processed_note(files[0])
    assert fm["title"] == "Wikilink Author Article"
    assert fm["source"] == "https://example.com/wikilink-author"
    assert fm["author"] == "Jane Doe"
    assert fm["published"] == "2026-03-10"
    assert "## AI Summary" in body
    assert "## My Notes" in body
    assert "## Linked Projects/Domains" in body


def test_source_and_title_read_from_frontmatter(tmp_path: Path) -> None:
    """Frontmatter source takes precedence over URLs in the body."""
    clipping_text = """---
title: "Frontmatter Title"
source: "https://example.com/canonical"
author: "Plain Author"
published: "2026-04-01"
---
See also https://example.com/other-link in the body.
"""
    processor, clippings_dir, processed_dir = _make_processor(tmp_path)
    clipping = clippings_dir / "frontmatter_source.md"
    clipping.write_text(clipping_text, encoding="utf-8")

    with patch("requests.get", _mock_http_get()):
        processor.process_clipping(str(clipping))

    files = list(processed_dir.iterdir())
    assert len(files) == 1
    today = datetime.now().strftime("%Y%m%d")
    assert files[0].name == f"Frontmatter Title_{today}.md"

    fm, body = _parse_processed_note(files[0])
    assert fm["title"] == "Frontmatter Title"
    assert fm["source"] == "https://example.com/canonical"
    assert fm["author"] == "Plain Author"
    assert fm["published"] == "2026-04-01"
    assert "## AI Summary" in body
    assert "## My Notes" in body


def test_body_url_used_when_frontmatter_has_no_url(tmp_path: Path) -> None:
    """When frontmatter has no URL, the first URL in the body is used."""
    clipping_text = """---
title: "Body URL Fallback"
source:
author:
published:
---
Check out https://example.com/from-body and https://example.com/second.
"""
    processor, clippings_dir, processed_dir = _make_processor(tmp_path)
    clipping = clippings_dir / "body_url.md"
    clipping.write_text(clipping_text, encoding="utf-8")

    with patch("requests.get", _mock_http_get()):
        processor.process_clipping(str(clipping))

    files = list(processed_dir.iterdir())
    assert len(files) == 1
    today = datetime.now().strftime("%Y%m%d")
    assert files[0].name == f"Body URL Fallback_{today}.md"

    fm, body = _parse_processed_note(files[0])
    assert fm["title"] == "Body URL Fallback"
    assert fm["source"] == "https://example.com/from-body"
    assert fm["author"] == ""
    assert fm["published"] == ""
    assert "## AI Summary" in body
    assert "## My Notes" in body


def test_clipping_without_any_url_is_skipped(tmp_path: Path) -> None:
    """When neither frontmatter nor body has a URL, no processed note is written."""
    clipping_text = """---
title: "No URL Clipping"
author:
published:
---
Just some plain notes with no links anywhere.
"""
    processor, clippings_dir, processed_dir = _make_processor(tmp_path)
    clipping = clippings_dir / "no_url.md"
    clipping.write_text(clipping_text, encoding="utf-8")

    with patch("requests.get", _mock_http_get()):
        processor.process_clipping(str(clipping))

    assert list(processed_dir.iterdir()) == []


def test_malformed_yaml_degrades_gracefully_to_body_url(tmp_path: Path) -> None:
    """Malformed YAML frontmatter is treated as missing and falls back to the body URL."""
    clipping_text = """---
title: "Unterminated quote
author: [broken, yaml
published: : invalid
---
Read more at https://example.com/after-malformed-yaml in the body.
"""
    processor, clippings_dir, processed_dir = _make_processor(tmp_path)
    clipping = clippings_dir / "malformed.md"
    clipping.write_text(clipping_text, encoding="utf-8")

    with patch("requests.get", _mock_http_get()):
        processor.process_clipping(str(clipping))

    files = list(processed_dir.iterdir())
    assert len(files) == 1
    today = datetime.now().strftime("%Y%m%d")
    assert files[0].name == f"_{today}.md"

    fm, body = _parse_processed_note(files[0])
    assert fm["title"] == ""
    assert fm["source"] == "https://example.com/after-malformed-yaml"
    assert fm["author"] == ""
    assert fm["published"] == ""
    assert "## AI Summary" in body
    assert "## My Notes" in body


def test_non_mapping_yaml_degrades_gracefully_to_body_url(tmp_path: Path) -> None:
    """Valid YAML that is not a mapping is treated as missing frontmatter."""
    clipping_text = """---
- just
- a list
---
Link in body: https://example.com/from-list-yaml
"""
    processor, clippings_dir, processed_dir = _make_processor(tmp_path)
    clipping = clippings_dir / "list_yaml.md"
    clipping.write_text(clipping_text, encoding="utf-8")

    with patch("requests.get", _mock_http_get()):
        processor.process_clipping(str(clipping))

    files = list(processed_dir.iterdir())
    assert len(files) == 1
    fm, body = _parse_processed_note(files[0])
    assert fm["title"] == ""
    assert fm["source"] == "https://example.com/from-list-yaml"
    assert fm["author"] == ""
    assert fm["published"] == ""
    assert "## AI Summary" in body
