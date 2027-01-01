#!/bin/bash
# 231 motion files (6 MB) of a real arm that pushes a T-shaped block (Dobot CR3A Push-T, Apache-2.0, no account needed), always the same version. No films and nothing about the people who made them.
set -e; cd "${DOBOT:?set DOBOT to an empty folder outside git}"
for i in $(seq -f %03g 0 230); do [ -s "d$i.parquet" ] || curl -sfL --retry 6 --retry-delay 20 -o "d$i.parquet" "https://huggingface.co/datasets/movensys/dobot_cr3a_pushT_task/resolve/bd06ff288b3a66a0cfeac96e144c2c637bdbbbfb/data/chunk-000/file-$i.parquet"; done
