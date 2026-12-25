#!/usr/bin/env bash
# Usage: uv run bash scripts/run_ai_direct_fast.sh
#
# Fast local development loop for template_active_inference.
# Runs only the test_*_direct.py family — these never trigger
# the expensive gate-artifact prewarm (the full research pipeline).
# Covers all promoted artifact builders, helpers, and edge cases.
# The full suite is for CI/release.
#
# Typical wall time: several minutes (direct tests, isolated tree copies).
# Full suite: longer (includes gate prewarm pipeline).

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_ROOT"

UV="uv"
PYTEST_AI="tests"

echo "=== template_active_inference: fast direct-only run ==="
echo "Gate prewarm: NOT triggered (test_*_direct.py override)"
echo ""

"$UV" run pytest "$PYTEST_AI" \
  --override-ini="python_files=test_*_direct.py" \
  --timeout=300 \
  -q \
  -x \
  2>&1 | tail -15

echo ""
echo "=== DONE ==="
echo "Full suite:"
echo "  uv run pytest $PYTEST_AI/ --timeout=600 -m 'not slow and not long_running'"
