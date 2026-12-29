#!/bin/sh
# Type check, lint and all tests, for the generator and for the game.
set -eu
. "$(dirname -- "$0")/env.sh"
(cd tools && blood check && blood test)
blood run tools/generate_data.blood -- stage
blood check
blood lint
blood test --release
