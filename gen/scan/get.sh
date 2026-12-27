#!/bin/bash
# zget.sh repo path...   check out only these paths from a public-domain mirror repo
cd "${SCAN_LIB:-$HOME/vice-scans}" && mkdir -p z && cd z; r=$1; shift; [ -d $r ] || git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/zuujis-cc0/$r; git -C $r checkout HEAD -- "$@" 2>&1 | tail -n 2; for p in "$@"; do du -sh $r/$p; done
