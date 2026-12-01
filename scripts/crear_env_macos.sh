#!/bin/bash
# Solo crea configuración para una instalación NUEVA; nunca reemplaza claves existentes.
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -e .env ]; then
  echo 'Ya existe .env. Se conserva sin cambios. No regeneres claves de una base existente.'
  exit 0
fi
command -v openssl >/dev/null || { echo 'Se necesita openssl para generar claves.'; exit 1; }
umask 077
# noclobber impide sobrescribir .env si otro proceso lo crea mientras tanto.
set -C
{
  printf 'MYSQL_ROOT_PASSWORD=%s\n' "$(openssl rand -hex 24)"
  printf 'MYSQL_PASSWORD=%s\n' "$(openssl rand -hex 24)"
  printf 'JWT_CLAVE=%s\n' "$(openssl rand -hex 48)"
  printf 'CIFRADO_CLAVE=%s\n' "$(openssl rand -base64 32 | tr -d '\r\n')"
  printf 'ADMIN_CORREO=admin@ec4.local\n'
  printf 'ADMIN_PASSWORD=%s\n' "$(openssl rand -hex 24)"
  printf 'CORS_ORIGEN=http://localhost:5173\n'
} > .env
chmod 600 .env
echo '.env creado con claves aleatorias. Administrador: admin@ec4.local.'
echo 'Consulta ADMIN_PASSWORD en .env desde tu editor; no compartas este archivo.'
