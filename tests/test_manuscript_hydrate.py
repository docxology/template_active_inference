from pathlib import Path

import re

from manuscript.hydrate import format_variables, substitute_snake_case_tokens, write_resolved_manuscript
from manuscript.variables import generate_variables

_TOKEN_RE = re.compile(r"\{\{[a-z][a-z0-9_]*(?::\.[0-9]+f)?\}\}")


def test_generate_variables_includes_structural_counts() -> None:
    root = Path(__file__).resolve().parents[1]
    vars_ = generate_variables(root, require_analysis_outputs=False)
    assert vars_["pipeline_track_count"] == 31
    assert vars_["sheaf_track_count"] == 34
    assert vars_["appendix_sheaf_track_count"] == 33
    assert vars_["imrad_manifest_rows"] == 17
    assert vars_["composed_section_count"] == 12
    assert vars_["imrad_group_count"] == 5
    assert vars_["coverage_bound"] >= vars_["coverage_present"]


def test_format_variables_adds_entropy_formatted() -> None:
    formatted = format_variables({"si_tmaze_mean_belief_entropy": 1.234567})
    assert formatted["si_tmaze_mean_belief_entropy_formatted"] == "1.2346"


def test_substitute_snake_case_tokens_supports_precision() -> None:
    text = "entropy {{si_tmaze_mean_belief_entropy:.4f}}"
    resolved, unresolved = substitute_snake_case_tokens(
        text,
        {"si_tmaze_mean_belief_entropy": "1.234567"},
    )
    assert unresolved == []
    assert resolved == "entropy 1.2346"


def test_validate_manuscript_tokens_flags_unknown() -> None:
    root = Path(__file__).resolve().parents[1]
    from manuscript.hydrate import validate_manuscript_tokens

    keys = set(generate_variables(root, require_analysis_outputs=False))
    unknown = validate_manuscript_tokens(root / "docs" / "manuscript", keys)
    assert unknown == []


def test_collect_malformed_token_names_flags_single_brace() -> None:
    from manuscript.hydrate import collect_malformed_token_names

    text = "Appendix binds {appendix_sheaf_track_count} but {{sheaf_track_count}} is fine."
    assert collect_malformed_token_names(text) == ["appendix_sheaf_track_count"]


def test_collect_malformed_token_names_ignores_latex_fenced_blocks() -> None:
    from manuscript.hydrate import collect_malformed_token_names

    text = "```{=latex}\n\\addcontentsline{toc}{section}{Introduction}\n```\nValid {{pipeline_track_count}}.\n"
    assert collect_malformed_token_names(text) == []


def test_write_resolved_manuscript_raises_on_single_brace_token(tmp_path: Path) -> None:
    manuscript = tmp_path / "docs" / "manuscript"
    manuscript.mkdir(parents=True)
    (manuscript / "00_abstract.md").write_text(
        "Bad {appendix_sheaf_track_count} token.\n",
        encoding="utf-8",
    )
    import pytest

    with pytest.raises(ValueError, match="malformed single-brace"):
        write_resolved_manuscript(tmp_path, {"pipeline_track_count": 16})


def test_write_resolved_manuscript_raises_on_unknown_token(tmp_path: Path) -> None:
    manuscript = tmp_path / "docs" / "manuscript"
    manuscript.mkdir(parents=True)
    (manuscript / "00_abstract.md").write_text("Value {{not_a_real_token}}.\n", encoding="utf-8")
    import pytest

    with pytest.raises(ValueError, match="not_a_real_token"):
        write_resolved_manuscript(tmp_path, {"pipeline_track_count": 16})


def test_write_resolved_manuscript_removes_tokens(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    manuscript = tmp_path / "docs" / "manuscript"
    manuscript.mkdir(parents=True)
    (manuscript / "00_abstract.md").write_text(
        "Tracks: {{pipeline_track_count}}; entropy {{si_tmaze_mean_belief_entropy_formatted}}.\n",
        encoding="utf-8",
    )
    variables = generate_variables(root, require_analysis_outputs=False)
    out_dir = write_resolved_manuscript(tmp_path, variables)
    resolved = (out_dir / "00_abstract.md").read_text(encoding="utf-8")
    assert _TOKEN_RE.search(resolved) is None
    assert "Tracks: 31" in resolved


def test_write_resolved_manuscript_retargets_output_links(tmp_path: Path) -> None:
    manuscript = tmp_path / "docs" / "manuscript"
    manuscript.mkdir(parents=True)
    (manuscript / "00_abstract.md").write_text(
        "![Figure](../../output/figures/example.png){width=90%}\n",
        encoding="utf-8",
    )

    out_dir = write_resolved_manuscript(tmp_path, {})
    resolved = (out_dir / "00_abstract.md").read_text(encoding="utf-8")

    assert "](../figures/example.png)" in resolved
    assert "../output/figures" not in resolved


def test_write_resolved_manuscript_preserves_status_navigation(tmp_path: Path) -> None:
    from gates.documentation_contract import check_markdown_links

    manuscript = tmp_path / "docs" / "manuscript"
    manuscript.mkdir(parents=True)
    status = manuscript / "MANUSCRIPT_STATUS.md"
    authored = (
        "# Manuscript status\n\n"
        "[Source](README.md)\n"
        "[IMRAD fragments](sections/imrad/README.md)\n"
        "[Sheaf bindings](sheaf/manifest.yaml)\n"
        "[Render commands](../quickstart.md#render-and-validate-with-the-pinned-template)\n"
    )
    status.write_text(authored, encoding="utf-8")
    for name, text in {
        "manuscript/README.md": "# Manuscript\n",
        "manuscript/sections/imrad/README.md": "# IMRAD fragments\n",
        "manuscript/sheaf/manifest.yaml": "version: 1\n",
        "quickstart.md": "## Render and validate with the pinned template\n",
    }.items():
        path = tmp_path / "docs" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    chapter = "[Status](MANUSCRIPT_STATUS.md)\n"
    (manuscript / "00_abstract.md").write_text(chapter, encoding="utf-8")
    out_dir = write_resolved_manuscript(tmp_path, {})
    generated = (out_dir / status.name).read_text(encoding="utf-8")

    assert re.findall(r"\]\(([^)]+)\)", generated) == [
        "../../docs/manuscript/README.md",
        "../../docs/manuscript/sections/imrad/README.md",
        "../../docs/manuscript/sheaf/manifest.yaml",
        "../../docs/quickstart.md#render-and-validate-with-the-pinned-template",
    ]
    assert check_markdown_links(tmp_path) == []
    assert status.read_bytes() == authored.encode("utf-8")
    assert (out_dir / "00_abstract.md").read_text(encoding="utf-8") == chapter
    assert not (out_dir / "README.md").exists()
