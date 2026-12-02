"""Operacoes de Algebra Linear escritas so com listas (sem numpy).

Modelo usado pelo nivel dificil. O mar 8x8 e "esticado" num vetor de 64 entradas:
a casa (i, j) vira a posicao 8i + j. Cada linha da matriz de incidencia A e uma
posicao possivel de navio: 1 nas casas que ele ocupa e 0 nas outras.
"""

from __future__ import annotations

from functools import cache
from typing import Any

Vetor = list[int]
Matriz = list[list[Any]]

# Matriz de troca (reflexao na diagonal): R.(a, b) = (b, a)
R = [[0, 1], [1, 0]]
E2 = [0, 1]  # direcao horizontal


def produto_escalar(u: Vetor, v: Vetor) -> int:
    """u . v = soma dos produtos entrada a entrada."""
    return sum(a * b for a, b in zip(u, v, strict=True))


def matriz_vetor(M: Matriz, v: Vetor) -> Vetor:
    """M v: cada entrada e o produto escalar de uma linha de M por v."""
    return [produto_escalar(linha, v) for linha in M]


def transposta(M: Matriz) -> Matriz:
    """Troca linhas por colunas."""
    return [list(coluna) for coluna in zip(*M, strict=True)]


def hadamard(A: Matriz, B: Matriz) -> Matriz:
    """Produto entrada a entrada."""
    return [[a * b for a, b in zip(la, lb, strict=True)] for la, lb in zip(A, B, strict=True)]


def soma_entradas(M: Matriz) -> int:
    """Soma de todas as entradas da matriz."""
    return sum(sum(linha) for linha in M)


def vetorizar(M: Matriz) -> Vetor:
    """Matriz n x n -> vetor de n*n entradas, linha por linha."""
    return [x for linha in M for x in linha]


def matrizar(v: Vetor, n: int) -> Matriz:
    """Vetor de n*n entradas -> matriz n x n (inversa de vetorizar)."""
    return [v[i * n : (i + 1) * n] for i in range(n)]


@cache
def incidencia(tamanho: int, n: int) -> tuple[Matriz, Matriz]:
    """Matriz de incidencia A do navio no mar n x n, e a sua transposta.
    Sao 2n(n - tamanho + 1) linhas (posicoes) e n*n colunas (casas)."""
    A = []
    for di, dj in (E2, matriz_vetor(R, E2)):  # horizontal e vertical
        for i in range(n - di * (tamanho - 1)):
            for j in range(n - dj * (tamanho - 1)):
                linha = [0] * (n * n)
                for k in range(tamanho):  # P_k = P_0 + k.d
                    linha[(i + k * di) * n + j + k * dj] = 1
                A.append(linha)
    return A, transposta(A)
