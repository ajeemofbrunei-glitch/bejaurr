#!/usr/bin/env bash
# Engine loop (CC0, OpenGameArt) and a check of which Brunei radio streams a web page may play.
set -u
mkdir -p assets/sound assets/radio
curl -sfL -A "bejaurr-build/1.0" -o assets/sound/engine.wav "https://opengameart.org/sites/default/files/loop_0.wav" || echo "engine download failed"
O="https://ajeemofbrunei-glitch.github.io"
{
  echo "Checked $(date -u +%FT%TZ) from a GitHub runner"
  for u in "https://d2kziuzkf9oizb.cloudfront.net/rd001/playlist.m3u8?id=6" "https://d2kziuzkf9oizb.cloudfront.net/rd005/playlist.m3u8?id=4" "https://play.thestreamtech.com:7038/"; do
    echo "== $u"
    curl -s -m 20 -o /tmp/body -D - -H "Origin: $O" -r 0-2000 "$u" | grep -i -E "^HTTP|access-control|content-type" || echo "no answer"
    head -c 400 /tmp/body | tr -cd '[:print:]\n' | head -12; echo
  done
} > assets/radio/check.txt 2>&1
cat assets/radio/check.txt
