#!/bin/sh
# Start the study hubs on this computer (if they aren't running yet) and open the front page, or the page given as $1.
# Used by the "Study Hubs" shortcut on macOS and Linux. Log: ~/.cache/study-hubs/server.log
HERE=$(cd "$(dirname "$0")" && pwd)
PORT=8640
URL="http://localhost:$PORT/$1"
LOG="$HOME/.cache/study-hubs"; PIDF="$LOG/server.pid"; mkdir -p "$LOG"
PATH="$PATH:/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin"; export PATH

up() { curl -s -m 5 "http://localhost:$PORT/local.json" 2>/dev/null | grep -q '"grader"'; }

# Restart our own server when its code, or a hub's, is newer than the running copy.
if [ -f "$PIDF" ]; then
  PID=$(cat "$PIDF")
  if [ -n "$(find "$HERE/server.py" "$HERE"/../../*-study-hub/exams/server.py -newer "$PIDF" 2>/dev/null)" ] && ps -p "$PID" -o command= 2>/dev/null | grep -q "local/server.py"; then
    kill "$PID" 2>/dev/null
    i=0; while [ $i -lt 20 ] && kill -0 "$PID" 2>/dev/null; do sleep 0.2; i=$((i + 1)); done
  fi
fi

if ! up; then
  nohup python3 "$HERE/server.py" --port "$PORT" >> "$LOG/server.log" 2>&1 &
  echo $! > "$PIDF"
  i=0; while [ $i -lt 40 ] && ! up; do sleep 0.2; i=$((i + 1)); done
fi

[ -n "$STUDY_HUBS_NO_OPEN" ] && exit 0
if [ "$(uname)" = Darwin ]; then open "$URL"; else xdg-open "$URL" >/dev/null 2>&1 & fi
