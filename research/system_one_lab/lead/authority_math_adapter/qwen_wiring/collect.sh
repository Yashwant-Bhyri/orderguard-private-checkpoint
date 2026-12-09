#!/bin/sh
# Require lab completion and pin remote bytes before copying or inspecting outputs.
set -eu
cd "$(dirname "$0")"
W=/data_ft_7/wilson/wan2.1_robotics_research/workspaces/claude_unrelated_test_20261119/orderguard_s1
R=$W/inputs/s1train/S1R2TYPED_20261209_01
remote="$(ssh -o BatchMode=yes wilson-gpu "set -eu; test -f '$R/queue/done/job.lane0.json'; test -z \"\$(find '$R/queue/running' '$R/queue/failed' -maxdepth 1 -name '*.json' -print -quit)\"; sha256sum '$R/records.jsonl'" | cut -d' ' -f1)"
test "${#remote}" -eq 64
grep -q '^job_exit_status=0' wrapper.log
test ! -e sealed
scp -q -o BatchMode=yes "wilson-gpu:$R/records.jsonl" records.jsonl
test "$(shasum -a 256 records.jsonl | cut -d' ' -f1)" = "$remote"
python3 -B seal_predictions.py --help | head -2
python3 -B seal_predictions.py --records records.jsonl --record-digest "$remote" --destination sealed
ssh -o BatchMode=yes wilson-gpu "grep -oE '\\{\"phase\":.*\\}' '$W/outputs/s1train/logs/lane0-S1R2TYPED_20261209_01_00.log'" > model_receipt.log
grep -E '^STARTED_WRAPPER|^selected_physical|^num_gpus|^queue runner|^job_exit_status' wrapper.log >> model_receipt.log
cat model_receipt.log
