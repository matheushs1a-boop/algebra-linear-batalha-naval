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

from batalha_naval.tabuleiro import (
    ACERTO,
    TAMANHO,
    TAMANHOS,
    Casa,
    Lado,
    Matriz,
    acertos_abertos,
    casas_do_navio,
    criar_matriz,
    dentro,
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


def matriz_probabilidade(lado: Lado) -> Matriz:
    """Nivel dificil: MATRIZ P em que P[i][j] = quantas posicoes possiveis
    dos navios que restam passam pela casa (i, j).
    O computador so usa o que ele ja sabe: os proprios tiros e quais navios afundaram."""
    P = criar_matriz(0)
    abertos = acertos_abertos(lado)
    for n in range(len(TAMANHOS)):
        if lado["vidas"][n] == 0:
            continue  # navio ja afundado nao conta
        for i in range(TAMANHO):
            for j in range(TAMANHO):
                for horizontal in (True, False):
                    casas = casas_do_navio(i, j, TAMANHOS[n], horizontal)
                    possivel = True
                    cobre = 0  # quantos acertos abertos ele cobre
                    for a, b in casas:
                        if not dentro(a, b):
                            possivel = False
                            break
                        if lado["tiros"][a][b]:
                            if lado["tabuleiro"][a][b] == ACERTO and lado["vidas"][lado["ids"][a][b]] > 0:
                                cobre += 1  # passa por um acerto aberto: otimo
                            else:
                                possivel = False  # agua ou navio afundado: impossivel
                                break
                    if not possivel:
                        continue
                    if abertos and cobre == 0:
                        continue  # modo alvo: so posicoes que explicam os acertos
                    peso = 10 * cobre if abertos else 1
                    for a, b in casas:
                        if not lado["tiros"][a][b]:
                            P[a][b] += peso
    return P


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
