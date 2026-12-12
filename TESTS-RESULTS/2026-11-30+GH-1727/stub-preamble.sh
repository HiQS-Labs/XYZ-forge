# shellcheck shell=bash disable=SC2154,SC2034,SC2317
# GH-1727 manual-check evidence (NOT a registered test; AGENTS.md GH-831).
# Inserted verbatim by build-overlay.py into the stub `gh` of a COPY of test/gh280-jog-marathon-adapter.sh.
# Modes come from "${GH_STUB_LOG}.mode"; with no mode file the stub behaves exactly as before.
_m="$(cat "${GH_STUB_LOG}.mode" 2>/dev/null || true)"
if [ -n "$_m" ]; then
  _rl() { echo "gh: API rate limit exceeded for user ID 1. (HTTP 403)" >&2; exit 1; }
  _lbl="$(cat "${GH_STUB_LOG}.labels" 2>/dev/null || echo '[]')"
  _api=0; [ "${1:-}" = api ] && _api=1
  _gql=0; [ "${1:-}" = issue ] && [ "${2:-}" = view ] && _gql=1
  _n=901; case "$*" in *issues/42*|*"view 42 "*) _n=42;; esac
  _H=https://github.com/example/example
  _rest() {  # <state> <body-json> <labels-json> <html_url> [<extra-json-members>]
    printf '{"state":"%s","body":%s,"labels":%s,"html_url":"%s","url":"https://api.github.com/repos/example/example/issues/%s"%s}\n' "$1" "$2" "$3" "$4" "$_n" "${5:-}"
  }
  if [ "$_api" = 1 ] && [ "${2:-}" = rate_limit ]; then
    echo '{"resources":{"core":{"remaining":0,"reset":1796000000},"graphql":{"remaining":0,"reset":1796003600}}}'; exit 0
  fi
  if [ "$_api" = 1 ] || [ "$_gql" = 1 ]; then
    case "$_m" in
      rl_all) _rl ;;
      net_all) echo "dial tcp: lookup api.github.com: no such host" >&2; exit 1 ;;
      auth_all) echo "gh: HTTP 401: Bad credentials" >&2; exit 1 ;;
      other_all) echo "gh: Something went wrong" >&2; exit 1 ;;
      rest_malformed_gql_rl) if [ "$_api" = 1 ]; then echo '{"state":"open"}'; exit 0; fi; _rl ;;
      rest_rl_gql_auth) if [ "$_api" = 1 ]; then _rl; fi; echo "gh: HTTP 401: Bad credentials" >&2; exit 1 ;;
      rest_rl_gql_other) if [ "$_api" = 1 ]; then _rl; fi; echo "gh: Something went wrong" >&2; exit 1 ;;
      rest_rl_gql_ok) if [ "$_api" = 1 ]; then _rl; fi ;;       # GraphQL falls through to the canned answer
      body_null) if [ "$_api" = 1 ]; then _rest open null "$_lbl" "$_H/issues/901"; exit 0; fi ;;
      body_absent) if [ "$_api" = 1 ]; then echo '{"state":"open","labels":[],"html_url":"'"$_H"'/issues/901"}'; exit 0; fi ;;
      held_label) if [ "$_api" = 1 ]; then _rest open '"x"' '[{"name":"status:held"}]' "$_H/issues/901"; exit 0; fi ;;
      dep_*)
        if [ "$_n" = 901 ]; then
          if [ "$_api" = 1 ]; then _rest open '"Notes after #42"' "$_lbl" "$_H/issues/901"; exit 0; fi
          printf '{"state":"OPEN","url":"%s/issues/901","body":"Notes after #42","labels":%s}\n' "$_H" "$_lbl"; exit 0
        fi
        case "$_m" in
          dep_rl) _rl ;;
          dep_done) if [ "$_api" = 1 ]; then _rest closed '"d"' '[]' "$_H/issues/42"; exit 0; fi; _rl ;;
          dep_pr_closed) if [ "$_api" = 1 ]; then _rest closed '"d"' '[]' "$_H/pull/42" ',"pull_request":{"merged_at":null}'; exit 0; fi; _rl ;;
          dep_pr_closed_issuesrepo) if [ "$_api" = 1 ]; then _rest closed '"d"' '[]' "https://github.com/example/issues/pull/42" ',"pull_request":{"merged_at":null}'; exit 0; fi; _rl ;;
          dep_pr_badmerge) if [ "$_api" = 1 ]; then _rest closed '"d"' '[]' "$_H/pull/42" ',"pull_request":{"merged_at":true}'; exit 0; fi; _rl ;;
          dep_pr_badmerge_str) if [ "$_api" = 1 ]; then _rest closed '"d"' '[]' "$_H/pull/42" ',"pull_request":{"merged_at":"not-a-timestamp"}'; exit 0; fi; _rl ;;
          dep_pr_baddate) if [ "$_api" = 1 ]; then _rest closed '"d"' '[]' "$_H/pull/42" ',"pull_request":{"merged_at":"2026-11-30"}'; exit 0; fi; _rl ;;
          dep_pr_badnotz) if [ "$_api" = 1 ]; then _rest closed '"d"' '[]' "$_H/pull/42" ',"pull_request":{"merged_at":"2026-11-30T00:00:00"}'; exit 0; fi; _rl ;;
          dep_pr_badcal) if [ "$_api" = 1 ]; then _rest closed '"d"' '[]' "$_H/pull/42" ',"pull_request":{"merged_at":"2026-02-30T00:00:00Z"}'; exit 0; fi; _rl ;;
          dep_pr_badhour) if [ "$_api" = 1 ]; then _rest closed '"d"' '[]' "$_H/pull/42" ',"pull_request":{"merged_at":"2026-11-30T25:00:00Z"}'; exit 0; fi; _rl ;;
          dep_pr_merged) if [ "$_api" = 1 ]; then _rest closed '"d"' '[]' "$_H/pull/42" ',"pull_request":{"merged_at":"2026-11-30T00:00:00Z"}'; exit 0; fi; _rl ;;
        esac ;;
    esac
  fi
fi
