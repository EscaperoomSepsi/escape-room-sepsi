#!/bin/sh
# Costruisce tutto: controllo della traduzione, versione inglese, app autonoma in "sito/".
set -e
cd "$(dirname "$0")"
[ -d tools/node_modules ] || (cd tools && npm install)
node tools/ext.js
python3 tools/check_en.py
node tools/build_en.js
python3 tools/build_app.py
