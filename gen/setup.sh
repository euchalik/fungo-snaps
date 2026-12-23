#!/bin/bash
# Builds the shooting copy of the game at $WORK/shootbuild (run once per fresh machine).
# WORK defaults to /home/claude. SUPER_FUNGO_TOKEN (optional) lets it clone a private super-fungo.
set -e
WORK=${WORK:-/home/claude}
B=$WORK/shootbuild
[ -f $B/fungo_zb.gz.wasm ] && { echo "build ready"; exit 0; }
G=$(cd "$(dirname "$0")" && pwd); P=$G/../pipeline/poses
SRC=$WORK/super-fungo
URL=https://github.com/euchalik/super-fungo
[ -n "$SUPER_FUNGO_TOKEN" ] && URL=https://x-access-token:$SUPER_FUNGO_TOKEN@github.com/euchalik/super-fungo
[ -d $SRC/.git ] || [ -d /home/claude/euchalik/super-fungo/.git ] && [ ! -d $SRC/.git ] && SRC=/home/claude/euchalik/super-fungo
[ -d $SRC/.git ] || GIT_LFS_SKIP_SMUDGE=1 git clone -q --depth 1 "$URL" $SRC
mkdir -p $B $WORK/shots/gen
(cd $SRC && git archive HEAD | tar -x -C $B)
cd $B
cp $P/index_with_zfPose_hook.html index.html
python3 - <<'EOF'
s=open('index.html').read()
old="camera.updateProjectionMatrix(); } }\n    camera.updateMatrixWorld();"
assert s.count(old)==1, "camera hook spot moved"
open('index.html','w').write(s.replace(old, old+" window.__cam=camera;"))
EOF
cp $P/fungo_zb_selfie.json fungo_zb.json
gzip -9 -n -c fungo_zb.json > fungo_zb.gz.wasm
echo "build ready"
