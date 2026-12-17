#!/bin/zsh
cd "${0:h}"
if curl -fsS http://127.0.0.1:18438/notes >/dev/null 2>&1; then
open http://127.0.0.1:18438
else
SHOW=1 /usr/bin/python3 server.py
fi
