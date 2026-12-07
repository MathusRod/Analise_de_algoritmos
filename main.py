import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os
import sys

# Garante que a pasta do próprio main.py esteja no sys.path mesmo se rodado de fora
PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
if PASTA_ATUAL not in sys.path:
    sys.path.insert(0, PASTA_ATUAL)

from algoritmos import corte_programacao_dinamica
from experimentos import rodar_experimentos
from graficos import gerar_graficos


def demonstrar_exemplo_manual_n4() -> None:
    p_exemplo = [1, 5, 8, 9]
    n = 4
    receita, cortes = corte_programacao_dinamica(p_exemplo, n, [0])
    print("--- Exemplo Manual (n = 4, p = [1, 5, 8, 9]) ---")
    print(f"Receita máxima: {receita} | Cortes: {cortes}\n")


if __name__ == "__main__":
    demonstrar_exemplo_manual_n4()
    dados = rodar_experimentos(output_dir=os.path.join(PASTA_ATUAL, "resultados_corte_barras"))
    gerar_graficos(dados, output_dir=os.path.join(PASTA_ATUAL, "resultados_corte_barras"))