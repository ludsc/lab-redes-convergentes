import json
import os
import pty
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

estado = {"status": "INICIANDO", "registrado": False, "ultimo_log": "Conectando ao Asterisk..."}

master_fd, slave_fd = pty.openpty()

proc = subprocess.Popen(
    ["baresip", "-f", "/root/.baresip"],
    stdin=slave_fd,
    stdout=slave_fd,
    stderr=slave_fd,
    close_fds=True,
)
os.close(slave_fd)


def monitorar_baresip():
    with os.fdopen(master_fd, "r", encoding="utf-8", errors="ignore", buffering=1) as stream:
        for linha in stream:
            txt = linha.replace("\r", "").strip()
            if not txt or "audio=" in txt:
                continue
            print(f"[BARESIP] {txt}", flush=True)
            estado["ultimo_log"] = txt

            low = txt.lower()
            if "200 ok" in low:
                estado["registrado"] = True
                if estado["status"] == "INICIANDO":
                    estado["status"] = "LIVRE"
            elif "incoming call" in low:
                estado["status"] = "TOCANDO"
            elif "call established" in low:
                estado["status"] = "EM_CHAMADA"
            elif any(k in low for k in ("terminated", "closed", "rejected", "hangup", "486 ", "603 ")):
                estado["status"] = "LIVRE"


def enviar_comando(cmd):
    print(f"[WEB-PHONE] Enviando tecla: {cmd}", flush=True)
    os.write(master_fd, (cmd + "\n").encode("utf-8"))


HTML_PAGE = r"""<!DOCTYPE html>
<html lang="pt-br">
<head>
<meta charset="UTF-8">
<title>Celular do Proprietário - Ramal 1001</title>
<style>
  body { font-family: sans-serif; background: #121212; color: #fff; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
  .phone { width: 320px; background: #1e1e1e; border-radius: 28px; padding: 24px; box-shadow: 0 10px 30px rgba(0,0,0,0.6); text-align: center; border: 3px solid #333; transition: border-color 0.3s; }
  .phone.tocando { border-color: #ff3b30; animation: pulse 1s infinite; }
  .phone.chamada { border-color: #34c759; }
  @keyframes pulse { 0% { box-shadow: 0 0 0 0 rgba(255,59,48,0.7); } 70% { box-shadow: 0 0 0 20px rgba(255,59,48,0); } 100% { box-shadow: 0 0 0 0 rgba(255,59,48,0); } }
  .badge { display: inline-block; padding: 4px 10px; border-radius: 12px; font-size: 12px; background: #333; margin-bottom: 16px; }
  .badge.ok { background: #1b5e20; color: #a5d6a7; }
  h2 { margin: 8px 0; font-size: 20px; }
  .status-box { padding: 16px; border-radius: 14px; background: #2a2a2a; margin: 16px 0; font-size: 16px; font-weight: bold; }
  button { width: 100%; padding: 14px; margin: 6px 0; border: none; border-radius: 12px; font-size: 15px; font-weight: bold; cursor: pointer; color: #fff; }
  .btn-atender { background: #34c759; }
  .btn-desligar { background: #ff3b30; }
  .btn-dtmf1 { background: #0a84ff; }
  .btn-dtmf2 { background: #ff9f0a; }
  .log { font-size: 11px; color: #888; margin-top: 16px; word-break: break-all; }
</style>
</head>
<body>
<div id="phone" class="phone">
  <div id="reg" class="badge">Desconectado</div>
  <h2>Proprietário (SIP 1001)</h2>
  <div id="status" class="status-box">Aguardando...</div>
  <div id="acoes"></div>
  <div id="log" class="log"></div>
</div>
<script>
let ultimoStatus = '';
async function cmd(c) { await fetch('/cmd?c=' + encodeURIComponent(c)); }
async function atualizar() {
  const res = await fetch('/status');
  const d = await res.json();
  const phone = document.getElementById('phone');
  const reg = document.getElementById('reg');
  const status = document.getElementById('status');
  const acoes = document.getElementById('acoes');
  document.getElementById('log').innerText = d.ultimo_log;

  reg.innerText = d.registrado ? 'SIP 1001 Registrado' : 'Registrando no Asterisk...';
  reg.className = d.registrado ? 'badge ok' : 'badge';

  if (d.status === ultimoStatus) return;
  ultimoStatus = d.status;

  phone.className = 'phone';
  if (d.status === 'TOCANDO') {
    phone.classList.add('tocando');
    status.innerText = '🚨 ALERTA: Ligação da Central de Segurança!';
    acoes.innerHTML = '<button class="btn-atender" onclick="cmd(\'a\')">📞 Atender Ligação</button>' +
                      '<button class="btn-desligar" onclick="cmd(\'b\')">Recusar</button>';
  } else if (d.status === 'EM_CHAMADA') {
    phone.classList.add('chamada');
    status.innerText = '🔊 Em chamada com a URA...';
    acoes.innerHTML = '<button class="btn-dtmf1" onclick="cmd(\'1\')">1 - Desativar Sirene</button>' +
                      '<button class="btn-dtmf2" onclick="cmd(\'2\')">2 - Manter Alarme</button>' +
                      '<button class="btn-desligar" onclick="cmd(\'b\')">Encerrar Chamada</button>';
  } else {
    status.innerText = '✅ Sem ocorrências no momento';
    acoes.innerHTML = '';
  }
}
setInterval(atualizar, 800);
atualizar();
</script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode("utf-8"))
        elif self.path == "/status":
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(estado).encode("utf-8"))
        elif self.path.startswith("/cmd?c="):
            c = self.path.split("?c=")[1]
            enviar_comando(c)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"OK")


if __name__ == "__main__":
    threading.Thread(target=monitorar_baresip, daemon=True).start()
    print("[WEB-PHONE] Interface disponível em http://localhost:8080", flush=True)
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
