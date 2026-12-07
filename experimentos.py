import csv
import os
import platform
import random
import statistics
import time
from typing import Callable, Dict, List

from algoritmos import corte_programacao_dinamica, corte_recursivo_ingenuo


def gerar_tabela_precos(n_max: int, cenario: str, seed: int = 42) -> List[int]:
    """Gera tabelas de preços para três cenários distintos."""
    rng = random.Random(seed)
    precos: List[int] = []

    for tam in range(1, n_max + 1):
        if cenario == "sem_cortes_vantajosos":
            # Função estritamente superaditiva (convexa): p[a+b] > p[a] + p[b],
            # garantindo que vender a barra inteira [n] seja sempre ótimo.
            valor = 2 * tam + (tam * tam) // 2
        elif cenario == "cortes_frequentes":
            ciclo = [5, 11, 13, 14]
            base = ciclo[(tam - 1) % len(ciclo)]
            bloco = (tam - 1) // len(ciclo)
            valor = base + bloco * 10 + rng.choice([-1, 0, 1])
        elif cenario == "aleatorio_controlado":
            valor = max(1, int(2.0 * tam + rng.randint(-2, 6)))
        else:
            raise ValueError(f"Cenário desconhecido: {cenario}")

        precos.append(max(1, valor))

    return precos


def medir_algoritmo(func: Callable, p: List[int], n: int, repeticoes: int = 5) -> Dict[str, float]:
    """Executa múltiplas medições e retorna mediana, desvio padrão e contagem de operações."""
    tempos_ms: List[float] = []
    contagens: List[int] = []
    resultado_valor = 0

    for _ in range(repeticoes):
        contador = [0]
        t0 = time.perf_counter()
        res = func(p, n, contador)
        t1 = time.perf_counter()

        tempos_ms.append((t1 - t0) * 1000.0)
        contagens.append(contador[0])
        resultado_valor = res[0] if isinstance(res, tuple) else res

    mediana_ms = statistics.median(tempos_ms)
    dp_ms = statistics.stdev(tempos_ms) if len(tempos_ms) > 1 else 0.0

    return {
        "receita_maxima": float(resultado_valor),
        "tempo_mediana_ms": mediana_ms,
        "tempo_dp_ms": dp_ms,
        "operacoes": float(contagens[0]),
    }


def obter_info_ambiente() -> str:
    """Coleta informações básicas do ambiente computacional para reprodutibilidade."""
    cpu = platform.processor() or platform.machine()
    try:
        with open("/proc/cpuinfo", "r", encoding="utf-8") as f:
            for linha in f:
                if linha.startswith("model name"):
                    cpu = linha.split(":", 1)[1].strip()
                    break
    except OSError:
        pass
    return f"Python {platform.python_version()} | {platform.system()} {platform.release()} ({platform.machine()}) | CPU: {cpu}"


def rodar_experimentos(output_dir: str = "resultados_corte_barras") -> List[Dict]:
    """Executa os experimentos, imprime o resumo no terminal e salva o CSV."""
    os.makedirs(output_dir, exist_ok=True)
    print(f"Ambiente computacional: {obter_info_ambiente()}")

    cenarios = ["sem_cortes_vantajosos", "cortes_frequentes", "aleatorio_controlado"]
    tamanhos_comparacao = [4, 8, 12, 16, 20, 22]
    tamanhos_dp_extra = [40, 80, 120, 200]

    registros: List[Dict] = []
    n_max_necessario = max(tamanhos_comparacao + tamanhos_dp_extra)

    for idx_c, cenario in enumerate(cenarios):
        tabela_precos = gerar_tabela_precos(n_max_necessario, cenario=cenario, seed=100 + idx_c)
        print(f"\nCenário: {cenario}")
        print("-" * 80)

        for n in tamanhos_comparacao:
            p_n = tabela_precos[:n]
            rec = medir_algoritmo(corte_recursivo_ingenuo, p_n, n, repeticoes=3)
            dp = medir_algoritmo(corte_programacao_dinamica, p_n, n, repeticoes=7)
            _, cortes = corte_programacao_dinamica(p_n, n, [0])

            print(
                f"n={n:2d} | Rec: {rec['tempo_mediana_ms']:8.3f} ms ({int(rec['operacoes']):9d} cham.) "
                f"| PD: {dp['tempo_mediana_ms']:6.4f} ms ({int(dp['operacoes']):5d} iter.) "
                f"| Receita={int(dp['receita_maxima'])} | Cortes={cortes}"
            )

            registros.append({
                "cenario": cenario,
                "algoritmo": "Recursivo Ingenuo",
                "n": n,
                "tempo_mediana_ms": rec["tempo_mediana_ms"],
                "tempo_dp_ms": rec["tempo_dp_ms"],
                "operacoes": rec["operacoes"],
                "receita_maxima": int(rec["receita_maxima"]),
                "cortes": str(cortes),
            })
            registros.append({
                "cenario": cenario,
                "algoritmo": "Programacao Dinamica",
                "n": n,
                "tempo_mediana_ms": dp["tempo_mediana_ms"],
                "tempo_dp_ms": dp["tempo_dp_ms"],
                "operacoes": dp["operacoes"],
                "receita_maxima": int(dp["receita_maxima"]),
                "cortes": str(cortes),
            })

        for n in tamanhos_dp_extra:
            p_n = tabela_precos[:n]
            dp = medir_algoritmo(corte_programacao_dinamica, p_n, n, repeticoes=7)
            _, cortes = corte_programacao_dinamica(p_n, n, [0])

            print(
                f"n={n:3d} | PD apenas: {dp['tempo_mediana_ms']:6.4f} ms ({int(dp['operacoes']):6d} iter.) "
                f"| Receita={int(dp['receita_maxima'])} | Qtd cortes={len(cortes)}"
            )

            registros.append({
                "cenario": cenario,
                "algoritmo": "Programacao Dinamica",
                "n": n,
                "tempo_mediana_ms": dp["tempo_mediana_ms"],
                "tempo_dp_ms": dp["tempo_dp_ms"],
                "operacoes": dp["operacoes"],
                "receita_maxima": int(dp["receita_maxima"]),
                "cortes": str(cortes),
            })

    csv_path = os.path.join(output_dir, "resultados_corte_barras.csv")
    with open(csv_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(registros[0].keys()))
        writer.writeheader()
        writer.writerows(registros)

    print(f"\nCSV salvo em: {csv_path}")
    return registros