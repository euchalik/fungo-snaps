#!/bin/bash
D=$1; shift
(cd $D && python3 -m http.server 8798 >/dev/null 2>&1 & echo $! > /tmp/claude-0/srv.pid); sleep 1
"$@"; kill $(cat /tmp/claude-0/srv.pid) 2>/dev/null
