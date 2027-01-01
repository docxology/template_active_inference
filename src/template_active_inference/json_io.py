"""Shared JSON artifact read/write helpers."""

from __future__ import annotations

import copy
import json
from functools import lru_cache
from pathlib import Path
from typing import Any


def json_payloads_equal(left: object, right: object) -> bool:
    """Return type-strict equality for two JSON-serializable values.

    Python structural equality treats ``True == 1`` and ``1 == 1.0`` as
    equal. Validation receipts compare the serialized JSON contract instead,
    so a saved boolean or number cannot be forged with a different JSON type
    while still matching its live builder.
    """
    try:
        left_json = json.dumps(
            left,
            allow_nan=False,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        )
        right_json = json.dumps(
            right,
            allow_nan=False,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        )
        return left_json == right_json
    except (TypeError, ValueError):
        return False


def _stat_signature(path: Path) -> tuple[int, int, int, int, int] | None:
    """Return native file identity used to invalidate the read cache safely.

    ``ctime_ns`` participates alongside ``mtime_ns`` so a same-size rewrite whose
    mtime is restored still misses the cache: metadata changes advance ctime and
    userspace cannot set it back.
    """
    try:
        info = path.stat()
    except OSError:
        return None
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


@lru_cache(maxsize=512)
def _parse_json_cached(
    path_str: str,
    signature: tuple[int, int, int, int, int],
    strict: bool,
) -> dict[str, Any]:
    """Parse one observed file state; the signature is part of the cache key."""
    del signature
    try:
        data = json.loads(Path(path_str).read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        if strict:
            raise ValueError(f"malformed JSON artifact: {path_str}") from exc
        return {}
    except OSError:
        return {}
    if not isinstance(data, dict):
        return {}
    return data


def _load_json(path: Path, *, strict: bool) -> dict[str, Any]:
    signature = _stat_signature(path)
    if signature is None:
        return {}
    try:
        loaded = _parse_json_cached(str(path.resolve()), signature, strict)
    except ValueError as exc:
        raise ValueError(f"malformed JSON artifact: {path}") from exc
    return copy.deepcopy(loaded)


def load_json(path: Path) -> dict[str, Any]:
    """Load a JSON object from ``path``; return ``{}`` when missing or invalid."""
    return _load_json(path, strict=False)


def load_json_strict(path: Path) -> dict[str, Any]:
    """Load a JSON object from ``path``, failing loudly on malformed content.

    Returns ``{}`` when the file is missing, mirroring :func:`load_json`, but a
    present-yet-unparseable artifact raises ``ValueError`` instead of being
    silently treated as empty. Gates that must fail closed on a corrupted or
    truncated artifact use this variant so a bad file cannot masquerade as an
    absent one.
    """
    return _load_json(path, strict=True)


def read_json(path: Path) -> dict[str, Any]:
    """Alias for :func:`load_json`."""
    return load_json(path)


def write_json(path: Path, payload: dict[str, Any]) -> Path:
    """Write ``payload`` as sorted JSON and return ``path``."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path
