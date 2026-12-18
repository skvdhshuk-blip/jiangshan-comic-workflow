#!/bin/bash
# 连续吃队列：只要有新章节被 build_pages 构建出来就自动生图 / 叠字。
# 在 build/run/STOP 放一个文件即可停止。
cd "$(dirname "$0")"
RUN_DIR="${COMIC_RUN_DIR:-../build/run}"
mkdir -p "$RUN_DIR"
while true; do
  if [ -f "$RUN_DIR/STOP" ]; then
    echo "[$(date +%H:%M:%S)] STOP file found, exiting loop" >> "$RUN_DIR/queue.log"
    break
  fi
  python3 run_batch.py --all >> "$RUN_DIR/queue.log" 2>&1
  sleep 20
done
