#!/usr/bin/env bash

set -Eeuo pipefail

readonly DEPLOY_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
readonly COMPOSE_FILE="${COMPOSE_FILE:-${DEPLOY_DIR}/docker-compose.yml}"
readonly ENV_FILE="${ENV_FILE:-${DEPLOY_DIR}/.env}"
readonly -a COMPOSE=(
  docker compose
  --project-directory "${DEPLOY_DIR}"
  --env-file "${ENV_FILE}"
  --file "${COMPOSE_FILE}"
)

usage() {
  echo "用法: $0 {start|stop|restart|status}" >&2
}

check_prerequisites() {
  if ! command -v docker >/dev/null 2>&1; then
    echo "错误: 未找到 docker 命令。" >&2
    exit 1
  fi

  if ! docker compose version >/dev/null 2>&1; then
    echo "错误: 未安装 Docker Compose 插件（docker compose）。" >&2
    exit 1
  fi

  if [[ ! -f "${ENV_FILE}" ]]; then
    echo "错误: 未找到 ${ENV_FILE}。" >&2
    echo "请先执行: cp \"${DEPLOY_DIR}/.env.example\" \"${ENV_FILE}\"" >&2
    exit 1
  fi

  if [[ ! -f "${COMPOSE_FILE}" ]]; then
    echo "错误: 未找到 ${COMPOSE_FILE}。" >&2
    exit 1
  fi
}

validate_config() {
  "${COMPOSE[@]}" config --quiet
}

show_status() {
  "${COMPOSE[@]}" ps --all
}

main() {
  local command="${1:-}"

  if [[ $# -ne 1 ]]; then
    usage
    exit 2
  fi

  check_prerequisites

  case "${command}" in
    start)
      validate_config
      "${COMPOSE[@]}" up --detach --remove-orphans
      show_status
      ;;
    stop)
      "${COMPOSE[@]}" stop
      show_status
      ;;
    restart)
      validate_config
      "${COMPOSE[@]}" restart
      show_status
      ;;
    status)
      validate_config
      show_status
      ;;
    *)
      usage
      exit 2
      ;;
  esac
}

main "$@"
