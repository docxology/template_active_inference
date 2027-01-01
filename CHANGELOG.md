# Changelog

All notable changes to `template_active_inference` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- Omit the previous release date from the citation for the unreleased version.
- Check every stored source binding and reject metadata-only drift. Add a
  post-render suite for PDF and HTML, including captions and citation groups.
- Memoize project JSON/YAML reads by native file signature so the canonical
  analysis stage stays within the parent read-custody metadata ceiling without
  stale-value regressions (`tests/test_support_primitives_direct.py` covers
  same-size restored-mtime rewrites and mutable-result isolation).
- Declare the theorem/remark/example and listings LaTeX preamble dependencies
  in the project preamble and bring `docs/manuscript/config.yaml.example` back
  into top-level and publication-key parity with `config.yaml`.
- Close `P4-AI-MANUSCRIPT-1` with native PDF/HTML render evidence, validation
  and rendered-provenance receipts, the six-check post-render suite, and seven
  disposable-copy negative controls recorded in
  `docs/reference/manuscript-acceptance-evidence.json`.

### Security

- Pin `actions/checkout` and `astral-sh/setup-uv` to commit SHAs, pin the elan installer to leanprover/elan v4.5.0 with SHA-256 verification, assert `lean/lean-toolchain` matches the installed Lean toolchain, and add Dependabot for GitHub Actions.

## [0.4.0] - 2026-12-26

### Added

- Docxology public-repository standard surfaces: `docs/`, `docs/manuscript/`,
  `docs/api/`, `docs/guides/`, verification notes, citation metadata, tests/CI
  baseline, and version alignment.
