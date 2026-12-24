"""Canonical manuscript source layout for the standalone checkout."""

from __future__ import annotations

from pathlib import Path

MANUSCRIPT_DIR_REL = Path("docs/manuscript")
SHEAF_DIR_REL = MANUSCRIPT_DIR_REL / "sheaf"
MANIFEST_REL = SHEAF_DIR_REL / "manifest.yaml"
REGISTRY_REL = SHEAF_DIR_REL / "tracks.yaml"
COVERAGE_CONFIG_REL = SHEAF_DIR_REL / "coverage.yaml"
CONFIG_REL = MANUSCRIPT_DIR_REL / "config.yaml"
SECTIONS_REL = MANUSCRIPT_DIR_REL / "sections"


def manuscript_root(project_root: Path) -> Path:
    """Return the canonical manuscript source directory for ``project_root``."""
    return project_root.resolve() / MANUSCRIPT_DIR_REL
