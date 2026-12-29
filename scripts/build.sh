#!/bin/sh
# Builds the static site. NAME_MODE=stage (default) is the public build in dist/, which is committed,
# because Cloudflare puts it online as it is. NAME_MODE=real shows real model names and is for private
# builds only, so it goes to dist-real/, which git ignores.
set -eu
. "$(dirname -- "$0")/env.sh"
MODE="${NAME_MODE:-stage}"
case "$MODE" in
  stage) SITE=dist ;;
  real) SITE=dist-real ;;
  *) echo "NAME_MODE must be stage or real." >&2; exit 1 ;;
esac

# Blood needs LLVM's WebAssembly linker. A Rust toolchain ships one too.
if [ -z "${BLOOD_WASM_LD:-}" ]; then
  BLOOD_WASM_LD=$(command -v wasm-ld || true)
  if [ -z "$BLOOD_WASM_LD" ] && command -v rustc >/dev/null 2>&1; then
    BLOOD_WASM_LD=$(find "$(rustc --print sysroot)/lib/rustlib" -path '*gcc-ld/wasm-ld' | head -n 1)
  fi
fi
if [ ! -x "$BLOOD_WASM_LD" ]; then
  echo "No wasm-ld found. Install one with: brew install lld" >&2
  exit 1
fi
export BLOOD_WASM_LD

blood run tools/generate_data.blood -- "$MODE"
mkdir -p "$SITE"
blood build web --target wasm32-unknown-unknown --emit cdylib -o "$SITE/nova.wasm"
cp web/public/* art/fonts/BarlowSemiCondensed-* "$SITE/"
echo "Built $SITE/ with $MODE names ($(wc -c < "$SITE/nova.wasm" | tr -d ' ') bytes of wasm)"
