# Lab Redes Convergentes — Sistema de Segurança IoT + VoIP + Home Assistant

Este projeto implementa um sistema integrado de segurança residencial utilizando **Docker Compose**, combinando sensores e atuadores **IoT (MQTT)**, persistência em **MySQL**, central telefônica **VoIP/SIP (Asterisk)** com URA interativa (DTMF), um **softphone web (`baresip` + Python)** e um painel de monitoramento centralizado no **Home Assistant**.

---

## 1. Arquitetura e Serviços

![Arquitetura do Laboratório](./.imgs/diagrama-convergente.webp)

Todos os containers se comunicam em uma rede Docker bridge (`rede-seguranca`):

| Serviço | Container | Porta(s) | Função |
| :--- | :--- | :--- | :--- |
| **Mosquitto** | `broker-mosquitto` | `1883` | Broker MQTT central para troca de mensagens entre sensores, middleware, Asterisk e Home Assistant. |
| **MySQL 8.0** | `db-mysql` | `3306` | Banco de dados `seguranca_residencial` para registro de tabelas (ocorrencias, acoes_dissuasao e notificacoes) em horário local. |
| **Middleware** | `middleware` | — | Consome alertas do MQTT, grava no MySQL, aciona atuadores e cria arquivos `.call` no volume `asterisk_spool`. |
| **Asterisk** | `server-asterisk` | `5060/udp`, `10000-10020/udp` | Central SIP que dispara a ligação para o ramal `1001`, executa a URA (`alerta-invasao`) e publica comandos MQTT via DTMF. |
| **Atuador Sirene** | `atuador-sirene` | — | Subscriber MQTT escutando o tópico `atuadores/sirene`. |
| **Atuador Iluminação/TTS** | `atuador-iluminacao-tts` | — | Subscriber MQTT escutando `atuadores/iluminacao` e `atuadores/tts`. |
| **Softphone Proprietário** | `proprietario-sip` | `8080` | Cliente SIP (`baresip` com `aufile.so` para envio de DTMF via RTP) controlado por interface web em Python (`web_phone.py`). |
| **Home Assistant** | `homeassistant` | `8123` | Dashboard central integrado ao Mosquitto para visualizar alertas e controlar a sirene. |

---

## 2. Estrutura de Diretórios

```text
lab-redes-convergentes/
├── docker-compose.yml          # Orquestração de todos os serviços e volumes
├── backup_diario.sh            # Realiza a rotina de backup  
├── simular_invasao.sh          # Simula uma invasão
├── homeassistant/              # Configurações do Home Assistant (configuration.yaml)
├── iots/                       # Dockerfile dos atuadores e mosquitto.conf
├── middleware/                 # Aplicação Python/Node integrando MQTT, MySQL e Spool
├── proprietario/               # Softphone SIP do proprietário
│   ├── Dockerfile              # Instala baresip e gera silencio.wav
│   ├── config                  # Configuração do baresip (aufile.so + g711.so + menu.so)
│   └── web_phone.py            # Interface web (http://localhost:8080) via PTY
├── server/                     # Central VoIP Asterisk
│   ├── Dockerfile              # Imagem Asterisk + mosquitto-clients
│   ├── extensions.conf         # Dialplan da URA (opções 1 e 2)
│   └── pjsip.conf              # Configuração do ramal SIP 1001
└── storage/
    └── init.sql                # Script de inicialização do banco MySQL
```

---

## 3. Como Ativar o Ambiente

### Subir todos os containers
Na raiz do projeto (`~/estudos/lab-redes-convergentes`):
```bash
docker compose up -d
```

### Reconstruir e subir (após alterar código ou Dockerfile)
```bash
# Reconstruir tudo
docker compose up -d --build

# Reconstruir apenas um serviço específico (ex: softphone)
docker compose up -d --build proprietario-sip
```

### Parar e desligar o ambiente
```bash
# Apenas parar os containers
docker compose stop

# Parar e remover containers (mantendo volumes de dados)
docker compose down
```

> **Nota para Fedora / SELinux:** Os volumes mapeados de pastas locais utilizam as flags `:z` ou `:Z` (como `./homeassistant:/config:Z`) para permitir escrita pelos containers sem precisar desativar o SELinux.

---

## 4. Interfaces Web

* **Softphone do Proprietário (Ramal 1001):** `http://localhost:8080`
* **Home Assistant:** `http://localhost:8123`

---

## 5. Passo a Passo do Tutorial (Teste Ponta a Ponta)

### Passo 1: Preparar as telas
1. Suba o ambiente com `docker compose up -d`.
2. Abra o **Softphone Web** em `http://localhost:8080` e confirme que o selo no topo está verde: **`SIP 1001 Registrado`**.
3. Abra o **Home Assistant** em `http://localhost:8123` na aba **Visão Geral** (onde ficam o sensor *Alerta de Invasão* e o interruptor *Sirene de Segurança*).
4. *(Opcional)* Abra um terminal para acompanhar a sirene em tempo real:
   ```bash
   docker logs -f atuador-sirene
   ```

### Passo 2: Simular uma invasão
Em outro terminal, publique uma mensagem de alerta no tópico `seguranca/invasao`:
```bash
docker exec -it atuador-sirene mosquitto_pub -h broker-mosquitto \
  -t 'seguranca/invasao' \
  -m '{"dispositivo": "sensor_pir_02", "localizacao": "Fundos - Arvore 2", "nivel": "CRITICO"}'
```

### Passo 3: Observar a reação do sistema
1. **Home Assistant:** o sensor **Alerta de Invasão** atualiza para `CRITICO - Fundos - Arvore 2`.
2. **Atuadores:** o log de `atuador-sirene` registra o acionamento da sirene.
3. **Softphone Web (`localhost:8080`):** a tela começa a pulsar em vermelho com o aviso de ligação da Central de Segurança.

### Passo 4: Atender e interagir com a URA (DTMF)
1. Clique em **📞 Atender Ligação**.
2. Aguarde ~1 segundo (tempo do `Wait(1)` no Asterisk) e escolha uma opção:
   * **1 - Desativar Sirene:** o Asterisk executa `mosquitto_pub` enviando `DESLIGAR` para `atuadores/sirene`.
   * **2 - Manter Alarme:** o Asterisk mantém o alarme ativo e encerra a chamada.
3. Confirme no log do `atuador-sirene` que a mensagem `atuadores/sirene DESLIGAR` foi recebida.

---

## 6. Comandos Úteis de Diagnóstico e Debug

### Verificar status dos containers
```bash
docker compose ps
```

### Ver informações relevantes no banco

```bash
docker exec -e MYSQL_PWD=senha_segura db-mysql mysql -t -ulucas seguranca_residencial -e "SELECT * FROM ocorrencias ORDER BY id DESC LIMIT 5;"

docker exec -e MYSQL_PWD=senha_segura db-mysql mysql -t -ulucas seguranca_residencial -e "
SELECT * FROM ocorrencias ORDER BY id DESC LIMIT 5;
SELECT * FROM acoes_dissuasao ORDER BY id DESC LIMIT 6;
SELECT * FROM notificacoes ORDER BY id DESC LIMIT 5;"
```
### Extrair informações do backup
```bash
ULTIMO=$(ls -t backups/backup_seguranca_*.tar.gz | head -n 1)
rm -rf backups/inspecao && mkdir -p backups/inspecao
tar -xzvf "$ULTIMO" -C backups/inspecao
ls -lh backups/inspecao
```
### Acompanhar logs dos serviços
```bash
docker logs -f middleware
docker logs -f proprietario-sip
docker logs -f atuador-sirene
docker logs --tail 30 homeassistant
```

### Acessar o console interativo do Asterisk (ver chamadas e DTMF chegando)
```bash
docker exec -it server-asterisk asterisk -rvvv
```

### Testar publicação MQTT manualmente (Sirene)
```bash
# Ligar sirene
docker exec server-asterisk mosquitto_pub -h broker-mosquitto -t 'atuadores/sirene' -m 'LIGAR'

# Desligar sirene
docker exec server-asterisk mosquitto_pub -h broker-mosquitto -t 'atuadores/sirene' -m 'DESLIGAR'
```

### Reiniciar o Home Assistant após editar `homeassistant/configuration.yaml`
```bash
docker compose restart homeassistant
```
