#!/usr/bin/env bash
# GH-1736 smoke: 30 consecutive runs of each changed suite under 3 CPU hogs.
cd "$1" || exit 1
out="$2"; : > "$out"
hogs=(); for i in 1 2 3; do ( while :; do :; done ) & hogs+=($!); done
trap 'kill "${hogs[@]}" 2>/dev/null' EXIT
for s in jog-queue gh57-releases-fuzz; do
  p=0; f=0
  for i in $(seq 1 30); do
    if env -u CLAUDE_AUTH_MODE -u LANE_MAX_ATTEMPTS -u ANTHROPIC_API_KEY bash "test/$s.sh" > "$out.$s.$i" 2>&1; then p=$((p+1)); rm -f "$out.$s.$i"; else f=$((f+1)); fi
  done
  printf '%s under 3 CPU hogs: %s/30 pass, %s fail\n' "$s" "$p" "$f" >> "$out"
done
grep -l 'Broken pipe' "$out".* 2>/dev/null >> "$out" || echo 'Broken pipe in any failing run log: none' >> "$out"
