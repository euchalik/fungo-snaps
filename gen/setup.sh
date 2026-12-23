#!/bin/bash
# Builds the shooting copy of the game at /home/claude/shootbuild (run once per fresh session).
set -e
[ -f /home/claude/shootbuild/fungo_zb.gz.wasm ] && { echo "build ready"; exit 0; }
P=/home/claude/fungo-snaps/pipeline/poses
[ -d /home/claude/euchalik/super-fungo/.git ] || GIT_LFS_SKIP_SMUDGE=1 git clone -q --depth 1 https://github.com/euchalik/super-fungo /home/claude/euchalik/super-fungo
mkdir -p /home/claude/shootbuild /tmp/claude-0 /home/claude/shots/gen
cd /home/claude/euchalik/super-fungo && git archive HEAD | tar -x -C /home/claude/shootbuild
cd /home/claude/shootbuild
cp $P/index_with_zfPose_hook.html index.html
cp $P/fungo_zb_selfie.json fungo_zb.json
gzip -9 -n -c fungo_zb.json > fungo_zb.gz.wasm
echo "build ready"
