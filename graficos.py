import csv
import os
from typing import Dict, List, Optional

import matplotlib.pyplot as plt
import numpy as np


def carregar_resultados_csv(csv_path: str) -> List[Dict]:
    """Carrega os resultados salvos no CSV para gerar gráficos sem refazer os testes."""
    registros: List[Dict] = []
    with open(csv_path, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            row["n"] = int(row["n"])
            row["tempo_mediana_ms"] = float(row["tempo_mediana_ms"])
            row["tempo_dp_ms"] = float(row["tempo_dp_ms"])
            row["operacoes"] = float(row["operacoes"])
            row["receita_maxima"] = int(row["receita_maxima"])
            registros.append(row)
    return registros


def gerar_graficos(registros: Optional[List[Dict]] = None, output_dir: str = "resultados_corte_barras") -> None:
    """Gera os três gráficos comparativos em PNG."""
    os.makedirs(output_dir, exist_ok=True)

    if registros is None:
        csv_path = os.path.join(output_dir, "resultados_corte_barras.csv")
        if not os.path.exists(csv_path):
            raise FileNotFoundError(f"Arquivo '{csv_path}' não encontrado. Rode 'main.py' primeiro.")
        registros = carregar_resultados_csv(csv_path)

    plt.style.use("seaborn-v0_8-whitegrid")
    cenarios = ["sem_cortes_vantajosos", "cortes_frequentes", "aleatorio_controlado"]
    titulos = {
        "sem_cortes_vantajosos": "Sem Cortes Vantajosos",
        "cortes_frequentes": "Cortes Frequentes",
        "aleatorio_controlado": "Aleatório Controlado",
    }

    # Gráfico 1: Tempo (escala log)
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8), sharey=True)
    fig.suptitle("Tempo de Execução (Escala Log): Recursivo Ingênuo vs. PD", fontsize=13, fontweight="bold")

    for ax, cenario in zip(axes, cenarios):
        rec = sorted(
            [r for r in registros if r["cenario"] == cenario and r["algoritmo"] == "Recursivo Ingenuo"],
            key=lambda x: x["n"],
        )
        dp = sorted(
            [r for r in registros if r["cenario"] == cenario and r["algoritmo"] == "Programacao Dinamica" and r["n"] <= 22],
            key=lambda x: x["n"],
        )
        ax.plot([r["n"] for r in rec], [max(r["tempo_mediana_ms"], 1e-4) for r in rec], marker="o", label=r"Recursivo $O(2^n)$")
        ax.plot([r["n"] for r in dp], [max(r["tempo_mediana_ms"], 1e-4) for r in dp], marker="s", label=r"PD $O(n^2)$")
        ax.set_yscale("log")
        ax.set_title(titulos[cenario])
        ax.set_xlabel("Tamanho (n)")
        ax.legend(fontsize=8.5)

    axes[0].set_ylabel("Tempo mediano (ms) [log]")
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.savefig(os.path.join(output_dir, "grafico_1_tempo_log.png"), dpi=300)
    plt.close(fig)

    # Gráfico 2: Operações (escala log)
    fig, ax = plt.subplots(figsize=(9, 5))
    cenario_ref = "aleatorio_controlado"
    rec_ref = sorted(
        [r for r in registros if r["cenario"] == cenario_ref and r["algoritmo"] == "Recursivo Ingenuo"],
        key=lambda x: x["n"],
    )
    dp_ref = sorted(
        [r for r in registros if r["cenario"] == cenario_ref and r["algoritmo"] == "Programacao Dinamica" and r["n"] <= 22],
        key=lambda x: x["n"],
    )
    ax.plot([r["n"] for r in rec_ref], [r["operacoes"] for r in rec_ref], marker="o", label="Chamadas Recursivas")
    ax.plot([r["n"] for r in dp_ref], [r["operacoes"] for r in dp_ref], marker="s", label="Iterações PD")
    ax.set_yscale("log")
    ax.set_title(f"Operações por Tamanho n ({titulos[cenario_ref]})", fontsize=12, fontweight="bold")
    ax.set_xlabel("Tamanho (n)")
    ax.set_ylabel("Operações / Chamadas [log]")
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "grafico_2_operacoes_log.png"), dpi=300)
    plt.close(fig)

    # Gráfico 3: Escalabilidade da PD até n = 200
    fig, ax = plt.subplots(figsize=(9, 5))
    for cenario in cenarios:
        dp_g = sorted(
            [r for r in registros if r["cenario"] == cenario and r["algoritmo"] == "Programacao Dinamica"],
            key=lambda x: x["n"],
        )
        ns = np.array([r["n"] for r in dp_g], dtype=float)
        ts = np.array([r["tempo_mediana_ms"] for r in dp_g], dtype=float)
        ax.plot(ns, ts, marker="^", label=f"PD - {titulos[cenario]}")

    ax.set_title("Escalabilidade da Programação Dinâmica (n até 200)", fontsize=12, fontweight="bold")
    ax.set_xlabel("Tamanho (n)")
    ax.set_ylabel("Tempo mediano (ms)")
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "grafico_3_escalabilidade_pd.png"), dpi=300)
    plt.close(fig)

    print(f"Gráficos salvos na pasta: {output_dir}")


if __name__ == "__main__":
    gerar_graficos()