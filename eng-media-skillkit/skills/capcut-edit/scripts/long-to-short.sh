#!/usr/bin/env bash
# long-to-short.sh — cut a range from a long-form project and stamp a title + CTA.
#
# Usage:
#   long-to-short.sh <project> <start> <end> <out-path> <title-text> <cta-text>
#
#   <project>    long-form CapCut project directory or draft JSON
#   <start>      start time (e.g. 2:30, 150s)
#   <end>        end time
#   <out-path>   output draft JSON path (new file; source is not modified)
#   <title-text> text stamped at the top for the first 3 seconds
#   <cta-text>   text stamped at the bottom for the last 3 seconds
#
# Pipeline:
#   1. capcut cut   — extract the range to <out-path>
#   2. capcut add-text — title, centred-upper, first 3s
#   3. capcut add-text — CTA, centred-lower, last 3s

set -euo pipefail

if [[ $# -ne 6 ]]; then
  echo "Usage: $0 <project> <start> <end> <out-path> <title-text> <cta-text>" >&2
  exit 2
fi

project="$1"
start="$2"
end="$3"
out="$4"
title="$5"
cta="$6"

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Resolve how to launch the CLI, so this script also works when the skill is
# used outside a capcut-cli checkout. A JavaScript entry runs under node; a
# launcher (an npm shim, a .cmd wrapper, a shell script) runs as it is, since
# node cannot execute it. Priority:
#   1. $CAPCUT_CLI                        (explicit override: a .js entry or a launcher)
#   2. <repo>/dist/index.js               (this checkout)
#   3. <dir>/node_modules/capcut-cli/dist/index.js, walking up from here
#   4. capcut-cli / capcut on PATH        (run as a launcher)
cli_cmd=()
resolve_cli() {
  local entry
  if [[ -n "${CAPCUT_CLI:-}" && -f "${CAPCUT_CLI}" ]]; then
    case "$CAPCUT_CLI" in
      *.js | *.mjs | *.cjs) cli_cmd=(node "$CAPCUT_CLI") ;;
      *) cli_cmd=("$CAPCUT_CLI") ;;
    esac
    return 0
  fi
  entry="$script_dir/../../../dist/index.js"
  if [[ -f "$entry" ]]; then
    cli_cmd=(node "$entry")
    return 0
  fi
  local dir="$script_dir" i
  for i in 1 2 3 4 5 6; do
    dir="$(dirname "$dir")"
    entry="$dir/node_modules/capcut-cli/dist/index.js"
    if [[ -f "$entry" ]]; then
      cli_cmd=(node "$entry")
      return 0
    fi
  done
  for entry in capcut-cli capcut; do
    if command -v "$entry" >/dev/null 2>&1; then
      cli_cmd=("$(command -v "$entry")")
      return 0
    fi
  done
  return 1
}

if ! resolve_cli; then
  echo "capcut CLI not found — set \$CAPCUT_CLI to its dist/index.js or a launcher, install it (npm install -g capcut-cli), or run \`npm run build\` in capcut-cli/" >&2
  exit 1
fi

# Skill kit adaptation: keep interrupted edits private and protect existing files.
if [[ -e "$out" || -L "$out" ]]; then
  echo "Choose a new output path: $out" >&2
  exit 1
fi
work=$(mktemp -d "${TMPDIR:-/tmp}/capcut-short.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
draft="$work/cut.json"
"${cli_cmd[@]}" cut "$project" "$start" "$end" --out "$draft" >/dev/null

# Keep the ends of both overlays inside the cut, including fractional milliseconds.
timing=$(node -e '
const fs = require("fs");
const { duration } = JSON.parse(fs.readFileSync(process.argv[1], "utf8"));
if (!Number.isSafeInteger(duration) || duration <= 0) throw Error("Invalid cut duration");
const overlay = Math.min(duration, 3000000);
console.log(duration, overlay / 1000 + "ms", (duration - overlay) / 1000 + "ms");
' -- "$draft")
read -r total_us overlay cta_start <<< "$timing"
"${cli_cmd[@]}" add-text "$draft" 0 "$overlay" "$title" --font-size 18 --y -0.6 >/dev/null
"${cli_cmd[@]}" add-text "$draft" "$cta_start" "$overlay" "$cta" --font-size 18 --y 0.6 >/dev/null

node -e '
const fs = require("fs");
const [, draft, out, duration, title, cta] = process.argv;
fs.copyFileSync(draft, out, fs.constants.COPYFILE_EXCL);
console.log(JSON.stringify({ok: true, out, duration_us: Number(duration), title, cta}));
' -- "$draft" "$out" "$total_us" "$title" "$cta"
