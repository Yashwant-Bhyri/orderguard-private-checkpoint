#!/bin/sh
# One admitted foreground job; deploy only the selected zero-weight scripts. Execute from its folder.
set -eu
NAME=${1:?unique job name}; case "$NAME" in S1ISOCUDA[A-Z0-9_]*) ;; *) exit 2;; esac
W=/data_ft_7/wilson/wan2.1_robotics_research/workspaces/claude_unrelated_test_20261119/orderguard_s1
R=$W/inputs/s1train/$NAME
test -f controller.py && test -f inside.py
printf '{"cmds":[["{PY_TRAIN}","{T}/%s/controller.py"]],"name":"%s"}\n' "$NAME" "$NAME" > job.json
shasum -a 256 controller.py inside.py job.json > upload.sha256
ssh -o BatchMode=yes wilson-gpu "set -eu; umask 077; test ! -e '$R'; test ! -e '$W/STOP'; test ! -e '$W/inputs/s1train/queue/STOP'; test -z \"\$(find '$W/inputs/s1train/queue/pending' '$W/inputs/s1train/queue/running' -maxdepth 1 -name '*.json' -print -quit)\"; mkdir '$R'; mkdir -p '$R/queue/pending'"
scp -q -o BatchMode=yes controller.py inside.py job.json upload.sha256 "wilson-gpu:$R/"
ssh -o BatchMode=yes wilson-gpu "set -eu; cd '$R'; sha256sum -c upload.sha256; cp job.json queue/pending/job.json; echo WRAPPER_FOREGROUND_PID=\$\$; exec env ORDERGUARD_NUM_GPUS=1 ORDERGUARD_MIN_FREE_GIB=47 ORDERGUARD_MAX_MEAN_UTIL=0 ORDERGUARD_TIMEOUT_SECONDS=180 '$W/run_job.sh' inputs/s1train/job.py --queue '$R/queue' --idle-min 0" > wrapper.log
ssh -o BatchMode=yes wilson-gpu "set -eu; test -f '$R/queue/done/job.lane0.json' || test -f '$R/queue/failed/job.lane0.json'; find '$R/queue' -name '*.lane0.json' -printf '%P\n'; tail -n 1 '$W/outputs/s1train/logs/lane0-${NAME}_00.log'" > receipt.txt
cat receipt.txt
