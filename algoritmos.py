from typing import List, Tuple


def corte_recursivo_ingenuo(p: List[int], n: int, contador: List[int]) -> int:
    """Resolve o problema do corte de barras via recursão pura (O(2^n))."""
    contador[0] += 1
    if n <= 0:
        return 0

    melhor_receita = float("-inf")
    for i in range(1, n + 1):
        receita_atual = p[i - 1] + corte_recursivo_ingenuo(p, n - i, contador)
        if receita_atual > melhor_receita:
            melhor_receita = receita_atual

    return int(melhor_receita)


def corte_programacao_dinamica(p: List[int], n: int, contador: List[int]) -> Tuple[int, List[int]]:
    """Resolve o problema via Programação Dinâmica Bottom-Up (O(n^2)) e reconstrói os cortes."""
    r = [0] * (n + 1)
    s = [0] * (n + 1)

    for j in range(1, n + 1):
        melhor_receita = float("-inf")
        for i in range(1, j + 1):
            contador[0] += 1
            if i <= len(p):
                candidato = p[i - 1] + r[j - i]
                if candidato > melhor_receita:
                    melhor_receita = candidato
                    s[j] = i
        r[j] = int(melhor_receita)

    cortes: List[int] = []
    restante = n
    while restante > 0:
        primeiro_corte = s[restante]
        cortes.append(primeiro_corte)
        restante -= primeiro_corte

    return r[n], cortes