#!/bin/sh
# Builds the static site into dist/. NAME_MODE=stage (default) is the public build;
# NAME_MODE=real shows real model names and is for private builds only.
set -eu
. "$(dirname -- "$0")/env.sh"
MODE="${NAME_MODE:-stage}"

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
mkdir -p dist
blood build web --target wasm32-unknown-unknown --emit cdylib -o dist/nova.wasm
cp web/public/* art/fonts/BarlowSemiCondensed-* dist/
echo "Built dist/ with $MODE names ($(wc -c < dist/nova.wasm | tr -d ' ') bytes of wasm)"
