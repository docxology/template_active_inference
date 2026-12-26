# Changelog

All notable changes to `template_active_inference` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Security

- Pin `actions/checkout` and `astral-sh/setup-uv` to commit SHAs, pin the elan installer to leanprover/elan v4.5.0 with SHA-256 verification, assert `lean/lean-toolchain` matches the installed Lean toolchain, and add Dependabot for GitHub Actions.

## [0.4.0] - 2026-12-26

### Added

- Docxology public-repository standard surfaces: `docs/`, `docs/manuscript/`,
  `docs/api/`, `docs/guides/`, verification notes, citation metadata, tests/CI
  baseline, and version alignment.
