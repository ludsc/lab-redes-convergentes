#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$(cd "$(dirname "$0")" && pwd)"
BACKUP_DIR="$BASE_DIR/backups"
DATA=$(date +"%Y-%m-%d_%H-%M")
PASTA_TMP="$BACKUP_DIR/tmp_$DATA"
ARQUIVO_FINAL="$BACKUP_DIR/backup_seguranca_$DATA.tar.gz"

mkdir -p "$PASTA_TMP"

echo "[1/4] Exportando banco MySQL (auditoria de incidentes)..."
docker exec -e MYSQL_PWD=senha_segura db-mysql \
  mysqldump -ulucas --no-tablespaces seguranca_residencial \
  > "$PASTA_TMP/mysql_auditoria.sql"

echo "[2/4] Gerando relatório resumido das ocorrências..."
docker exec -e MYSQL_PWD=senha_segura db-mysql \
  mysql -t -ulucas seguranca_residencial \
  -e "SELECT id, data_hora, dispositivo, localizacao, nivel_alerta FROM ocorrencias ORDER BY id DESC;" \
  > "$PASTA_TMP/relatorio_ocorrencias.txt"

echo "[3/4] Fazendo backup seguro do Home Assistant (telemetria SQLite + config)..."
docker exec homeassistant python3 -c "
import sqlite3
src = sqlite3.connect('/config/home-assistant_v2.db')
dst = sqlite3.connect('/tmp/ha_backup.db')
src.backup(dst)
dst.close()
src.close()
"
docker cp homeassistant:/tmp/ha_backup.db "$PASTA_TMP/home_assistant_telemetria.db"
docker exec homeassistant rm -f /tmp/ha_backup.db
cp "$BASE_DIR/homeassistant/configuration.yaml" "$PASTA_TMP/"

echo "[4/4] Compactando e limpando backups com mais de 7 dias..."
tar -czf "$ARQUIVO_FINAL" -C "$PASTA_TMP" .
rm -rf "$PASTA_TMP"
find "$BACKUP_DIR" -name "backup_seguranca_*.tar.gz" -mtime +7 -delete

echo "✅ Backup concluído: $ARQUIVO_FINAL"
