# Rendering and Reproducibility Contract

This exemplar has one rendering paradigm: authored fragments and configuration
produce deterministic data, figures, composed Markdown, hydrated Markdown, PDF,
web, and copied root outputs. Do not hand-edit generated artifacts to make a
claim pass; regenerate the producer that owns the artifact.

## Authored surfaces

- `docs/manuscript/sections/imrad/**` contains editable section fragments.
- `docs/manuscript/sheaf/tracks.yaml` declares fragment types, renderers, and order.
- `docs/manuscript/sheaf/manifest.yaml` binds fragments to IMRAD rows.
- `tracks.yaml` declares pipeline tracks, gates, and extension artifacts.
- `figures.yaml` is the source of truth for figure ids, captions, alt text,
  widths, and section bindings.
- `docs/manuscript/refs/labels.yaml` is intentionally absent; it was a stale second
  figure registry. Figure labels are declared only by `figures.yaml` and
  materialized in `output/figures/figure_registry.json`.
- `pymdp.yaml`, `domain_profile.yaml`, and `data/claim_ledger.yaml` define
  deterministic runtime, domain, and claim-evidence contracts.

## Generated artifacts

- `output/data/*.json` and `output/reports/*.json` are produced by project
  scripts and validation-spine modules.
- `output/data/artifact_contract_index.json` is the canonical cross-artifact
  contract index. It binds generated artifacts to producers, configured scripts,
  pipeline/sheaf lanes, manuscript consumers, claim predicates, validators,
  negative controls, freshness fields, and copied-root parity.
- `docs/manuscript/0*.md`, except hand-authored front/back matter, are composed from
  sheaf fragments by `scripts/compose_manuscript.py`.
- `output/manuscript/*.md` is hydrated from composed manuscript sections plus
  `output/data/manuscript_variables.json`.
- Registered image bytes under `output/figures/` come from
  `scripts/generate_figures.py`; animation bytes come from
  `scripts/render_animation.py`. The exception is
  `output/figures/figure_registry.json`, whose sole final producer is the
  hydration boundary in `scripts/z_generate_manuscript_variables.py`.
- `output/pdf/*` and `output/web/*` are render outputs, not sources of truth.
- Root-level `output/templates/template_active_inference/**` is copied from the
  project-local `output/**` by the root pipeline.

## Single hydration boundary

The single hydration boundary is `scripts/z_generate_manuscript_variables.py`.
Composition may emit `{{token}}` placeholders, but only hydration substitutes
them. Unknown placeholders and single-brace token typos fail closed. Volatile
counts, run facts, semantic restrictions, and figure captions must enter through
`output/data/manuscript_variables.json`, never hard-coded prose. After the
staleness pass rewrites that canonical variables snapshot, hydration reloads it
and atomically writes the fully resolved figure alt/caption registry. Figure
generation never persists a competing raw-token registry.

## Producer order

The source digest covers `pyproject.toml` in full, including project URLs,
and the project tests. Even metadata-only edits can invalidate
`output/data/artifact_provenance.json`. Finish the source changes before
regenerating the tracked outputs. Run the following producers in order from
the prepared project root.

```bash
uv run python scripts/compose_manuscript.py
uv run python scripts/run_analytical_sweep.py
uv run python scripts/simulate_si_tmaze.py
uv run python scripts/simulate_si_graph_world.py
uv run python scripts/compute_statistics.py
uv run python scripts/generate_figures.py
uv run python scripts/render_animation.py
uv run python scripts/generate_validation_spine.py
uv run python scripts/generate_toy_sweep_tracks.py
uv run python scripts/generate_formal_interop_tracks.py
uv run python scripts/generate_integration_audit.py
uv run python scripts/generate_sheaf_tracks.py
uv run python scripts/z_generate_manuscript_variables.py
uv run python scripts/generate_method_inventory.py
```

`generate_sheaf_tracks.py` is the canonical consolidation pass. It rewrites the
semantic certificate, dependency graph, provenance, replay, counterexample,
evidence-field, release-bundle, theorem-traceability, gate-index, diffoscope,
proof-extraction, state-space, causal-ablation, license, release-note,
proof-dependency, transition-table, ablation-sensitivity, release-attestation,
artifact-contract, track-improvement, blocked-scope, section-status, render-log,
and visualization quality artifacts.

Use `uv run python scripts/run_full_verification.py --profile release` for
the release pass, including the repeated figure, composition and hydration
steps that settle the final inputs before and after coverage.

Check the refreshed tree with `uv run python scripts/validate_outputs.py`
before running the coverage gate. Include the producer changes and their
regenerated evidence together. Editing digest fields or rebuilding only a
disposable pytest copy cannot refresh the tracked evidence.

## Native manuscript verification

For `P4-AI-MANUSCRIPT-1`, use the canonical Template repository root with
the exact candidate under `projects/templates/template_active_inference/`.
Prepare the declared scientific dependencies, Lean, Pandoc, pandoc-crossref
and XeLaTeX before running the native stages.

```bash
uv run --no-sync --offline python scripts/pipeline/stage_02_analysis.py --project templates/template_active_inference
uv run --no-sync --offline python scripts/pipeline/stage_03_render.py --project templates/template_active_inference
uv run --no-sync --offline python scripts/pipeline/stage_04_validate.py --project templates/template_active_inference
```

After validation, run `.venv/bin/python -m pytest -q tests/gates/native_manuscript.py`
from the project root using the prepared project environment. This explicit
post-render suite checks the delivered PDF and HTML against the artifact
manifest, text extraction, numbered source and hydrated sections, registered
images and full-size links, captions, accessible descriptions and citation
groups. It includes missing-format, incorrect-image, stale-value and swapped
citation controls. Run it separately because the normal test suite precedes
native rendering.

Inspect every enabled format in `docs/manuscript/config.yaml` (PDF and HTML).
Compare rendered equations, citations and bibliography entries to the source,
and check every simulation and track figure, caption and accessible description
against the registry. Compare injected statistics to the same run's variable
snapshot and source data. Record the input revision, tool versions, output
hashes, validation reports and page or section locations for these checks.

In separate disposable copies confirm that stale variables, unresolved tokens,
missing figures or formats, wrong citations and visuals from a different
source each fail inspection. Keep the backlog row open until it links to
current evidence for both the positive checks and these controls.

### Dated acceptance evidence (2027-01-01)

The row's positive and negative checks are recorded in
[`manuscript-acceptance-evidence.json`](manuscript-acceptance-evidence.json).
That receipt binds the base project revision, parent Template revisions, native
tool versions, stage exit codes, PDF/HTML hashes, validation and
rendered-provenance receipts, page/section locations, figure and citation
inventories, injected-statistics checks, the six-check post-render suite, and
the seven disposable-copy negative controls (stale variables, unresolved
content, missing format, missing figure, wrong-source visual, stale caption
statistic, and wrong citation target). All checks passed on the recorded
revision; every negative control failed closed with its expected diagnostic.

## Figure rendering contract

Every figure id must exist in `figures.yaml`, have a generator in
`src/visualizations/figures.py`, write through `figure_io.save_figure_png`, and
appear in `output/figures/figure_registry.json`. Figure captions and alt text may
use hydration tokens, but figure numbering belongs to pandoc-crossref. Reused
figures must use unlabeled references rather than duplicate labels.
The appendix theorem-traceability graph, causal-ablation heatmap, and
artifact-contract map are generated from JSON rows and validated by the same
figure registry contract as the main figures.
`output/reports/visualization_quality_audit.json` joins registry metadata,
figure-source mappings, figure hashes, image dimensions, color mode, and
alt/caption lengths into one fail-closed report. It also recomputes the
typography-token contract from `figures.yaml`, rejects raw numeric font-size
literals in the figure source modules, and inventories visual files that are
intentionally outside the numbered registry. Auxiliary outputs such as the
deterministic GIF must be classified and nonblank; unknown visual files fail the
audit instead of silently sharing the output directory. Auxiliary rows retain
`size_bytes` for diagnostics, but freshness compares the decoded
`content_sha256`, dimensions, mode, nonblank status, classification, and producer
instead of the compression-dependent byte length. The two transmission images
are attributed to their actual `infrastructure.publishing` generators. Thus an
identical PNG re-encoded by another Pillow/zlib build passes, while changed
pixels, missing or blank files, altered metadata, and unclassified files fail.
The report marks figures
backed by generated statistical data or report artifacts and fails when those
bridge sources are missing. `output/data/statistical_visualization_bridge.json`
expands those marked rows into a sheaf/scholarship crosswalk with manuscript
sections, registered tracks, statistical source links, and the manuscript
sections that actually reference each statistically backed figure. Each
referenced section is resolved back through `docs/manuscript/sheaf/manifest.yaml`,
and validation requires the section to carry a `visualization` track binding.

### What "reproducible" means for a figure

Figure reproducibility is defined on **rendered content, not on file bytes**, and
the two are not the same thing. PNG bytes depend on the zlib build that
compressed them; Pillow ships a platform-specific wheel bundling its own zlib, so
the identical figure encodes differently on macOS and Linux. Measured
2026-07-27 against the preceding commit: 22 of 25 figures differed in bytes and
**0 differed in pixels**.

Every image artifact therefore carries two digests, and they answer different
questions:

| Field | Covers | Who checks it |
| --- | --- | --- |
| `sha256` | the exact deposited bytes | anyone, with `sha256sum`, without running this code |
| `content_sha256` | decoded pixels of every frame, canvas size, and all textual metadata chunks | the diffoscope and figure-hash gates in this repo |

`content_sha256` is what `output/reports/artifact_diffoscope.json` compares for
image rows — each row names its own `compared_field`, so the choice is auditable
per artifact rather than implied. Data artifacts (JSON, CSV) are deterministic
text and are still compared on `sha256`.

The content digest is deliberately insensitive in exactly one respect:
re-compressing an identical picture does not change it. It remains sensitive to
a changed pixel, a resized canvas, and an injected metadata chunk — see
`tests/test_image_content_hash.py`, which pins each of those directions.

Two limits worth stating plainly. Font rasterization can differ across operating
systems, and a genuine pixel difference from that would fail the gate rather than
be absorbed by it — the intended behaviour, but it means this reduces
environment sensitivity rather than eliminating it. And because
`content_sha256` is computed by this repository's own code, it is not
independently verifiable the way a raw `sha256` is; that is precisely why the
byte digest is still recorded alongside it.

## Sheaf reproducibility

The sheaf claim is finite and falsifiable:

- registry tracks must be known and typed by renderer;
- manifest bindings must resolve to existing fragments or generated renderers;
- coverage must have zero gray cells on a clean tree;
- semantic gluing must record shared symbols, claim evidence, artifact
  producers, consumers, validation gates, and manuscript variables;
- every promoted artifact must have a producer, a bound manuscript track, a
  typed claim, a validation restriction, and a negative-control test.
- the artifact-contract index must rederive row completeness and copied-output
  parity from rows, not aggregate booleans alone.

## Root output parity

Project-local outputs are authoritative during generation. After a root pipeline
run, verify copied root output parity as well:

```bash
# From the template repository root
./run.sh --project templates/template_active_inference --pipeline --mode core
uv run python projects/templates/template_active_inference/scripts/validate_outputs.py
```

The semantic and release-bundle reports allow render-deferred PDF/web rows before
copy, but final acceptance must inspect both `output/**` inside the project and
`../../output/templates/template_active_inference/**` from the repository root.
