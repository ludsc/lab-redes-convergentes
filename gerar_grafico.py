#!/usr/bin/env python3
import csv
import io
import subprocess
import sys
from collections import Counter

import matplotlib.pyplot as plt

CONTAINER_MYSQL = "db-mysql"
DB_USER = "lucas"
DB_PASS = "senha_segura"
DB_NAME = "seguranca_residencial"
ARQUIVO_SAIDA = "grafico_auditoria.png"


def consultar_mysql(query: str) -> list[dict]:
    cmd = [
        "docker", "exec",
        "-e", f"MYSQL_PWD={DB_PASS}",
        CONTAINER_MYSQL,
        "mysql", "-B", f"-u{DB_USER}", DB_NAME,
        "-e", query,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        print(f"Erro ao consultar o MySQL:\n{proc.stderr.strip()}", file=sys.stderr)
        sys.exit(1)

    leitor = csv.DictReader(io.StringIO(proc.stdout), delimiter="\t")
    return list(leitor)


def main():
    ocorrencias = consultar_mysql(
        "SELECT id, dispositivo, localizacao, nivel_alerta, latencia_ms "
        "FROM ocorrencias ORDER BY id;"
    )
    notificacoes = consultar_mysql(
        "SELECT canal, status, COUNT(*) AS total "
        "FROM notificacoes GROUP BY canal, status ORDER BY canal;"
    )

    if not ocorrencias:
        print("Nenhuma ocorrência encontrada no banco. Dispare ./simular_invasao.sh antes.")
        sys.exit(0)

    # Preparação dos dados
    locais = Counter(row["localizacao"] for row in ocorrencias)
    ids = [f"#{row['id']}" for row in ocorrencias]
    latencias = [
        int(row["latencia_ms"]) if row["latencia_ms"].isdigit() else 0
        for row in ocorrencias
    ]

    # Layout com 3 painéis (excelente para slide/apresentação)
    plt.style.use("seaborn-v0_8-whitegrid")
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8))
    fig.suptitle(
        "Auditoria — Sistema de Segurança Residencial Convergente",
        fontsize=14,
        fontweight="bold",
        y=1.02,
    )

    # 1) Ocorrências por Localização
    ax1 = axes[0]
    nomes_loc = list(locais.keys())
    qtds_loc = list(locais.values())
    barras1 = ax1.barh(nomes_loc, qtds_loc, color="#1f77b4")
    ax1.set_title("Ocorrências por Localização", fontweight="bold")
    ax1.set_xlabel("Quantidade")
    ax1.xaxis.get_major_locator().set_params(integer=True)
    for b in barras1:
        w = b.get_width()
        ax1.text(w + 0.08, b.get_y() + b.get_height() / 2, f"{int(w)}", va="center", fontweight="bold")

    # 2) Latência do Middleware por Ocorrência (ms)
    ax2 = axes[1]
    ax2.plot(ids, latencias, marker="o", linewidth=2, color="#d62728")
    ax2.fill_between(ids, latencias, alpha=0.15, color="#d62728")
    ax2.set_title("Latência de Resposta (ms)", fontweight="bold")
    ax2.set_xlabel("Ocorrência")
    ax2.set_ylabel("Tempo (ms)")
    for i, val in enumerate(latencias):
        ax2.annotate(f"{val} ms", (ids[i], val), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8)

    # 3) Notificações por Canal (SIP vs. Fallback SMS)
    ax3 = axes[2]
    if notificacoes:
        labels_notif = [f"{r['canal']}\n({r['status']})" for r in notificacoes]
        totais_notif = [int(r["total"]) for r in notificacoes]
        cores = ["#2ca02c" if "SIP" in r["canal"] else "#ff7f0e" for r in notificacoes]
        barras3 = ax3.bar(labels_notif, totais_notif, color=cores)
        ax3.set_title("Notificações Disparadas", fontweight="bold")
        ax3.set_ylabel("Total")
        ax3.yaxis.get_major_locator().set_params(integer=True)
        ax3.tick_params(axis="x", labelsize=8)
        for b in barras3:
            h = b.get_height()
            ax3.text(b.get_x() + b.get_width() / 2, h + 0.08, f"{int(h)}", ha="center", fontweight="bold")
    else:
        ax3.text(0.5, 0.5, "Sem registros em notificacoes", ha="center", va="center")
        ax3.set_title("Notificações Disparadas", fontweight="bold")

    plt.tight_layout()
    plt.savefig(ARQUIVO_SAIDA, dpi=150, bbox_inches="tight")
    print(f"✅ Gráfico salvo em: {ARQUIVO_SAIDA}")


if __name__ == "__main__":
    main()
