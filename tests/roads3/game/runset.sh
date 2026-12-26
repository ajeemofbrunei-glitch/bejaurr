#!/bin/bash
# usage: runset.sh <trips.json> <outdir> <site> [parts]
T=$1; O=$2; S=$3; N=${4:-3}; mkdir -p $O; rm -f $O/*; python3 - "$T" "$O" "$N" <<'P'
import json,sys
t=json.load(open(sys.argv[1]));n=int(sys.argv[3]);t.sort(key=lambda j:-j['secs'])
for i in range(n): json.dump(t[i::n],open(f'{sys.argv[2]}/in{i}.json','w'))
P
for i in $(seq 0 $((N-1))); do node /home/user/audit/scripts/drive3.mjs $S $O/in$i.json $O/out$i.json > $O/log$i.txt 2>&1 & done; wait; echo finished > $O/done
