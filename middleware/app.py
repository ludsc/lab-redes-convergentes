import json
import os
import time
import mysql.connector
import paho.mqtt.client as mqtt
import shutil

MQTT_HOST = os.getenv("MQTT_HOST", "broker-mosquitto")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))

DB_HOST = os.getenv("DB_HOST", "db-mysql")
DB_USER = os.getenv("DB_USER", "lucas")
DB_PASS = os.getenv("DB_PASS", "senha_segura")
DB_NAME = os.getenv("DB_NAME", "seguranca_residencial")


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
        # 1. Grava a ocorrência principal
        cursor.execute(
            """
            INSERT INTO ocorrencias (dispositivo, localizacao, caminho_midia, nivel_alerta, latencia_ms)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                dados.get("dispositivo", "sensor_desconhecido"),
                dados.get("localizacao", "nao_informada"),
                dados.get("midia", None),
                dados.get("nivel", "CRITICO"),
                latencia_ms,
            ),
        )
        ocorrencia_id = cursor.lastrowid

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
        "MaxRetries: 1\n"
        "RetryTime: 15\n"
        "WaitTime: 30\n"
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

def on_connect(client, userdata, flags, reason_code, properties):
    print(f"[MQTT] Conectado ao broker ({reason_code}). Escutando 'seguranca/invasao'...")
    client.subscribe("seguranca/invasao")


def on_message(client, userdata, msg):
    inicio = time.time()
    payload_str = msg.payload.decode("utf-8")
    print(f"\n[ALERTA] Mensagem recebida em {msg.topic}: {payload_str}")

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
