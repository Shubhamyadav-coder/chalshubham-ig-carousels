#!/usr/bin/env bash
# Bootstrap a brand-new client Instagram carousel automation repository from this engine.
# Usage:
#   bash playbook/starter_template/setup_client.sh \
#     --dir ../client-ig-carousels \
#     --handle "@clienthandle" \
#     --ig-user-id "17841400000000000" \
#     --gh-owner "YourGitHubOrg" \
#     --gh-repo "client-ig-carousels" \
#     --timezone "Asia/Kolkata"

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENGINE_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"

TARGET_DIR=""
HANDLE="@clienthandle"
IG_USER_ID="REPLACE_WITH_17_DIGIT_IG_USER_ID"
GH_OWNER="REPLACE_WITH_GITHUB_OWNER"
GH_REPO="REPLACE_WITH_PUBLIC_ASSET_REPO"
TIMEZONE="Asia/Kolkata"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dir) TARGET_DIR="$2"; shift 2 ;;
    --handle) HANDLE="$2"; shift 2 ;;
    --ig-user-id) IG_USER_ID="$2"; shift 2 ;;
    --gh-owner) GH_OWNER="$2"; shift 2 ;;
    --gh-repo) GH_REPO="$2"; shift 2 ;;
    --timezone) TIMEZONE="$2"; shift 2 ;;
    -h|--help)
      sed -n '2,10p' "$0"
      exit 0
      ;;
    *) echo "Unknown argument: $1" >&2; exit 1 ;;
  esac
done

if [[ -z "${TARGET_DIR}" ]]; then
  echo "Error: --dir is required (e.g. --dir ../acme-ig-carousels)" >&2
  exit 1
fi

mkdir -p "${TARGET_DIR}"/{scripts,tests,references,assets,.agents/rules,.github/workflows}

# Copy core engine scripts & tests (no client assets or secrets copied!)
cp "${ENGINE_ROOT}/scripts/renderer.py" "${TARGET_DIR}/scripts/renderer.py"
cp "${ENGINE_ROOT}/scripts/queue_manager.py" "${TARGET_DIR}/scripts/queue_manager.py"
cp "${ENGINE_ROOT}/scripts/publisher.py" "${TARGET_DIR}/scripts/publisher.py"
cp "${ENGINE_ROOT}/tests/test_pipeline.py" "${TARGET_DIR}/tests/test_pipeline.py"
cp "${ENGINE_ROOT}/.agents/rules/carousel-design.md" "${TARGET_DIR}/.agents/rules/carousel-design.md"
cp "${ENGINE_ROOT}/.gitignore" "${TARGET_DIR}/.gitignore"

# Copy clean starter state & GitHub Actions workflow
cp "${SCRIPT_DIR}/queue.template.json" "${TARGET_DIR}/queue.json"
cp "${SCRIPT_DIR}/published_log.template.json" "${TARGET_DIR}/published_log.json"
cp "${SCRIPT_DIR}/carousel_spec.template.json" "${TARGET_DIR}/carousel_spec.example.json"
cp "${SCRIPT_DIR}/github_actions_daily_publish.yml.template" "${TARGET_DIR}/.github/workflows/daily-publish.yml"

# Generate customized config.json safely via Python (no sed escaping bugs)
python3 - "${SCRIPT_DIR}/config.template.json" "${TARGET_DIR}/config.json" \
  "${HANDLE}" "${IG_USER_ID}" "${GH_OWNER}" "${GH_REPO}" "${TIMEZONE}" <<'PY'
import json
import sys
from pathlib import Path

src, dst, handle, ig_uid, owner, repo, tz = sys.argv[1:]
cfg = json.loads(Path(src).read_text(encoding="utf-8"))
cfg["handle"] = handle if handle.startswith("@") else f"@{handle}"
cfg["ig_user_id"] = ig_uid
cfg["timezone"] = tz
cfg["github"]["owner"] = owner
cfg["github"]["repo"] = repo
Path(dst).write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
PY

chmod +x "${TARGET_DIR}/scripts/"*.py

echo "Initialized client carousel repo at: ${TARGET_DIR}"
echo "Next steps:"
echo "  1. Customize brand tokens in ${TARGET_DIR}/scripts/renderer.py & .agents/rules/carousel-design.md"
echo "  2. Run: (cd ${TARGET_DIR} && python3 -m unittest discover -s tests -v)"
echo "  3. Push to public GitHub repo https://github.com/${GH_OWNER}/${GH_REPO}"
echo "  4. Add INSTAGRAM_ACCESS_TOKEN to GitHub Repo Secrets -> Actions"
