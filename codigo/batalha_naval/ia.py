"""Inteligencia do computador nos 3 niveis.

  - Facil  : tira casas de um VETOR embaralhado (tiros ao acaso).
  - Medio  : caca e alvo. Depois de acertar, coloca as 4 vizinhas num VETOR-fila.
  - Dificil: MATRIZ de probabilidade. Atira onde cabem mais navios.

O computador nunca "espia" o seu tabuleiro: ele so usa os proprios tiros
e a informacao de quais navios ja afundaram (que o jogo anuncia).
"""

from __future__ import annotations

import random
from typing import Any

from batalha_naval.algebra import hadamard, incidencia, matriz_vetor, matrizar, vetorizar
from batalha_naval.tabuleiro import (
    ACERTO,
    TAMANHO,
    TAMANHOS,
    Casa,
    Lado,
    Matriz,
    acertos_abertos,
    criar_matriz,
    submatriz_3x3,
    vizinhos,
)

Memoria = dict[str, Any]  # o que o computador lembra entre um turno e outro


def criar_memoria() -> Memoria:
    """Memoria inicial do computador."""
    # vetor com todas as casas que o computador pode atirar, embaralhado (modo caca)
    alvos = [(i, j) for i in range(TAMANHO) for j in range(TAMANHO)]
    random.shuffle(alvos)
    return {
        "alvos": alvos,  # vetor de alvos aleatorios
        "fila": [],  # vetor de vizinhas para testar (medio)
    }


def matriz_probabilidade(lado: Lado, usar_vizinhanca: bool = False) -> Matriz:
    """Nivel dificil: MATRIZ P = mat(soma de A^T w) o (J - T), com uma parcela por navio vivo.

    Dois vetores de 0 e 1 guardam o que o computador ja sabe:
      m = casas impossiveis (agua atingida ou navio afundado)
      h = acertos de navios que ainda nao afundaram
    Para cada navio, com matriz de incidencia A:
      A m > 0 -> posicao impossivel (peso 0)
      A h     -> quantos acertos abertos a posicao explica
    Sem acertos abertos, toda posicao possivel pesa 1; com eles, pesa 10 (A h).
    usar_vizinhanca=True tambem proibe as casas em volta de navios afundados
    (os navios nao se encostam); so o experimento usa essa variante."""
    H = criar_matriz(0)
    for i, j in acertos_abertos(lado):
        H[i][j] = 1
    h = vetorizar(H)
    M = [[int(lado["tiros"][i][j]) - H[i][j] for j in range(TAMANHO)] for i in range(TAMANHO)]
    if usar_vizinhanca:
        for i in range(TAMANHO):
            for j in range(TAMANHO):
                if lado["tabuleiro"][i][j] == ACERTO and not H[i][j]:
                    for a, b in submatriz_3x3(i, j):
                        M[a][b] = 1
    m = vetorizar(M)

    p = [0] * (TAMANHO * TAMANHO)
    for n, tamanho in enumerate(TAMANHOS):
        if lado["vidas"][n] == 0:
            continue  # navio ja afundado nao conta
        A, At = incidencia(tamanho, TAMANHO)
        conflitos = matriz_vetor(A, m)
        cobre = matriz_vetor(A, h)
        if any(h):
            w = [10 * c if x == 0 else 0 for c, x in zip(cobre, conflitos, strict=True)]
        else:
            w = [1 if x == 0 else 0 for x in conflitos]
        p = [a + b for a, b in zip(p, matriz_vetor(At, w), strict=True)]
    livres = [[int(not t) for t in linha] for linha in lado["tiros"]]  # J - T
    return hadamard(matrizar(p, TAMANHO), livres)


def melhor_casa(P: Matriz, lado: Lado) -> Casa:
    """Escolhe a casa sem tiro com o MAIOR valor na matriz P (empate: sorteia)."""
    candidatas = [(P[i][j], i, j) for i in range(TAMANHO) for j in range(TAMANHO) if not lado["tiros"][i][j]]
    maior = max(c[0] for c in candidatas)
    melhores = [(i, j) for (v, i, j) in candidatas if v == maior]
    return random.choice(melhores)


def escolher_tiro_pc(alvo: Lado, mem: Memoria, nivel: str) -> Casa:
    """Escolhe a casa do tiro do computador no mar 'alvo', conforme o nivel."""
    if nivel == "dificil":  # matriz de probabilidade
        return melhor_casa(matriz_probabilidade(alvo), alvo)

    if nivel == "medio":
        while mem["fila"]:  # modo alvo: vizinhas dos acertos
            i, j = mem["fila"].pop(0)
            if not alvo["tiros"][i][j]:
                return (i, j)

    while mem["alvos"]:  # modo caca: VETOR embaralhado
        i, j = mem["alvos"].pop()
        if not alvo["tiros"][i][j]:
            return (i, j)
    return melhor_casa(criar_matriz(0), alvo)


def atualizar_memoria_pc(alvo: Lado, mem: Memoria, resultado: tuple[int, int, str, int]) -> None:
    """Depois do tiro, o computador anota o que aprendeu.
    Nivel medio: depois de um acerto, coloca as vizinhas na fila (caca e alvo)."""
    i, j, tipo, _n = resultado
    if tipo == "acerto":
        mem["fila"].extend(vizinhos(i, j))
    if tipo == "afundou":  # recomeca a fila com os acertos que sobraram
        mem["fila"] = []
        for a, b in acertos_abertos(alvo):
            mem["fila"].extend(vizinhos(a, b))
