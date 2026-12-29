# Sourced by the other scripts: puts the project's own Blood compiler on PATH.
ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
PATH="$ROOT/.toolchain/blood/bin:$PATH"
export PATH
cd "$ROOT"
if ! command -v blood >/dev/null 2>&1; then
  echo "Blood is not installed. Run scripts/setup.sh first." >&2
  exit 1
fi
# Git ignores this folder, so a fresh checkout does not have it.
mkdir -p engine/generated
