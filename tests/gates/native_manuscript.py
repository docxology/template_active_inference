"""Explicit post-render acceptance checks for P4-AI-MANUSCRIPT-1.

Run this file by path after the native stages. Ordinary development tests
precede rendering and cannot certify the final PDF and HTML.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

import pytest
import yaml
from pypdf import PdfReader

from manuscript.hydrate import format_variables, retarget_resolved_output_links, substitute_snake_case_tokens
from manuscript.variables import generate_variables
from visualizations.figure_registry import build_figure_registry_payload

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "docs/manuscript"
OUTPUT = ROOT / "output"
INDEX = OUTPUT / "web/index.html"
PDF = OUTPUT / "pdf/template_active_inference_combined.pdf"
TOKEN = re.compile(r"\{\{[a-z][a-z0-9_]*(?::\.\d+f)?\}\}")
NUMBER = re.compile(r"(?<![\w.])[+-]?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?")


def _require_output(path: Path) -> None:
    assert path.is_file() and path.resolve() == path and path.stat().st_size, f"missing or redirected format: {path}"


def test_declared_formats_are_present_and_bound(tmp_path: Path) -> None:
    formats = yaml.safe_load((SOURCE / "config.yaml").read_bytes())["render"]["formats"]
    assert {key for key, enabled in formats.items() if enabled} == {"pdf", "html"}
    manifest = json.loads((OUTPUT / "reports/artifact_manifest.json").read_bytes())
    assert not manifest["issues"]
    for path in (INDEX, PDF):
        with pytest.raises(AssertionError, match="missing or redirected format"):
            _require_output(tmp_path / path.name)
        _require_output(path)
        relative = path.relative_to(ROOT).as_posix()
        [entry] = [row for row in manifest["entries"] if row["path"] == relative]
        assert entry["size_bytes"] == path.stat().st_size
        assert entry["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
    reader = PdfReader(PDF)
    assert reader.pages
    pages = [page.extract_text() for page in reader.pages]
    assert any(page.strip() for page in pages)
    assert not [i for i, page in enumerate(pages, 1) if TOKEN.search(page)]
    assert not TOKEN.search(INDEX.read_text(encoding="utf-8"))


def test_every_hydrated_section_matches_same_run_inputs() -> None:
    """Check the exact substitution site, including repeated values and precision."""
    variables = json.loads((OUTPUT / "data/manuscript_variables.json").read_bytes())
    current = format_variables(generate_variables(ROOT, require_analysis_outputs=True))
    saved = format_variables(variables)
    sources = sorted(SOURCE.glob("[0-9][0-9]_*.md"))
    assert sources
    for source in sources:
        text = source.read_text(encoding="utf-8")
        expected, unknown = substitute_snake_case_tokens(text, current)
        assert not unknown, source.name
        assert substitute_snake_case_tokens(text, saved) == (expected, []), source.name
        hydrated = OUTPUT / "manuscript" / source.name
        assert hydrated.read_text(encoding="utf-8") == retarget_resolved_output_links(expected), source.name


class _RenderedIndex(HTMLParser):
    """Collect Pandoc figure bindings and citation targets in the combined document."""

    def __init__(self, html: str) -> None:
        super().__init__()
        self.label = ""
        self.in_caption = False
        self.images: dict[str, dict[str, str]] = {}
        self.captions: dict[str, str] = {}
        self.full_size: dict[str, str] = {}
        self.citations: list[tuple[list[str], list[str]]] = []
        self.citation_depth = 0
        self.references: list[str] = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        fields = {key: value or "" for key, value in attrs}
        identifier = fields.get("id", "")
        if tag == "figure":
            self.label = identifier if identifier.startswith("fig:") else ""
        if self.label and "figure-full-size-link" in fields.get("class", "").split():
            assert self.label not in self.full_size, self.label
            self.full_size[self.label] = fields["href"]
        if self.label and tag == "img":
            assert self.label not in self.images, self.label
            self.images[self.label] = fields
        if self.label and tag == "figcaption":
            self.in_caption = True
            self.captions[self.label] = ""
        if "data-cites" in fields:
            assert tag == "span" and not self.citation_depth and fields["data-cites"].strip()
            self.citations.append((fields["data-cites"].split(), []))
            self.citation_depth = 1
        elif tag == "span" and self.citation_depth:
            self.citation_depth += 1
        if tag == "a" and fields.get("href", "").startswith("#ref-"):
            assert self.citation_depth, "reference link outside a citation"
            self.citations[-1][1].append(fields["href"][5:])
        if identifier.startswith("ref-"):
            self.references.append(identifier[4:])

    def handle_endtag(self, tag: str) -> None:
        if tag == "span" and self.citation_depth:
            self.citation_depth -= 1
        if tag == "figcaption":
            self.in_caption = False
        if tag == "figure":
            self.label = ""

    def handle_data(self, data: str) -> None:
        if self.label and self.in_caption:
            self.captions[self.label] += data


def _caption_text(text: str) -> str:
    """Account for Pandoc's inline math delimiters, code spans and smart punctuation."""
    unwrapped = text.replace(r"\(", "$").replace(r"\)", "$").replace("`", "")
    return " ".join(unwrapped.translate(str.maketrans("−–’“”", "--'\"\"")).split())


def _check_figure(image: dict[str, str], caption: str, record: dict) -> None:
    label = record["label"]
    assert image["src"] == "../figures/" + record["filename"], f"wrong image for {label}"
    assert image.get("alt", "").strip() and image["data-fig-alt"] == record["alt_text"], f"description for {label}"
    body = re.sub(r"^Figure\s+\d+:\s*", "", " ".join(caption.split()))
    assert body and _caption_text(body) == _caption_text(record["caption"]), f"caption for {label}"


def test_html_uses_registered_figures_descriptions_and_caption_values() -> None:
    page = _RenderedIndex(INDEX.read_text(encoding="utf-8"))
    registry = json.loads((OUTPUT / "figures/figure_registry.json").read_bytes())
    variables = json.loads((OUTPUT / "data/manuscript_variables.json").read_bytes())
    assert registry == build_figure_registry_payload(ROOT, variables)
    assert page.images.keys() == registry.keys() == page.captions.keys() == page.full_size.keys()
    for label, record in registry.items():
        _require_output(OUTPUT / "figures" / record["filename"])
        assert page.full_size[label] == page.images[label]["src"], label
        _check_figure(page.images[label], page.captions[label], record)


def test_html_rejects_wrong_source_visual_and_stale_statistic() -> None:
    registry = json.loads((OUTPUT / "figures/figure_registry.json").read_bytes())
    record = registry["fig:si_belief_entropy_curve"]
    image = {"src": "../figures/" + record["filename"], "alt": record["caption"], "data-fig-alt": record["alt_text"]}
    _check_figure(image, record["caption"], record)
    wrong = "../figures/" + registry["fig:si_tmaze_actions"]["filename"]
    with pytest.raises(AssertionError, match="wrong image"):
        _check_figure({**image, "src": wrong}, record["caption"], record)
    changed, count = NUMBER.subn("99999.1234", record["caption"], count=1)
    assert count == 1
    with pytest.raises(AssertionError, match="caption for"):
        _check_figure(image, changed, record)


def _check_citations(page: _RenderedIndex, required: set[str], bibliography: set[str]) -> None:
    cited = {key for group, _ in page.citations for key in group}
    assert not page.citation_depth
    assert required and required <= cited <= bibliography
    for keys, links in page.citations:
        # Citeproc may sort a group by author, but cannot move a target to another group.
        assert Counter(keys) == Counter(links), "citation targets differ from cited keys"
    assert cited <= set(page.references) <= bibliography
    assert len(set(page.references)) == len(page.references)


def test_html_citations_and_reference_targets_match_the_source() -> None:
    html = INDEX.read_text(encoding="utf-8")
    page = _RenderedIndex(html)
    sources = json.loads((OUTPUT / "data/scholarship_source_matrix.json").read_bytes())
    required = set(sources["expected_sources"])
    bibliography = set(re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", (SOURCE / "references.bib").read_text(encoding="utf-8")))
    _check_citations(page, required, bibliography)


def test_html_rejects_citation_swap_even_when_global_counts_match() -> None:
    wrong = _RenderedIndex(
        '<span data-cites="one"><a href="#ref-two">One</a></span>'
        '<span data-cites="two"><a href="#ref-one">Two</a></span>'
        '<div id="ref-one"></div><div id="ref-two"></div>'
    )
    with pytest.raises(AssertionError, match="citation targets differ"):
        _check_citations(wrong, {"one", "two"}, {"one", "two"})
