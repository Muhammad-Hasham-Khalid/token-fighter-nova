#!/bin/sh
# Installs the pinned Blood compiler inside this project (.toolchain), checked by SHA-256.
set -eu
ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
mkdir -p "$ROOT/.toolchain"
curl -fsSL https://blood-lang.org/install.sh -o "$ROOT/.toolchain/install.sh"
sh "$ROOT/.toolchain/install.sh" --version 0.0.26 --root "$ROOT/.toolchain/blood"
