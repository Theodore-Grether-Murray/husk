#!/usr/bin/env bash
# Fail if a built app still carries BrowserOS identity, names or endpoints.
#
# usage: check_branding.sh <App.app> [expected_bundle_id] [expected_name]
#   defaults: com.huskbrowser.dev.Husk  "Husk Dev"   (debug build)
#   release:  check_branding.sh Husk.app com.huskbrowser.Husk Husk
#
# Prints every offending hit as "<path inside app>: <text>" and exits 1 on any;
# exits 0 when clean. Lines matching a regex in allowlist.txt are ignored.
# Limitation: resources.pak stores most WebUI files compressed, so text there is
# only caught at runtime (Plan 1, Task 7 manual checks).
set -euo pipefail

app="${1:?usage: check_branding.sh <App.app> [bundle_id] [name]}"
want_id="${2:-com.huskbrowser.dev.Husk}"
want_name="${3:-Husk Dev}"
here="$(cd "$(dirname "$0")" && pwd)"
allow="$here/allowlist.txt"
[ -d "$app/Contents" ] || { echo "not an app bundle: $app" >&2; exit 2; }

hits="$(mktemp)"; trap 'rm -f "$hits"' EXIT
add() { printf '%s: %s\n' "$1" "$2" >>"$hits"; }

# 1. Identity in Info.plist.
plist="$app/Contents/Info.plist"
got_id="$(plutil -extract CFBundleIdentifier raw "$plist")"
got_name="$(plutil -extract CFBundleName raw "$plist")"
[ "$got_id" = "$want_id" ] || add "Info.plist" "CFBundleIdentifier=$got_id (want $want_id)"
[ "$got_name" = "$want_name" ] || add "Info.plist" "CFBundleName=$got_name (want $want_name)"

# Endpoints and the neo codename, anywhere (binaries, paks, plists, json, js).
endpoint_re='browseros\.com|browseros-ai|browserclaw'
# User-visible product names, only where users read text.
name_re='BrowserOS'

scan() { # scan <file> <regex> <label>
  local rel="${1#"$app"/}"
  LC_ALL=C strings -a -n 6 "$1" 2>/dev/null | grep -E -i -o ".{0,40}($2).{0,40}" | sort -u |
    while IFS= read -r m; do add "$rel" "$m"; done || true
}

while IFS= read -r -d '' f; do
  case "$f" in
    *.png|*.icns|*.car|*.tiff|*.ttf|*.woff2|*.bdic) continue ;;
  esac
  scan "$f" "$endpoint_re"
  case "$f" in
    *.lproj/*|*locale.pak|*Info.plist|*.strings|*manifest.json) scan "$f" "$name_re" ;;
  esac
done < <(find "$app/Contents" -type f -print0)

# Bundled extensions: look inside the CRX zips too.
while IFS= read -r -d '' crx; do
  rel="${crx#"$app"/}"
  unzip -p "$crx" 2>/dev/null | LC_ALL=C strings -a -n 6 |
    grep -E -i -o ".{0,40}($endpoint_re|$name_re).{0,40}" | sort -u |
    while IFS= read -r m; do add "$rel" "$m"; done || true
done < <(find "$app/Contents" -name '*.crx' -print0)

# Drop allowlisted lines (allowlist: one ERE per line, '#' comments).
patterns="$(grep -v -E '^\s*(#|$)' "$allow" | sed 's/[[:space:]]*#.*$//' || true)"
if [ -n "$patterns" ]; then
  out="$(grep -v -E -f <(printf '%s\n' "$patterns") "$hits" | sort -u || true)"
else
  out="$(sort -u "$hits")"
fi

if [ -n "$out" ]; then
  printf '%s\n' "$out"
  echo "check_branding: $(printf '%s\n' "$out" | wc -l | tr -d ' ') hit(s)" >&2
  exit 1
fi
echo "check_branding: clean ($got_name, $got_id)"
