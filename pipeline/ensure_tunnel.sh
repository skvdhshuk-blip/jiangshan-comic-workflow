#!/bin/bash
# 确保「本机 127.0.0.1:${LOCAL_PORT} -> 生图主机 127.0.0.1:${REMOTE_PORT}」的 SSH 本地端口转发在线。
#
# 生图服务不在本机时使用；需要先按自己的环境设置以下变量：
#   STRATA_SSH_HOST   必填，ssh 主机（域名或 IP）
#   STRATA_SSH_USER   可选，默认当前用户名
#   STRATA_SSH_PORT   可选，默认 22
#   STRATA_SSH_KEY    可选，默认 ~/.ssh/id_ed25519
#   STRATA_LOCAL_PORT 可选，默认 18080
#   STRATA_REMOTE_PORT 可选，默认 8080（远端 Strata 服务端口）
# 示例：
#   STRATA_SSH_USER=me STRATA_SSH_HOST=gpu.example.com STRATA_SSH_PORT=2222 bash pipeline/ensure_tunnel.sh
#
# 也可以完全不用这个脚本：把 ~/.config/strata-image.json 的 base_url 指向任意可达的
# Strata 兼容服务地址即可（例如 http://127.0.0.1:18080）。
set -u

LOCAL_PORT="${STRATA_LOCAL_PORT:-18080}"
REMOTE_PORT="${STRATA_REMOTE_PORT:-8080}"
: "${STRATA_SSH_HOST:?请设置 STRATA_SSH_HOST（生图主机地址）}"
SSH_USER="${STRATA_SSH_USER:-$(whoami)}"
SSH_PORT="${STRATA_SSH_PORT:-22}"
SSH_KEY="${STRATA_SSH_KEY:-$HOME/.ssh/id_ed25519}"

PIDFILE="/tmp/strata_img_tunnel_${LOCAL_PORT}.pid"
LOGFILE="/tmp/strata_img_tunnel_${LOCAL_PORT}.log"
LOOP="/tmp/strata_img_tunnel_loop_${LOCAL_PORT}.sh"

if lsof -nP -iTCP:"$LOCAL_PORT" -sTCP:LISTEN >/dev/null 2>&1; then
  echo "tunnel already up (127.0.0.1:${LOCAL_PORT})"
  exit 0
fi

cat > "$LOOP" <<EOS
#!/bin/bash
while true; do
  ssh -i "$SSH_KEY" -o IdentitiesOnly=yes -o BatchMode=yes -o ConnectTimeout=10 \\
      -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -o ServerAliveCountMax=3 \\
      -N -L 127.0.0.1:${LOCAL_PORT}:127.0.0.1:${REMOTE_PORT} -p ${SSH_PORT} ${SSH_USER}@${STRATA_SSH_HOST}
  sleep 3
done
EOS
chmod +x "$LOOP"
nohup /bin/bash "$LOOP" >> "$LOGFILE" 2>&1 &
echo $! > "$PIDFILE"
for _ in $(seq 1 20); do
  if lsof -nP -iTCP:"$LOCAL_PORT" -sTCP:LISTEN >/dev/null 2>&1; then
    echo "tunnel started (127.0.0.1:${LOCAL_PORT} -> remote ${REMOTE_PORT})"
    exit 0
  fi
  sleep 0.5
done
echo "tunnel failed to start; see $LOGFILE" >&2
exit 1
