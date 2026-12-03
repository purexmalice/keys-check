#!/bin/sh
# Rebuilds keys-check.zip. Top folder inside the zip: keys-check/ (SKILL.md, the human docs and anything the skill needs).
set -e
cd "$(dirname "$0")"
rm -rf dist && mkdir -p dist/stage
cp -R keys-check dist/stage/keys-check
cp README.md LICENSE HOW-TO-*.md dist/stage/keys-check/
cp api-key-lockdown.txt dist/stage/keys-check/
rm -f keys-check.zip
(cd dist/stage && zip -qrX ../../keys-check.zip keys-check -x '*.DS_Store' -x '*__pycache__*' -x '*.pyc')
rm -rf dist
unzip -l keys-check.zip | tail -1
