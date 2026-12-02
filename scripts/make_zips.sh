#!/bin/sh
# Rebuild dist/*.zip (one zip per skill) from skills/
cd "$(dirname "$0")/../skills" || exit 1
mkdir -p ../dist && rm -f ../dist/*.zip
for d in */; do d=${d%/}; zip -qr "../dist/$d.zip" "$d"; done
ls ../dist
