#!/usr/bin/env bash
set -euo pipefail

DATA=$(date +"%Y-%m-%d_%H-%M-%S")

echo "=== Simulador de Sensores de Invasão ==="
echo "1) Portão Principal (sensor_pir_01)"
echo "2) Fundos - Muro Leste (sensor_pir_02)"
echo "3) Garagem - Câmera IA (cam_garagem_01)"
echo "4) Personalizado"
read -rp "Escolha o cenário [1-4] (Enter = 1): " OPCAO

case "${OPCAO:-1}" in
  1)
    DISPOSITIVO="sensor_pir_01"
    LOCAL="Portao Principal"
    MIDIA="/videos/${DATA}_portao.mp4"
    ;;
  2)
    DISPOSITIVO="sensor_pir_02"
    LOCAL="Fundos - Muro Leste"
    MIDIA="/videos/${DATA}_fundos.mp4"
    ;;
  3)
    DISPOSITIVO="cam_garagem_01"
    LOCAL="Garagem"
    MIDIA="/videos/${DATA}_garagem.mp4"
    ;;
  4)
    read -rp "Nome do sensor: " DISPOSITIVO
    read -rp "Localização: " LOCAL
    MIDIA="/videos/${DATA}_custom.mp4"
    ;;
  *)
    echo "Opção inválida."
    exit 1
    ;;
esac

PAYLOAD="{\"dispositivo\": \"${DISPOSITIVO}\", \"localizacao\": \"${LOCAL}\", \"nivel\": \"CRITICO\", \"midia\": \"${MIDIA}\"}"

echo "Enviando alerta: $PAYLOAD"
docker exec atuador-sirene mosquitto_pub -h broker-mosquitto -t 'seguranca/invasao' -m "$PAYLOAD"
echo "✅ Invasão simulada com sucesso!"
