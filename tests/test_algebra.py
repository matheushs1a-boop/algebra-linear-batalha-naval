"""Testes das operacoes de algebra linear e do modelo P = mat(A^T w)."""

import random

import pytest

from batalha_naval.algebra import (
    R,
    hadamard,
    incidencia,
    matriz_vetor,
    matrizar,
    transposta,
    vetorizar,
)
from batalha_naval.ia import matriz_probabilidade
from batalha_naval.tabuleiro import (
    ACERTO,
    TAMANHO,
    TAMANHOS,
    acertos_abertos,
    atirar,
    casas_do_navio,
    criar_lado,
    criar_matriz,
    dentro,
    posicionar_aleatorio,
)


def test_operacoes_basicas():
    assert matriz_vetor(R, [0, 1]) == [1, 0]
    assert matriz_vetor([[1, 2], [3, 4]], [5, 6]) == [17, 39]
    assert transposta([[1, 2, 3], [4, 5, 6]]) == [[1, 4], [2, 5], [3, 6]]
    assert hadamard([[1, 2], [3, 4]], [[0, 1], [1, 0]]) == [[0, 2], [3, 0]]
    M = [[1, 2], [3, 4]]
    assert matrizar(vetorizar(M), 2) == M


@pytest.mark.parametrize("tamanho, posicoes", [(4, 80), (3, 96), (2, 112)])
def test_incidencia(tamanho, posicoes):
    A, At = incidencia(tamanho, TAMANHO)
    assert len(A) == posicoes and len(At) == 64
    assert all(sum(linha) == tamanho for linha in A)


def probabilidade_por_lacos(lado):
    """Contagem direta, sem matrizes de incidencia, para conferir o modelo."""
    P = criar_matriz(0)
    abertos = acertos_abertos(lado)
    for n, tamanho in enumerate(TAMANHOS):
        if lado["vidas"][n] == 0:
            continue
        for i in range(TAMANHO):
            for j in range(TAMANHO):
                for horizontal in (True, False):
                    casas = casas_do_navio(i, j, tamanho, horizontal)
                    if not all(dentro(a, b) for a, b in casas):
                        continue
                    if any(
                        lado["tiros"][a][b]
                        and not (lado["tabuleiro"][a][b] == ACERTO and lado["vidas"][lado["ids"][a][b]] > 0)
                        for a, b in casas
                    ):
                        continue
                    cobre = sum(c in abertos for c in casas)
                    for a, b in casas:
                        if not lado["tiros"][a][b]:
                            P[a][b] += 10 * cobre if abertos else 1
    return P


def test_modelo_matricial_igual_a_contagem_direta():
    for _ in range(10):
        lado = criar_lado()
        posicionar_aleatorio(lado)
        casas = [(i, j) for i in range(TAMANHO) for j in range(TAMANHO)]
        random.shuffle(casas)
        for i, j in casas:
            assert matriz_probabilidade(lado) == probabilidade_por_lacos(lado)
            atirar(lado, i, j)
