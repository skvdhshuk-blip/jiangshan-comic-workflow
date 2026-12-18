#!/bin/bash
# 循环扫描 story/ch*.json：校验通过且未构建（或已更新）的章自动执行 build_pages.py。
# 在 build/run/STOP 放一个文件即可停止。
cd "$(dirname "$0")"
RUN_DIR="${COMIC_RUN_DIR:-../build/run}"
mkdir -p "$RUN_DIR"
while true; do
  if [ -f "$RUN_DIR/STOP" ]; then
    echo "[$(date +%H:%M:%S)] auto_build STOP" >> "$RUN_DIR/auto_build.log"
    break
  fi
  python3 auto_build.py
  sleep 12
done
