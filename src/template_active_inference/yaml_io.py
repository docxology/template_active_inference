"""Shared YAML artifact read helpers with signature-keyed memoization."""

from __future__ import annotations

import copy
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from template_active_inference.json_io import _stat_signature


@lru_cache(maxsize=512)
def _parse_yaml_cached(
    path_str: str,
    signature: tuple[int, int, int, int, int],
) -> dict[str, Any]:
    """Parse one observed file state; signature participation invalidates on rewrite.

    ``ctime_ns`` also changes when metadata is touched, so a same-size edit whose
    mtime is restored still misses this cache instead of returning stale values.
    """
    del signature
    try:
        data = yaml.safe_load(Path(path_str).read_text(encoding="utf-8")) or {}
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return {}
    if not isinstance(data, dict):
        return {}
    return dict(data)


def load_yaml(path: Path) -> dict[str, Any]:
    """Load a YAML mapping from ``path``; return ``{}`` when missing or invalid."""
    signature = _stat_signature(path)
    if signature is None:
        return {}
    loaded = copy.deepcopy(_parse_yaml_cached(str(path.resolve()), signature))
    return dict(loaded) if isinstance(loaded, dict) else {}


def read_yaml(path: Path) -> dict[str, Any]:
    """Alias for :func:`load_yaml`."""
    return load_yaml(path)


__all__ = ["load_yaml", "read_yaml"]
