#!/bin/bash
# kit_build.sh <new folder>: a macOS kit of this project's last commit, with the same steps as .github/workflows/setup-kit.yml, from a clean
# clone made in <new folder> (submodules at their pins, taken from this checkout: nothing is downloaded but SDL3, or nothing at all with
# SDL3_SRC=<its source tree>). Same way as the Gran Turismo 2 project's. Heavy: tools/heavy_lock.sh re2-kit tools/run/kit_build.sh work/kit
set -eo pipefail
cd "$(dirname "$0")/../.."; W="$PWD"; K="$1"; [ -n "$K" ] || { sed -n 2,4p "$0"; exit 2; }; [ -e "$K" ] && { echo "$K exists"; exit 1; }
source tools/run/env.sh
tree() { # <repository> <new folder>: its HEAD, then each of its submodules that is checked out
  git clone -q --no-hardlinks "$1" "$2"; git -C "$2" checkout -q --detach "$(git -C "$1" rev-parse HEAD)"
  local p; git -C "$1" submodule status | while read -r _ p _; do
    [ -e "$1/$p/.git" ] || continue
    [ "$(git -C "$1" rev-parse "HEAD:$p")" = "$(git -C "$1/$p" rev-parse HEAD)" ] || { echo "$p is not at its pin"; exit 1; }
    rmdir "$2/$p" 2>/dev/null || true; tree "$1/$p" "$2/$p"; done
}
mkdir -p "$(dirname "$K")"; tree "$W" "$K"; cd "$K"; export MACOSX_DEPLOYMENT_TARGET=13.0
if [ -n "$SDL3_SRC" ]; then mkdir -p .cache; cp -R "$SDL3_SRC" .cache/sdl3-src; else bash psxrecomp/tools/ci/prefetch_sdl3.sh --out-dir .cache/sdl3-src; fi
bash psxrecomp/tools/ci/build_emitters.sh --build-dir build-recompiler
cmake -S . -B build-ci -G Ninja -DCMAKE_BUILD_TYPE=Release -DPSX_SETUP_WIZARD=ON -DPSXRECOMP_FORCE_SETUP_HOST=ON -DPSX_SDL_BACKEND=SDL3 \
  -DCMAKE_OSX_DEPLOYMENT_TARGET=13.0 -DCMAKE_DISABLE_FIND_PACKAGE_SDL3=ON -DCMAKE_DISABLE_FIND_PACKAGE_OpenSSL=ON -DCMAKE_DISABLE_FIND_PACKAGE_Freetype=ON \
  -DFETCHCONTENT_SOURCE_DIR_SDL3="$PWD/.cache/sdl3-src" 2>&1 | tee build-ci-configure.log | tail -5
grep -q "setup host (no game C" build-ci-configure.log
cmake --build build-ci | tail -3
SKIP_BUILD=1 bash scripts/package_setup_kit.sh macos-arm64; ls -la dist/*.zip; echo "KIT done"
