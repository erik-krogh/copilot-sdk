#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ -z "${COPILOT_CLI_PATH:-}" ]]; then
  echo "COPILOT_CLI_PATH must be set to the Copilot CLI entry point to test." >&2
  exit 1
fi

export COPILOT_MODEL="${COPILOT_MODEL:-capi-dev-gpt-5.2}"

DOTNET_CMD="${DOTNET_CMD:-}"

if [[ -z "${DOTNET_CMD}" && -x "${HOME}/.local/dotnet-10/dotnet" ]]; then
  export DOTNET_ROOT="${DOTNET_ROOT:-${HOME}/.local/dotnet-10}"
  export PATH="${DOTNET_ROOT}:${PATH}"
  DOTNET_CMD="${DOTNET_ROOT}/dotnet"
fi

if [[ -z "${DOTNET_CMD}" && -x "${DOTNET_ROOT:-}/dotnet" ]]; then
  DOTNET_CMD="${DOTNET_ROOT}/dotnet"
fi

if [[ -z "${DOTNET_CMD}" ]]; then
  DOTNET_CMD="$(command -v dotnet || true)"
fi

failures=0

run_example() {
  local name="$1"
  shift

  echo
  echo "===== ${name} ====="

  local output
  if output="$("$@" 2>&1)"; then
    printf '%s\n' "${output}"
    echo "===== ${name}: OK ====="
  else
    printf '%s\n' "${output}"
    echo "===== ${name}: FAILED =====" >&2
    failures=$((failures + 1))
  fi
}

run_example "Node.js" bash -c "cd '${ROOT_DIR}/nodejs' && npm run build >/dev/null && node tmp/native-web-search-e2e.mjs"
run_example "Python" bash -c "cd '${ROOT_DIR}/python' && uv run python tmp/native_web_search_e2e.py"
run_example "Go" bash -c "cd '${ROOT_DIR}/go' && go run ./tmp/native-web-search-e2e"
run_example "C#" bash -c "cd '${ROOT_DIR}/dotnet' && '${DOTNET_CMD}' run --project tmp/NativeWebSearchE2E/NativeWebSearchE2E.csproj"

exit "${failures}"
