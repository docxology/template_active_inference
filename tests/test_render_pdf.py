"""Behavioral controls for the standalone renderer's preamble parsing.

Full Pandoc/XeLaTeX rendering remains a separate native acceptance requirement.
"""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
# Add project src to path so manuscript.render_helpers resolves stand-alone.
if str(PROJECT_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT / "src"))

from manuscript.render_helpers import extract_preamble  # noqa: E402


def test_extract_preamble_reads_fenced_latex(tmp_path: Path) -> None:
    f = tmp_path / "preamble.md"
    f.write_text(
        "intro\n```latex\n  \\changefontsize[11pt]{9pt}  \n```\n"
        "prose stays out\n```python\nraise RuntimeError('not LaTeX')\n```\n"
        "```latex\n\\setlength{\\parindent}{0pt}\n```\n",
        encoding="utf-8",
    )
    assert extract_preamble(f) == "\\changefontsize[11pt]{9pt}\n\\setlength{\\parindent}{0pt}"


def test_extract_preamble_missing_returns_empty(tmp_path: Path) -> None:
    assert extract_preamble(tmp_path / "nope.md") == ""


def test_standalone_render_wires_preview_wrapping(tmp_path: Path, monkeypatch) -> None:
    import importlib.util
    import subprocess

    import manuscript.hydrate as hydrate
    import manuscript.sheaf as sheaf
    import manuscript.variables as variables

    spec = importlib.util.spec_from_file_location("standalone_render_pdf", PROJECT_ROOT / "scripts" / "render_pdf.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    manuscript_dir = tmp_path / "docs" / "manuscript"
    manuscript_dir.mkdir(parents=True)
    (manuscript_dir / "config.yaml").write_text("paper:\n  title: Demo\nmetadata:\n  geometry: margin=0.5in\n")
    (manuscript_dir / "preamble.md").write_text("```latex\n\\usepackage{fontsize}\n```\n")
    (manuscript_dir / "references.bib").write_text("")
    resolved_dir = tmp_path / "output" / "manuscript"
    resolved_dir.mkdir(parents=True)
    (resolved_dir / "01_demo.md").write_text("# Demo\n")
    pdf_dir = tmp_path / "output" / "pdf"

    monkeypatch.setattr(module, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(sheaf, "compose_all_sections", lambda *args, **kwargs: None)
    monkeypatch.setattr(variables, "generate_variables", lambda *args, **kwargs: {})
    monkeypatch.setattr(hydrate, "write_resolved_manuscript", lambda *args, **kwargs: resolved_dir)
    monkeypatch.setattr(module.shutil, "which", lambda name: f"/usr/bin/{name}")
    captured: dict[str, list[str]] = {}

    def fake_run(command, cwd=None):
        captured["command"] = list(command)
        pdf_dir.mkdir(parents=True, exist_ok=True)
        (pdf_dir / "template_active_inference_standalone.pdf").write_bytes(b"%PDF-1.4\n")
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(module.subprocess, "run", fake_run)

    assert module.main() == 0

    command = captured["command"]
    assert "--lua-filter" in command
    assert str(PROJECT_ROOT / "src" / "manuscript" / "standalone_pdf.lua") in command
    preamble = (pdf_dir / "_standalone_preamble.tex").read_text(encoding="utf-8")
    assert "seqsplit" in preamble
    assert "StandaloneInlineCode" in preamble
