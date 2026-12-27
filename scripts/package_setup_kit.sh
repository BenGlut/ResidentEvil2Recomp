#!/usr/bin/env bash
# Self-compile kit (setup host, no game code) for Resident Evil 2 Recompiled.
# The zip holds the runtime setup host, the framework sources/emitters and
# OpenBIOS; the player's first start generates the game C from their own disc
# and builds it locally. Nothing disc-derived is packaged.
#
# When there is an aot/overlays.json (addresses and hashes only), the kit ships it: the code
# overlays it lists are then compiled ahead of time on the player's machine with the rest.
#
# Usage (repo root, fresh clone with submodules, no generated/):
#   scripts/package_setup_kit.sh [linux-x64|windows-x64|macos-arm64]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "${ROOT}"
ARTIFACT="${1:-linux-x64}"
# Two programs in one kit, one per disc (CMakeLists.txt). The framework's packager takes one; the second is added to its zip below.
EXE=Resident_Evil_2_Leon
EXE2=Resident_Evil_2_Claire
if [[ -d generated || -d generated-disc2 ]]; then
  echo "error: generated/ or generated-disc2/ exists; package the kit from a clean checkout" >&2
  exit 1
fi
host_cmake_args=()
if [[ "$(uname -s)" == Darwin ]]; then
  # The kit must start on a Mac without Homebrew: link SDL3 in from the
  # pinned source, and leave out the optional Homebrew OpenSSL (a portable
  # SHA-256 is used instead) and FreeType/HarfBuzz (colour emoji only).
  export MACOSX_DEPLOYMENT_TARGET="${MACOSX_DEPLOYMENT_TARGET:-13.0}"
  host_cmake_args+=(
    -DCMAKE_OSX_DEPLOYMENT_TARGET="${MACOSX_DEPLOYMENT_TARGET}"
    -DCMAKE_DISABLE_FIND_PACKAGE_SDL3=ON
    -DCMAKE_DISABLE_FIND_PACKAGE_OpenSSL=ON
    -DCMAKE_DISABLE_FIND_PACKAGE_Freetype=ON
  )
fi
# SKIP_BUILD=1: package an existing build-recompiler/ + build-ci/ (CI builds
# them in its own steps, e.g. llvm-mingw emitters on Windows).
if [[ "${SKIP_BUILD:-0}" != 1 ]]; then
  psxrecomp/tools/ci/build_emitters.sh --build-dir build-recompiler
  cmake -S . -B build-ci -G Ninja -DCMAKE_BUILD_TYPE=Release \
    -DPSX_SETUP_WIZARD=ON -DPSXRECOMP_FORCE_SETUP_HOST=ON -DPSX_SDL_BACKEND=SDL3 \
    ${host_cmake_args[@]+"${host_cmake_args[@]}"}
  cmake --build build-ci
fi
if [[ "$(uname -s)" == Darwin ]]; then
  # Refuse a kit that would only start where Homebrew libraries are installed.
  if otool -L "build-ci/${EXE}" "build-ci/${EXE2}" build-recompiler/psxrecomp-game \
       build-recompiler/psxrecomp-bios 2>/dev/null | grep -E '/opt/homebrew/|/usr/local/'; then
    echo "error: the kit links Homebrew libraries (listed above)" >&2
    exit 1
  fi
fi
args=()
for f in CMakeLists.txt game.toml "${EXE2}.game.toml" game_options.toml VERSION codegen_setup.c codegen_setup_claire.c \
         codegen_setup.h psx_symbols.h symbols.toml catalog_identity.json \
         disc_probe.json README.md LICENSE .recomp.json assets/psxrecomp.ico \
         assets/psxrecomp.png; do
  args+=(--project-file "$f")
done
args+=(--project-dir seeds)
for d in aot tools/assets; do if [[ -d "$d" ]]; then args+=(--project-dir "$d"); fi; done
RE2_RELEASE_VERSION="$(cat VERSION)" psxrecomp/tools/package_setup_host.sh \
  --build-dir build-ci --artifact "${ARTIFACT}" \
  --zip-prefix ResidentEvil2Recomp --exe-name "${EXE}" \
  --display-name "Resident Evil 2 Recompiled" \
  --recompiler-build build-recompiler --version-env RE2_RELEASE_VERSION \
  --exclude-dev-mods \
  --disc-hint "your legally owned Resident Evil 2 discs, SLES-00973 and SLES-10973, each a CUE with its 2 BIN files" \
  "${args[@]}"
# The framework base tracks a stale staged overlay toolchain under
# psxrecomp/overlay_toolchain/, with an MSYS2-built psxrecomp-game.exe and
# psxrecomp-bios.exe whose libstdc++/libgcc DLLs are not shipped. Nothing in
# the kit uses them: rebuild stages the overlay toolchain beside the product
# from psxrecomp/recompiler/build. Drop them from every kit.
ZIP="dist/ResidentEvil2Recomp-$(cat VERSION)-${ARTIFACT}.zip"
SECOND="build-ci/${EXE2}"; [[ -f "${SECOND}.exe" ]] && SECOND="${SECOND}.exe"
zip -q -j "${ZIP}" "${SECOND}"
STRAY=(psxrecomp/overlay_toolchain/psxrecomp-game.exe psxrecomp/overlay_toolchain/psxrecomp-bios.exe)
present=()
for f in "${STRAY[@]}"; do
  if unzip -Z1 "${ZIP}" "${f}" >/dev/null 2>&1; then present+=("${f}"); fi
done
if (( ${#present[@]} )); then
  zip -q -d "${ZIP}" "${present[@]}"
  echo "removed from the kit: ${present[*]}"
fi

# Resident Evil 2 has no HD pack yet (its rooms are pictures copied to the screen, which a texture pack cannot replace), so the launcher does
# not show the framework's "HD Texture Packs" switch. The package stays in the kit, its feature hidden: removing it left the plugin the program
# registers without a manifest, which fails the framework's mod audit. Both copies change, the staged one and the source the player's own
# rebuild stages again. Same way as the Myst project.
ZIP_ABS="$(pwd)/${ZIP}"
HD_DIR="$(mktemp -d)"
for f in mods/bundled/psx.enhancement.hd-textures/1.0.0/manifest.toml \
         psxrecomp/mods/builtin/packages/psx.enhancement.hd-textures/1.0.0/manifest.toml; do
  mkdir -p "${HD_DIR}/$(dirname "$f")"
  unzip -p "${ZIP}" "$f" | awk '{ print } /^default_enabled = false\r?$/ { print "hidden = true" }' > "${HD_DIR}/$f"
  [[ "$(grep -c '^hidden = true' "${HD_DIR}/$f")" == 1 ]] || { echo "could not hide the HD switch in $f" >&2; exit 1; }
  (cd "${HD_DIR}" && zip -q "${ZIP_ABS}" "$f")
done
rm -rf "${HD_DIR}"
