#!/usr/bin/env bash
# GH-1736 mechanism witness: old vs new has() under set -uo pipefail on a large multi-line payload.
set -uo pipefail
old() { printf '%s' "$1" | grep -Fq -- "$2"; }
new() { grep -Fq -- "$2" <<<"$1"; }
payload="$(printf '"gh_number": 101\n'; for i in $(seq 1 20000); do printf '{"row": %d, "pad": "xxxxxxxxxx"}\n' "$i"; done)"
printf 'payload_bytes=%s\n' "${#payload}"
of=0; nf=0; N=${N:-200}
for i in $(seq 1 "$N"); do
  old "$payload" '"gh_number": 101' 2>>"${ERR:-/dev/null}" || of=$((of+1))
  new "$payload" '"gh_number": 101' || nf=$((nf+1))
done
printf 'old_fail=%s/%s new_fail=%s/%s\n' "$of" "$N" "$nf" "$N"
new "$payload" 'absent-needle' && echo 'new_negative=WRONG' || echo 'new_negative=ok (absent needle not matched)'
