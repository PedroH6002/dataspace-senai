#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
case "${1:-}" in
  a) modelo=consumidora.env.example ;;
  b) modelo=consumidorb.env.example ;;
  *) echo 'Uso: bash preparar.sh a   OU   bash preparar.sh b' >&2; exit 1 ;;
esac
if [[ -e .env ]]; then
  echo 'Já existe .env. Mantido sem alterações. Confira-o antes de subir.'
  exit 0
fi
command -v openssl >/dev/null
umask 077
api_key=$(openssl rand -hex 32)
db_password=$(openssl rand -hex 32)
sed -e "s/GERAR_API_KEY/$api_key/" -e "s/GERAR_DB_PASSWORD/$db_password/" "$modelo" > .env
printf 'Arquivo .env criado para o perfil %s. Confira IP e identidade antes de subir.\n' "$1"
