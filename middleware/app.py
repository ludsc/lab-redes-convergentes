import json
import os
import shutil
import time
import urllib.request
from datetime import datetime

import mysql.connector
import paho.mqtt.client as mqtt

MQTT_HOST = os.getenv("MQTT_HOST", "broker-mosquitto")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))

DB_HOST = os.getenv("DB_HOST", "db-mysql")
DB_USER = os.getenv("DB_USER", "lucas")
DB_PASS = os.getenv("DB_PASS", "senha_segura")
DB_NAME = os.getenv("DB_NAME", "seguranca_residencial")

WEB_PHONE_URL = os.getenv("WEB_PHONE_URL", "http://proprietario-sip:8080/sms")

ultima_ocorrencia = {
    "id": None,
    "dispositivo": "sensor_desconhecido",
    "localizacao": "área monitorada",
}


def conectar_banco():
    for tentativa in range(15):
        try:
            conn = mysql.connector.connect(
                host=DB_HOST, user=DB_USER, password=DB_PASS, database=DB_NAME
            )
            return conn
        except mysql.connector.Error as err:
            print(f"[DB] Aguardando MySQL ({tentativa + 1}/15)... {err}")
            time.sleep(3)
    raise RuntimeError("Não foi possível conectar ao MySQL.")


def registrar_no_banco(dados, latencia_ms):
    conn = conectar_banco()
    cursor = conn.cursor()
    try:
        dispositivo = dados.get("dispositivo", "sensor_desconhecido")
        localizacao = dados.get("localizacao", "nao_informada")

        # 1. Grava a ocorrência principal
        cursor.execute(
            """
            INSERT INTO ocorrencias (dispositivo, localizacao, caminho_midia, nivel_alerta, latencia_ms)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                dispositivo,
                localizacao,
                dados.get("midia", None),
                dados.get("nivel", "CRITICO"),
                latencia_ms,
            ),
        )
        ocorrencia_id = cursor.lastrowid

        ultima_ocorrencia["id"] = ocorrencia_id
        ultima_ocorrencia["dispositivo"] = dispositivo
        ultima_ocorrencia["localizacao"] = localizacao

        # 2. Grava as ações de dissuasão disparadas
        acoes = [
            (ocorrencia_id, "SIRENE", "LIGAR"),
            (ocorrencia_id, "ILUMINACAO", "LIGAR_REFLETORES"),
            (ocorrencia_id, "TTS", "ALERTA_INVASAO_PERIMETRO"),
        ]
        cursor.executemany(
            "INSERT INTO acoes_dissuasao (ocorrencia_id, tipo_acao, comando) VALUES (%s, %s, %s)",
            acoes,
        )

        # 3. Dispara a chamada SIP no Asterisk e registra o status
        status_sip = disparar_chamada_sip(ocorrencia_id)
        cursor.execute(
            """
            INSERT INTO notificacoes (ocorrencia_id, canal, destinatario, status)
            VALUES (%s, %s, %s, %s)
            """,
            (ocorrencia_id, "SIP_ASTERISK", "ramal_1001_proprietario", status_sip),
        )

        conn.commit()
        print(f"[DB] Ocorrência #{ocorrencia_id} gravada com sucesso no MySQL.")
    except Exception as e:
        conn.rollback()
        print(f"[DB] Erro ao gravar no MySQL: {e}")
    finally:
        cursor.close()
        conn.close()


def disparar_chamada_sip(ocorrencia_id):
    spool_dir = "/spool"
    tmp_file = f"/tmp/alerta_{ocorrencia_id}.call"
    dst_file = f"{spool_dir}/alerta_{ocorrencia_id}.call"

    conteudo = (
        "Channel: PJSIP/1001\n"
        "MaxRetries: 0\n"
        "WaitTime: 15\n"
        "Context: alerta-invasao\n"
        "Extension: s\n"
        "Priority: 1\n"
    )
    try:
        with open(tmp_file, "w") as f:
            f.write(conteudo)
        shutil.move(tmp_file, dst_file)
        print(f"[SIP] Chamada disparada para o ramal 1001 (Ocorrência #{ocorrencia_id}).")
        return "CHAMADA_DISPARADA"
    except Exception as e:
        print(f"[SIP] Erro ao disparar chamada: {e}")
        return "FALHA"


def tratar_falha_chamada():
    ocorrencia_id = ultima_ocorrencia["id"]
    localizacao = ultima_ocorrencia["localizacao"]
    dispositivo = ultima_ocorrencia["dispositivo"]

    mensagem = (
        f"Chamada não atendida! Invasão detectada em {localizacao} "
        f"(sensor: {dispositivo}). Sirene e iluminação permanecem ativadas."
    )
    payload = json.dumps(
        {
            "titulo": "SMS • Alerta de Invasão (Fallback)",
            "mensagem": mensagem,
            "hora": datetime.now().strftime("%H:%M:%S"),
        }
    ).encode("utf-8")

    status_sms = "SMS_ENVIADO"
    try:
        req = urllib.request.Request(
            WEB_PHONE_URL,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            print(f"[SMS] Fallback enviado ao proprietário (HTTP {resp.status}).")
    except Exception as e:
        status_sms = "FALHA_SMS"
        print(f"[SMS] Erro ao enviar SMS para {WEB_PHONE_URL}: {e}")

    if ocorrencia_id is None:
        return

    conn = conectar_banco()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO notificacoes (ocorrencia_id, canal, destinatario, status)
            VALUES (%s, %s, %s, %s)
            """,
            (ocorrencia_id, "SMS_FALLBACK", "celular_proprietario", status_sms),
        )
        conn.commit()
        print(f"[DB] Fallback SMS da ocorrência #{ocorrencia_id} registrado ({status_sms}).")
    except Exception as e:
        conn.rollback()
        print(f"[DB] Erro ao registrar fallback SMS: {e}")
    finally:
        cursor.close()
        conn.close()


def on_connect(client, userdata, flags, reason_code, properties):
    print(f"[MQTT] Conectado ao broker ({reason_code}). Escutando tópicos de segurança...")
    client.subscribe("seguranca/invasao")
    client.subscribe("notificacoes/falha_chamada")


def on_message(client, userdata, msg):
    inicio = time.time()
    payload_str = msg.payload.decode("utf-8")
    print(f"\n[MQTT] Mensagem recebida em {msg.topic}: {payload_str}")

    if msg.topic == "notificacoes/falha_chamada":
        tratar_falha_chamada()
        return

    try:
        dados = json.loads(payload_str)
    except json.JSONDecodeError:
        dados = {"dispositivo": "raw_sensor", "localizacao": payload_str}

    # Aciona os mecanismos de dissuasão via MQTT
    client.publish("atuadores/sirene", "LIGAR")
    client.publish("atuadores/iluminacao", "LIGAR_REFLETORES")
    client.publish(
        "atuadores/tts",
        f"Atenção! Invasão detectada em {dados.get('localizacao', 'área monitorada')}. Polícia acionada.",
    )

    latencia_ms = int((time.time() - inicio) * 1000)
    registrar_no_banco(dados, latencia_ms)


if __name__ == "__main__":
    # Garante que o banco já está de pé antes de começar a escutar
    conectar_banco().close()
    print("[DB] Conexão com MySQL validada.")

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(MQTT_HOST, MQTT_PORT, 60)
    client.loop_forever()
