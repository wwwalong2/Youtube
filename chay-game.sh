#!/bin/sh
# Dùng cho macOS và Linux:  sh chay-game.sh
cd "$(dirname "$0")" || exit 1
command -v node >/dev/null || { echo "Máy chưa có Node.js. Tải bản LTS tại https://nodejs.org rồi chạy lại."; exit 1; }
[ -d node_modules/ws ] || npm install --omit=dev --no-fund --no-audit || exit 1
(sleep 2; command -v open >/dev/null && open http://localhost:3000 || xdg-open http://localhost:3000 2>/dev/null) &
exec node server/server.js
