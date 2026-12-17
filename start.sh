#!/usr/bin/env bash
# ==============================================================================
# ⚡ FinPulse - Unified Single Activation Script
# Activates .venv and launches the environment + services in one step
#
# Usage:
#   ./start.sh              # Activate & run BOTH Backend API + Dashboard (Default)
#   ./start.sh --dashboard  # Activate & run DASHBOARD only
#   ./start.sh --api        # Activate & run API only
#   ./start.sh --test       # Activate & run full test suite
#   ./start.sh --smoke      # Activate & run smoke tests
# ==============================================================================

set -e

# Resolve root directory of FinPulse
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Check and activate virtual environment
if [ -f "$SCRIPT_DIR/.venv/bin/activate" ]; then
    # shellcheck disable=SC1091
    source "$SCRIPT_DIR/.venv/bin/activate"
else
    echo "❌ Error: Virtual environment (.venv) not found in $SCRIPT_DIR"
    echo "💡 Create it with: python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Set PYTHONPATH to project root and macOS OpenMP / offline cache flags
export PYTHONPATH="$SCRIPT_DIR:${PYTHONPATH:-}"
export KMP_DUPLICATE_LIB_OK="TRUE"
export OMP_NUM_THREADS="1"
export HF_HUB_OFFLINE="${HF_HUB_OFFLINE:-1}"
export TRANSFORMERS_OFFLINE="${TRANSFORMERS_OFFLINE:-1}"

# Execute unified launcher with all arguments
exec python "$SCRIPT_DIR/run.py" "$@"
