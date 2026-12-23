#!/bin/bash
D=$1; shift
(cd $D && exec python3 -m http.server 8798 >/dev/null 2>&1) & SRV=$!; sleep 1
"$@"; kill $SRV 2>/dev/null
