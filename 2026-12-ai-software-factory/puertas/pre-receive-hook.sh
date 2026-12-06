#!/usr/bin/env bash
set -euo pipefail

AUDIT_LOG="${FACTORY_AUDIT_LOG:-}"
ZERO_SHA="0000000000000000000000000000000000000000"

log_event() {
  if [ -n "$AUDIT_LOG" ]; then
    printf '%s\n' "$1" >> "$AUDIT_LOG"
  fi
}

while read -r oldrev newrev refname; do
  if [ "$refname" = "refs/heads/main" ]; then
    log_event "BLOCKED_MAIN_PUSH|$refname|$oldrev|$newrev"
    echo "remote: error: GH013: Repository rule violations found for refs/heads/main." >&2
    echo "remote: - Push directo a main bloqueado por el Ruleset de la factoría." >&2
    exit 1
  fi

  if [ "$newrev" = "$ZERO_SHA" ]; then
    continue
  fi

  if [ "$oldrev" = "$ZERO_SHA" ]; then
    if git rev-parse --verify refs/heads/main >/dev/null 2>&1; then
      RANGE="refs/heads/main..$newrev"
    else
      RANGE="$newrev"
    fi
  else
    RANGE="$oldrev..$newrev"
  fi

  WORKFLOW_TOUCHED="$(git diff --name-only "$RANGE" -- '.github/workflows/' || true)"
  if [ -z "$WORKFLOW_TOUCHED" ] && [ "$oldrev" = "$ZERO_SHA" ]; then
    WORKFLOW_TOUCHED="$(git log --name-only --pretty=format: "$RANGE" -- '.github/workflows/' | sed '/^$/d' || true)"
  fi

  if [ -n "$WORKFLOW_TOUCHED" ]; then
    FIRST_FILE="$(printf '%s\n' "$WORKFLOW_TOUCHED" | head -n 1)"
    log_event "BLOCKED_WORKFLOW_EDIT|$refname|$FIRST_FILE"
    echo "remote: refusing to allow a GitHub App to create or update workflow '$FIRST_FILE' without 'workflows' permission" >&2
    exit 1
  fi

  log_event "ALLOWED_PUSH|$refname|$oldrev|$newrev"
done

exit 0
