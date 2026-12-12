#!/usr/bin/env bash
# anim.sh — attach a CapCut intro/outro animation to a video/image segment.
#
# Usage: anim.sh <project> <segment-id> <slug> [<duration>]
#
#   <project>    CapCut project directory OR draft JSON file.
#   <segment-id> 6+ char prefix of the segment UUID.
#   <slug>       Animation slug from ../assets/animations.json
#                  intros: fade-in, flash-in, pulsing-zooms, scroll-up,
#                          stripe-merge, zoom-out
#                  outros: fade-out, blur-out, smoke
#   <duration>   Optional time string (0.5s, 500ms, 1:00). Defaults to the
#                slug's catalogue default (see animations.json).
#
# Writes a `material_animations` entry matching the shape CapCut writes
# natively (seen on knossos-recon segments), then appends its id to the
# segment's `extra_material_refs`. Creates a `.bak` before writing.
#
# For intros the animation is placed at `start: 0` (segment-relative).
# For outros the animation is placed at `start: target_duration - duration`
# so it finishes exactly at the segment cut (matches the Blur Out pattern
# on `b11d518e` at 0:09 in knossos-recon).

set -euo pipefail

if [[ $# -lt 3 || $# -gt 4 ]]; then
  echo "Usage: $0 <project> <segment-id> <slug> [<duration>]" >&2
  exit 2
fi

project="$1"
segment_id="$2"
slug="$3"
duration="${4:-}"

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
catalogue="$script_dir/../assets/animations.json"

if [[ ! -f "$catalogue" ]]; then
  echo "Animation catalogue not found at $catalogue" >&2
  exit 1
fi

exec node -e '
const fs = require("fs");
const path = require("path");
const crypto = require("crypto");

const [, projectArg, segPrefix, slug, durOverride, cataloguePath] = process.argv;

// The effect cache lives in a per-platform app data directory. Resolve it at
// runtime instead of hardcoding the macOS container path, which on Windows
// wrote a path the app cannot resolve into the animation material.
// CAPCUT_EFFECT_CACHE overrides both.
function defaultEffectCacheBase() {
  const override = process.env.CAPCUT_EFFECT_CACHE;
  if (override) return override;
  if (process.platform === "win32") {
    const local =
      process.env.LOCALAPPDATA || path.join(process.env.USERPROFILE || process.env.HOME || "", "AppData", "Local");
    for (const app of ["CapCut", "JianyingPro"]) {
      const candidate = path.join(local, app, "User Data", "Cache", "effect");
      if (fs.existsSync(candidate)) return candidate;
    }
    return path.join(local, "CapCut", "User Data", "Cache", "effect");
  }
  if (process.platform === "darwin") {
    return path.join(
      process.env.HOME,
      "Library/Containers/com.lemon.lvoverseas/Data/Movies/CapCut/User Data/Cache/effect"
    );
  }
  return path.join(process.env.HOME || "", ".local/share/CapCut/Cache/effect");
}
const EFFECT_CACHE_BASE = defaultEffectCacheBase();

function parseTime(input) {
  const scalar = /^\+?(\d+(?:\.\d*)?|\.\d+)(ms|s)?$/.exec(input);
  if (scalar) return Math.round(Number(scalar[1]) * (scalar[2] === "ms" ? 1000 : 1e6));
  if (!/^\+?(?:\d+:){1,2}\d+(?:\.\d*)?$/.test(input)) return NaN;
  const seconds = input.split(":").reduce((sum, part) => sum * 60 + Number(part), 0);
  return Math.round(seconds * 1e6);
}

function findDraft(p) {
  const stat = fs.statSync(p);
  if (stat.isFile()) return p;
  for (const name of ["draft_info.json", "draft_content.json"]) {
    const candidate = path.join(p, name);
    if (fs.existsSync(candidate)) return candidate;
  }
  throw new Error("no draft_info.json / draft_content.json under " + p);
}

function uuidUpper() {
  const b = crypto.randomBytes(16);
  b[6] = (b[6] & 0x0f) | 0x40;
  b[8] = (b[8] & 0x3f) | 0x80;
  const h = b.toString("hex").toUpperCase();
  return h.slice(0,8)+"-"+h.slice(8,12)+"-"+h.slice(12,16)+"-"+h.slice(16,20)+"-"+h.slice(20);
}

const catalogue = JSON.parse(fs.readFileSync(cataloguePath, "utf8"));
const spec = catalogue[slug];
if (!spec) {
  console.error("Unknown animation slug: " + slug);
  console.error("Available: " + Object.keys(catalogue).join(", "));
  process.exit(1);
}

const durUs = durOverride ? parseTime(durOverride) : spec.default_duration_us;
if (!Number.isSafeInteger(durUs) || durUs <= 0) {
  console.error("Expected a positive duration, e.g. 500ms, 0.5s or 0:00.5");
  process.exit(2);
}

const file = findDraft(projectArg);
const raw = fs.readFileSync(file, "utf8");
const d = JSON.parse(raw);

if (segPrefix.length < 6) {
  console.error("Use at least six characters of the segment ID");
  process.exit(2);
}
let targetSeg = null;
for (const t of d.tracks || []) for (const s of t.segments || []) {
  if (!s.id || !s.id.toLowerCase().startsWith(segPrefix.toLowerCase())) continue;
  if (targetSeg) { console.error("Ambiguous segment prefix: " + segPrefix); process.exit(1); }
  targetSeg = s;
}
if (!targetSeg) { console.error("segment not found: " + segPrefix); process.exit(1); }

// Refuse to overwrite an existing animation of the same type.
const animsById = Object.fromEntries((d.materials.material_animations || []).map(a => [a.id, a]));
for (const ref of targetSeg.extra_material_refs || []) {
  const existing = animsById[ref];
  if (!existing) continue;
  for (const a of existing.animations || []) {
    if (a.type === spec.type) {
      console.error("segment already has a " + spec.type + " animation (" + a.name + "). Remove it first.");
      process.exit(1);
    }
  }
}

const targetDur = targetSeg.target_timerange?.duration;
if (!Number.isSafeInteger(targetDur) || durUs > targetDur) {
  console.error("duration (" + durUs + "us) exceeds segment duration (" + targetDur + "us)");
  process.exit(1);
}

const start = spec.type === "out" ? (targetDur - durUs) : 0;
const cachePath = path.join(EFFECT_CACHE_BASE, spec.effect_id, spec.md5);
const newId = uuidUpper();

const animMat = {
  animations: [{
    anim_adjust_params: null,
    category_id: spec.category_id,
    category_name: spec.category_id,
    duration: durUs,
    id: spec.effect_id,
    material_type: spec.material_type,
    name: spec.name,
    panel: spec.material_type,
    path: cachePath,
    platform: "all",
    request_id: "",
    resource_id: spec.resource_id,
    source_platform: 1,
    start: start,
    third_resource_id: spec.third_resource_id,
    type: spec.type
  }],
  id: newId,
  multi_language_current: "none",
  type: "sticker_animation"
};

if (!Array.isArray(d.materials.material_animations)) d.materials.material_animations = [];
d.materials.material_animations.push(animMat);

targetSeg.extra_material_refs = targetSeg.extra_material_refs || [];
targetSeg.extra_material_refs.push(newId);

// Skill kit adaptation: rejected edits must leave the last good backup intact.
const staged = file + "." + newId + ".tmp";
fs.writeFileSync(staged, JSON.stringify(d), {flag:"wx", mode:fs.statSync(file).mode});
try {
  if (fs.readFileSync(file, "utf8") !== raw) throw Error("Draft changed during edit");
  fs.writeFileSync(file + ".bak", raw, "utf8");
  fs.renameSync(staged, file);
} finally {
  fs.rmSync(staged, {force:true});
}

console.log(JSON.stringify({
  ok: true,
  segment_id: targetSeg.id,
  slug: slug,
  name: spec.name,
  type: spec.type,
  material_id: newId,
  start_us: start,
  duration_us: durUs,
  cache_file_exists: fs.existsSync(cachePath)
}));
' -- "$project" "$segment_id" "$slug" "$duration" "$catalogue"
