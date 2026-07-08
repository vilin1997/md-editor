#!/usr/bin/env bash
set -euo pipefail

export DISPLAY="${DISPLAY:-:99}"
SCREEN_SIZE="${SCREEN_SIZE:-1280x800x24}"

Xvfb "$DISPLAY" -screen 0 "$SCREEN_SIZE" &
XVFB_PID=$!

fluxbox >/tmp/fluxbox.log 2>&1 &
x11vnc -display "$DISPLAY" -forever -shared -nopw -rfbport 5900 >/tmp/x11vnc.log 2>&1 &
websockify --web=/usr/share/novnc/ 0.0.0.0:6080 localhost:5900 >/tmp/novnc.log 2>&1 &

echo "Markdown Folder Editor is running."
echo "Open http://localhost:6080/vnc.html in your browser."

python -m md_editor.app &
APP_PID=$!

trap 'kill "$APP_PID" "$XVFB_PID" 2>/dev/null || true' EXIT
wait "$APP_PID"
