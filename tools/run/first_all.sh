#!/bin/bash
# first_all.sh [gen|build]...: both discs, one after the other, in one place of the queue; stops at the first step that fails. Default: gen build.
set -e; cd "$(dirname "$0")/../.."
for s in ${@:-gen build}; do for d in 1 2; do case $s in
  gen) DISC=$d tools/run/generate.sh ;; build) DISC=$d tools/run/build.sh ;;
  *) echo "unknown step $s" >&2; exit 2 ;; esac; done; done
